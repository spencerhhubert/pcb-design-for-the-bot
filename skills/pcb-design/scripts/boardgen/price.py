"""Price a board at JLCPCB, bare and assembled, without uploading anything: run it again after every change to see what
the change costs. No account needed.

  python3 -m boardgen.price FOLDER NAME                          a KiCad board: size, layers, parts and joints are read from it
  python3 -m boardgen.price --bom parts.csv --size 100x80 --layers 4     before there is a board
  ... --qty 5,30,100 --color black --finish enig --inner-oz 1            order options
  ... --swap C19224=C2827654                                             what if this part were that one
  ... --compare                                                          the same board at other houses (houses.py)

parts.csv needs a column with LCSC numbers ("LCSC", "JLCPCB Part #") and "Quantity" (per board); "Joints" (solder joints
of one part) and "Mount" (SMT or THT) are optional, and guessed when missing.

Where the numbers come from:
  bare board   the request JLCPCB's own quote page sends (cart.jlcpcb.com/quote), for size, layers, quantity and finish
  parts        JLCPCB's parts list: price breaks at the quantity they use, with their minimum per line and spares
  assembly     JLCPCB's published fee page, read each time; the values in FEES when it cannot be read

Not in it: shipping, duty, tax and coupons, which the checkout shows and which can be a third or more of a small order.
Joints come out lower than JLCPCB's own count, a few dollars at 5 boards. Two real orders of 5 boards (4 layers, about
250 parts each, black, ENIG) came out within 2 % of the price paid before shipping.
The two addresses are not a documented API and can change; JLCPCB's official one is at api.jlcpcb.com. This asks once per
part and keeps the answer for half a day. The price that counts is the one at checkout."""
import argparse
import concurrent.futures
import copy
import csv
import html
import json
import re
import sys
import time
import urllib.request
from pathlib import Path

from . import houses
from .fab import MODELS, assembled, lookUp, readBoard, refOrder
from .sexpr import atom, child, children, parse

QUOTE_URL = 'https://cart.jlcpcb.com/api/overseas-core-platform/shoppingCart/calculationGoodsCostsNew'
FEE_URL = 'https://jlcpcb.com/help/article/pcb-assembly-price'
CACHE = MODELS.parent / 'prices.json'
KEEP = 12 * 3600

# what the quote page sends for a plain rigid board. An unknown finish or color is priced as if it were free, so only
# the values below are allowed
REQUEST = {
    'calculationCostsType': 1,
    'pcbGoodsRequest': dict(adornBestrow=1, adornColor='Green', adornPut='HASL(with lead)', charFontColor='White',
                            cuprumThickness=1, customerSestencilType=1, customerSestencilX=1, customerSestencilY=1,
                            goldThickness=1, goodsType=1, insideCuprumThickness=0.5, orderProductType=1, plateType=1,
                            stencilCompany=1, stencilCounts=5, stencilLayer=2, stencilLength=100, stencilNumber=1,
                            stencilPly='1.6', stencilWidth=100, testProduct=2),
    'orderServiceConfigVos': [{'serviceConfigAccessId': 'dae19911cec340a584ca3c0c5c21fa6d',      # no 2D barcode
                               'configOptionAccessId': 'fa510a5b5dab4a5199fe2d46b7b40bff'}]}
FINISHES = {'hasl': 'HASL(with lead)', 'hasl-lf': 'LeadFree HASL-RoHS', 'enig': 'ENIG-RoHS'}
COLORS = ['green', 'purple', 'red', 'yellow', 'blue', 'white', 'black']
VIAS = {'tented': 1, 'untented': 2, 'plugged': 3, 'filled': 4}
LAYERS = [1, 2, 4, 6, 8, 10, 12, 14, 16, 18, 20]
THICKNESSES = ['0.4', '0.6', '0.8', '1.0', '1.2', '1.6', '2.0']

# USD, the page of 2026-10-22: (Economic, Standard)
FEES = dict(setup=(8.18, 25.56), stencil=(1.53, 8.21), smt=(0.0016, 0.0016), hand=(0.0164, 0.0164), labor=(3.58, 3.58),
            feeder=(3.07, 1.53), confirm=(0.45, 0.45))
FEE_WORDS = dict(setup=r'Setup fee\s+\$([\d.]+)\s+\$([\d.]+)', stencil=r'\nStencil\s+\$([\d.]+)\s+\$([\d.]+)',
                 smt=r'SMT Assembly\s+[^$]*\$([\d.]+)/joint\s+[^$]*\$([\d.]+)/joint',
                 hand=r'Manual Assembly\s+[^$]*\$([\d.]+)/joint', labor=r'Hand-soldering Labor\s+\$([\d.]+)',
                 feeder=r'Feeder Loading\s+\$([\d.]+) Extend\s+\$([\d.]+)', confirm=r'Confirm Parts Placement\s+\$([\d.]+)')


def fetch(url, body=None):
    request = urllib.request.Request(url, data=None if body is None else json.dumps(body).encode(),
                                     headers={'Content-Type': 'application/json', 'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(request, timeout=30) as response:
        return response.read().decode()


def readFees():
    """(fees, where they came from). A fee the page no longer shows as expected keeps its value from FEES."""
    try:
        text = re.sub(r'\s*\n\s*', '\n', html.unescape(re.sub(r'<[^>]+>', '\n', fetch(FEE_URL))))
    except Exception as error:
        return dict(FEES), f'the fees of 2026-10-22: the fee page did not answer ({error})'
    fees, kept = {}, []
    for key, words in FEE_WORDS.items():
        found = re.search(words, text)
        if found:
            pair = [float(v) for v in found.groups()]
            fees[key] = (pair[0], pair[-1])
        else:
            fees[key] = FEES[key]
            kept.append(key)
    note = 'read from the fee page now'
    return fees, note + (f'; NOT found there, so from 2026-10-22: {", ".join(kept)}' if kept else '')


def bareBoard(size, layers, quantity, a):
    """The price of the bare boards, from the quote page's own request."""
    body = copy.deepcopy(REQUEST)
    body['pcbGoodsRequest'].update(
        stencilLength=size[0], stencilWidth=size[1], stencilLayer=layers, stencilCounts=quantity,
        stencilPly=a.thickness, adornColor=a.color.capitalize(), adornPut=FINISHES[a.finish],
        charFontColor='Black' if a.color == 'white' else 'White', cuprumThickness=a.outer_oz,
        insideCuprumThickness=a.inner_oz, adornBestrow=VIAS[a.vias])
    answer = json.loads(fetch(QUOTE_URL, body))
    if answer.get('code') != 200:
        sys.exit(f'JLCPCB would not price this board ({answer.get("message")}): check size, layers, thickness, quantity')
    return answer['data']['orderCountTolls']['dummyMoney']


# ---- what is on the board ---------------------------------------------------------------------------------------
def boardSize(folder, name):
    """Outline in mm from Edge.Cuts: lines, arcs by their three points, rectangles, circles and polygons."""
    root, xs, ys = parse((folder / f'{name}.kicad_pcb').read_text()), [], []
    for node in root:
        if not (isinstance(node, list) and node and str(node[0]).startswith('gr_')):
            continue
        layer = child(node, 'layer')
        if layer is None or atom(layer[1]) != 'Edge.Cuts':
            continue
        points = [child(node, k) for k in ('start', 'mid', 'end')]
        if child(node, 'pts') is not None:
            points += children(child(node, 'pts'), 'xy')
        points = [(float(p[1]), float(p[2])) for p in points if p is not None]
        if node[0] == 'gr_circle':
            (cx, cy), (ex, ey) = [(float(p[1]), float(p[2])) for p in (child(node, 'center'), child(node, 'end'))]
            radius = ((ex - cx) ** 2 + (ey - cy) ** 2) ** .5
            points = [(cx - radius, cy - radius), (cx + radius, cy + radius)]
        xs += [p[0] for p in points]
        ys += [p[1] for p in points]
    if not xs:
        sys.exit('no outline on Edge.Cuts: give --size')
    return round(max(xs) - min(xs), 2), round(max(ys) - min(ys), 2)


def fromBoard(folder, name):
    """(lines, size, layers, sides). A line: code, refs, each (parts per board), joints of one part, tht."""
    _, copper, footprints = readBoard(folder, name)
    groups = {}
    for fp in assembled(footprints):
        groups.setdefault(fp['props']['LCSC'], []).append(fp)
    lines = []
    for code, group in groups.items():
        tht = 'through_hole' in group[0]['flags']
        joints = {(p['number'], p['at']) for p in group[0]['pads'] if (p['kind'] == 'thru_hole') == tht}
        lines.append(dict(code=code, refs=[fp['ref'] for fp in group], each=len(group), joints=len(joints), tht=tht))
    lines.sort(key=lambda line: refOrder(line['refs'][0]))
    return lines, boardSize(folder, name), len(copper), {fp['side'] for fp in assembled(footprints)}


def fromBom(path):
    lines, guessed = [], 0
    for row in csv.DictReader(open(path, newline='', encoding='utf-8-sig')):
        code = next((row[k].strip() for k in row if k and k.strip().lower() in ('lcsc', 'lcsc part #', 'jlcpcb part #')
                     and row[k]), '')
        if not re.fullmatch(r'C\d+', code):
            continue
        refs = [r.strip() for r in (row.get('Designator') or row.get('Reference') or code).split(',')]
        joints = row.get('Joints')
        if not joints:
            guessed += 1
            joints = 2 if re.match(r'(R|C|L|D|FB|F)\d', refs[0]) else 8
        lines.append(dict(code=code, refs=refs, each=int(row.get('Quantity') or len(refs)), joints=int(joints),
                          tht=(row.get('Mount') or '').upper() == 'THT'))
    if not lines:
        sys.exit(f'no LCSC numbers in {path}')
    return lines, guessed


# ---- parts ------------------------------------------------------------------------------------------------------
def partPrices(codes):
    """{code: JLCPCB's entry, None when it has no such part}, kept in CACHE for half a day."""
    try:
        cache = json.loads(CACHE.read_text())
    except (OSError, ValueError):
        cache = {}
    todo = [c for c in codes if c not in cache or time.time() - cache[c]['at'] > KEEP]
    keep = ('componentLibraryType', 'preferredComponentFlag', 'stockCount', 'leastPatchNumber', 'lossNumber',
            'componentModelEn', 'componentSpecificationEn', 'componentPrices')
    with concurrent.futures.ThreadPoolExecutor(3) as pool:
        for code, found in zip(todo, pool.map(lookUp, todo)):
            if found == 'failed':
                sys.exit(f'JLCPCB did not answer for {code}; try again later')
            cache[code] = dict(at=time.time(), part=found and {k: found.get(k) for k in keep})
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    CACHE.write_text(json.dumps(cache))
    return {code: cache[code]['part'] for code in codes}


def linePrice(part, needed):
    """(pieces JLCPCB uses, price) for one line: its spares are added, and it has a minimum."""
    pieces = max(needed + (part['lossNumber'] or 0), part['leastPatchNumber'] or 0)
    price = 0.0
    for tier in sorted(part['componentPrices'] or [], key=lambda t: t['startNumber']):
        if pieces >= tier['startNumber'] or not price:
            price = tier['productPrice']
    return pieces, pieces * price


def service(layers, size, quantity, sides, a):
    """('Economic' or 'Standard', why)"""
    reasons = []
    if layers not in (2, 4, 6):
        reasons.append(f'{layers} layers')
    if quantity > 50:
        reasons.append('more than 50 boards')
    if len(sides) > 1:
        reasons.append('parts on both sides')
    if not .8 <= float(a.thickness) <= 1.6:
        reasons.append(f'{a.thickness} mm thick')
    if max(size) > 500 or min(size) > 470 or min(size) < 10:
        reasons.append('its size')
    if layers >= 4 and a.color != 'green':
        reasons.append(f'{a.color} mask on {layers} layers (seen on the order form for black; try other colors there)')
    return ('Standard', ', '.join(reasons)) if reasons else ('Economic', 'nothing on this board asks for Standard')


def main():
    top = argparse.ArgumentParser(prog='boardgen.price', description=__doc__,
                                  formatter_class=argparse.RawDescriptionHelpFormatter)
    top.add_argument('folder', nargs='?')
    top.add_argument('name', nargs='?')
    top.add_argument('--bom')
    top.add_argument('--size', help='WxH in mm')
    top.add_argument('--layers', type=int, choices=LAYERS)
    top.add_argument('--qty', default='5,30,100')
    top.add_argument('--color', default='green', choices=COLORS)
    top.add_argument('--finish', default='hasl', choices=FINISHES)
    top.add_argument('--vias', default='tented', choices=VIAS)
    top.add_argument('--thickness', default='1.6', choices=THICKNESSES)
    top.add_argument('--inner-oz', type=float, default=.5, choices=[.5, 1, 2])
    top.add_argument('--outer-oz', type=float, default=1, choices=[1, 2])
    top.add_argument('--rails', type=float, default=5, help='mm JLCPCB adds to two edges for assembly (0: none)')
    top.add_argument('--service', choices=['economic', 'standard'], help='instead of the one worked out')
    top.add_argument('--swap', action='append', default=[], metavar='C1=C2')
    top.add_argument('--bare', action='store_true', help='no assembly')
    top.add_argument('--compare', action='store_true', help='ask other houses too')
    a = top.parse_args()
    guessed, lines, sides = 0, [], {'F'}
    if a.folder and a.name:
        lines, size, layers, sides = fromBoard(Path(a.folder), a.name)
        layers = a.layers or layers
    elif a.size and a.layers:
        size, layers = None, a.layers
        if a.bom:
            lines, guessed = fromBom(a.bom)
    else:
        top.error('give FOLDER and NAME, or --size and --layers (and --bom)')
    if a.size:
        size = tuple(float(v) for v in a.size.lower().split('x'))
    if a.bare:
        lines = []
    for swap in a.swap:
        old, new = swap.split('=')
        if not any(line['code'] == old for line in lines):
            sys.exit(f'--swap: {old} is not on this board')
        for line in lines:
            line['code'] = new if line['code'] == old else line['code']
    merged = {}
    for line in lines:          # a swap can make two lines one
        if line['code'] in merged:
            merged[line['code']]['each'] += line['each']
            merged[line['code']]['refs'] += line['refs']
        else:
            merged[line['code']] = line
    lines = list(merged.values())
    parts = partPrices([line['code'] for line in lines])
    fees, fee_note = readFees() if lines else (FEES, '')
    quantities = [int(q) for q in a.qty.split(',')]
    made = (size[0], size[1] + 2 * a.rails) if lines and a.rails else size
    print(f'{size[0]:g} x {size[1]:g} mm, {layers} layers, {a.color}, {a.finish}, {a.thickness} mm'
          + (f'; made as {made[0]:g} x {made[1]:g} mm with assembly rails' if made != size else ''))
    columns, services, details = [], [], {}
    for quantity in quantities:
        rows = {'bare boards': bareBoard(made, layers, max(5, quantity), a)}      # it makes 5 at least
        kind, reason = ('', '')
        if lines:
            kind, reason = service(layers, made, quantity, sides, a)
            if a.service:
                kind, reason = a.service.capitalize(), 'as asked'
            k, both = (0, 1) if kind == 'Economic' else (1, len(sides))
            smt = [line for line in lines if not line['tht']]
            tht = [line for line in lines if line['tht']]
            loaded = [line for line in smt if parts[line['code']] and (
                k or (parts[line['code']]['componentLibraryType'] != 'base' and not parts[line['code']]['preferredComponentFlag']))]
            total = 0.0
            for line in lines:
                if parts[line['code']]:
                    pieces, price = linePrice(parts[line['code']], line['each'] * quantity)
                    details[(quantity, line['code'])] = (pieces, price, fees['feeder'][k] if line in loaded else 0.0)
                    total += price
            rows['parts'] = total
            rows['setup and stencil'] = (fees['setup'][k] + fees['stencil'][k]) * both
            rows['loading part types'] = fees['feeder'][k] * len(loaded)
            rows['machine soldering'] = fees['smt'][k] * quantity * sum(line['each'] * line['joints'] for line in smt)
            if tht:
                rows['hand soldering'] = fees['labor'][k] + fees['hand'][k] * quantity * sum(
                    line['each'] * line['joints'] for line in tht)
            rows['placement check'] = fees['confirm'][k]
        columns.append(rows)
        services.append((quantity, kind, reason, len(loaded) if lines else 0))
    names = list(dict.fromkeys(name for rows in columns for name in rows))
    print(f'\n{"USD":<28}' + ''.join(f'{f"{q} boards":>14}' for q in quantities))
    for name in names:
        print(f'{name:<28}' + ''.join(f'{rows[name]:>14.2f}' if name in rows else f'{"":>14}' for rows in columns))
    print(f'{"total, before shipping":<28}' + ''.join(f'{sum(rows.values()):>14.2f}' for rows in columns))
    print(f'{"each":<28}' + ''.join(f'{sum(rows.values()) / q:>14.2f}' for rows, q in zip(columns, quantities)))
    if a.compare:
        smd, tht = (sum(line['each'] for line in lines if line['tht'] == kind) for kind in (False, True))
        houses.compare(size, layers, quantities, a, len(lines), smd, tht, len(sides), [
            (rows['bare boards'], sum(rows.values()) - rows['bare boards'] - rows['parts'] if lines else None) for rows in columns])
    if not lines:
        return
    print()
    for quantity, kind, reason, count in services:
        print(f'{quantity} boards: {kind} assembly ({reason}); {count} of {len(lines)} part types pay for loading')
    first = quantities[0]
    print(f'\nWhat costs most at {first} boards (parts, then loading the reel):')
    ranked = sorted(lines, key=lambda line: -sum(details.get((first, line['code']), (0, 0, 0))[1:]))
    for line in ranked[:10]:
        if parts[line['code']]:
            pieces, price, load = details[(first, line['code'])]
            print(f'  {price + load:7.2f} = {price:6.2f} + {load:.2f}  {line["code"]:<10}{pieces:>5} x '
                  f'{(parts[line["code"]]["componentModelEn"] or "")[:28]:<29}{",".join(line["refs"])[:40]}')
    for line in lines:
        part, need = parts[line['code']], line['each'] * quantities[-1]
        if part is None:
            print(f'NOT PRICED: {line["code"]} ({",".join(line["refs"])[:40]}) is not in JLCPCB\'s list')
        elif not part['componentPrices']:
            print(f'NOT PRICED: {line["code"]} ({",".join(line["refs"])[:40]}) has no price there')
        elif part['stockCount'] < need:
            print(f'SHORT: {line["code"]} ({",".join(line["refs"])[:40]}) {part["stockCount"]} in stock, {quantities[-1]} boards need {need}')
    if guessed:
        print(f'joints guessed on {guessed} lines: add a Joints column, or price the KiCad board')
    print(f'Assembly fees: {fee_note}. Shipping, duty and tax are not included.')


if __name__ == '__main__':
    main()

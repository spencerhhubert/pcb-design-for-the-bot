"""Write a board's JLCPCB order package into its exports/ folder, from the generated .kicad_pcb alone (and the
schematic, for the pin names a check needs). Run it after the board's build and clean checks.

  NAME-REV-gerbers.zip        Gerbers of every copper layer the board has, paste, silkscreen, mask and edge, the
                              Gerber job file, and Excellon drill files (plated and unplated holes apart); the drill
                              maps (pdf) are kept beside the zip
  NAME-REV.d356               the IPC-D-356 netlist
  NAME-REV-bom-jlcpcb.csv     JLCPCB's BOM, one line per LCSC number
  NAME-REV-cpl-jlcpcb.csv     JLCPCB's placement file, corrected per LCSC number (jlc_parts.py)
  NAME-REV-fit-by-hand.txt    every footprint on the board that is not in the placement file, and why
  NAME-REV-checks.txt         the checks below, as printed
  NAME-REV-stock.txt          (with --stock) JLCPCB's class and stock for every BOM line, short lines first

(REV is left out of the names when NAME already ends in vREV.) KiCad's own files on the way (the loose Gerbers, its
position file, the netlist) are kept in exports/fab-work/.

What JLCPCB fits: a footprint in the BOM (not exclude_from_bom), in the position files (not
exclude_from_pos_files), not DNP, with an LCSC number. Every LCSC number it fits must have a placement correction, from
jlc_parts.py or the project's own jlc_parts.json (jlc_measure.py --write); the tool stops if one is missing.

Checks printed: the Gerber zip's contents, the copper layer count and board size from KiCad's job file; BOM and CPL
counts and that their designators agree; the CPL's positions against KiCad's own position file; and, with the fetched
EasyEDA footprints (--models, default the shared cache jlc_measure.py fills), where JLCPCB's footprint puts each pad
when placed by the CPL row, against the KiCad pad it must land on, pad 1 and worst pad, per part.

Coordinates are KiCad's page millimeters, y up (KiCad's absolute origin, as the Gerbers and drill files use).
Bottom parts: JLCPCB reads them seen from the top with the rotation mirrored, 180 minus KiCad's, plus the part's
correction (KiBot's notes on JLCPCB).

usage: python3 -m boardgen.fab FOLDER NAME [--models DIR] [--stock]"""
import csv
import json
import math
import os
import re
import shutil
import sys
import time
import urllib.request
import zipfile
from pathlib import Path

from .jlc_parts import corrections
from .kicad import kicadCli
from .sexpr import atom, child, children, parse

# the shared cache of EasyEDA footprints
MODELS = Path(os.environ.get('BOARDGEN_CACHE', Path.home() / '.cache' / 'boardgen')) / 'lcsc'
NON_COPPER = ['F.Paste', 'B.Paste', 'F.SilkS', 'B.SilkS', 'F.Mask', 'B.Mask', 'Edge.Cuts']
# JLCPCB's own parts page uses this address. It is not a documented API and may change.
STOCK_URL = 'https://jlcpcb.com/api/overseas-pcb-order/v1/shoppingCart/smtGood/selectSmtComponentList/v2'
BOARDS_WORTH = 5 * 10     # a BOM line is short when JLCPCB has fewer than this many boards' worth


def rotate(x, y, angle):
    """KiCad's rotation of a footprint's point: counter-clockwise on a page whose y points down (as board.py)."""
    a = math.radians(angle)
    return x * math.cos(a) + y * math.sin(a), -x * math.sin(a) + y * math.cos(a)


def refOrder(ref):
    letters = re.sub(r'\d.*', '', ref)
    digits = re.sub(r'\D', '', ref)
    return letters, int(digits) if digits else 0, ref


# ---- the board --------------------------------------------------------------------------------------------------
def readBoard(folder, name):
    """(title block, copper layer names, footprints). Each footprint: ref, footprint, side 'F'/'B', x, y, angle
    (page mm, y down), its properties, attribute flags, and its numbered pads: number, kind, lib (the pad in the
    library footprint's own axes, as drawn: unflipped on the back), at (on the page), size, and turn (its angle in
    the library footprint)."""
    root = parse((folder / f'{name}.kicad_pcb').read_text())
    title = {item[0]: atom(item[1]) for item in child(root, 'title_block')[1:] if isinstance(item, list)}
    copper = [atom(item[1]) for item in child(root, 'layers')[1:]
              if isinstance(item, list) and atom(item[1]).endswith('.Cu')]
    footprints = []
    for node in children(root, 'footprint'):
        side = 'B' if atom(child(node, 'layer')[1]) == 'B.Cu' else 'F'
        at = child(node, 'at')
        x, y, angle = float(at[1]), float(at[2]), float(at[3]) if len(at) > 3 else 0.0
        props = {atom(p[1]): atom(p[2]) for p in children(node, 'property')}
        attr = child(node, 'attr')
        flags = {a for a in (attr[1:] if attr else []) if not isinstance(a, list)}
        for flag in ('dnp', 'exclude_from_bom', 'exclude_from_pos_files'):
            item = child(node, flag)     # KiCad may write them as their own (flag yes) items
            if item is not None and (len(item) == 1 or item[1] == 'yes'):
                flags.add(flag)
        pads = []
        for pad in children(node, 'pad'):
            number, kind = atom(pad[1]), pad[2]
            if kind == 'np_thru_hole' or not number:
                continue
            pat, size = child(pad, 'at'), child(pad, 'size')
            px, py = float(pat[1]), float(pat[2])
            turn = (float(pat[3]) if len(pat) > 3 else 0.0) - angle
            dx, dy = rotate(px, py, angle)
            pads.append(dict(number=number, kind=kind, lib=(px, -py if side == 'B' else py), at=(x + dx, y + dy),
                             size=(float(size[1]), float(size[2])), turn=(-turn if side == 'B' else turn) % 360,
                             page_turn=float(pat[3]) if len(pat) > 3 else 0.0))
        courtyard = []      # the corners of its courtyard drawing, library axes
        for item in node:
            if isinstance(item, list) and item and item[0] in ('fp_line', 'fp_rect', 'fp_poly', 'fp_arc'):
                layer = child(item, 'layer')
                if layer is None or not atom(layer[1]).endswith('CrtYd'):
                    continue
                points = [child(item, k) for k in ('start', 'end', 'mid')] + \
                    (children(child(item, 'pts'), 'xy') if child(item, 'pts') is not None else [])
                for p in points:
                    if p is not None:
                        courtyard.append((float(p[1]), -float(p[2]) if side == 'B' else float(p[2])))
        footprints.append(dict(ref=props.get('Reference', ''), footprint=atom(node[1]), side=side, x=x, y=y,
                               angle=angle, props=props, flags=flags, pads=pads, courtyard=courtyard))
    footprints.sort(key=lambda f: refOrder(f['ref']))
    return title, copper, footprints


def reasonNotPlaced(fp):
    """Why JLCPCB does not place this footprint, or '' when it does."""
    p, f = fp['props'], fp['flags']
    if 'exclude_from_bom' in f:
        return 'not in the BOM'
    if 'dnp' in f:
        return 'DNP'
    if 'exclude_from_pos_files' in f:
        return 'excluded from position files'
    if not p.get('LCSC'):
        return 'no LCSC number'
    return ''


def assembled(footprints):
    return [fp for fp in footprints if not reasonNotPlaced(fp)]


def stem(name, rev):
    return name if name.endswith(f'v{rev}') else f'{name}-{rev}'


# ---- BOM, CPL and the hand-fitted list --------------------------------------------------------------------------
def bomLines(parts):
    groups = {}
    for fp in parts:
        groups.setdefault(fp['props']['LCSC'], []).append(fp)
    lines = []
    for code, group in groups.items():
        values = sorted({fp['props'].get('Value', '') for fp in group})
        names = sorted({fp['footprint'].split(':', 1)[-1] for fp in group})
        mpn = group[0]['props'].get('MPN', '')
        # one number on parts whose values differ is a wrong number when they are passives (10k and 1k on one
        # reel); connectors labeled by their use ("lamp 1", "lamp 2") are one part
        passive = {re.sub(r'\d.*', '', fp['ref']) for fp in group} <= {'R', 'C', 'L', 'FB'}
        clash = len({v.split()[0] if v else '' for v in values}) > 1 if passive else False
        lines.append(dict(code=code, refs=[fp['ref'] for fp in group], values=values,
                          value=values[0] if len(values) == 1 else (mpn or ' / '.join(values)),
                          footprint=' / '.join(names), mpn=mpn, clash=clash or len(names) > 1))
    return sorted(lines, key=lambda line: refOrder(line['refs'][0]))


def writeBom(path, lines):
    with open(path, 'w', newline='') as handle:
        out = csv.writer(handle)
        out.writerow(['Comment', 'Designator', 'Footprint', 'JLCPCB Part #', 'Quantity'])
        for line in lines:
            out.writerow([line['value'], ','.join(line['refs']), line['footprint'], line['code'], len(line['refs'])])


def placement(fp, table):
    """(mid x, mid y, layer, rotation) as JLCPCB reads them: page mm with y up, the part's EasyEDA origin, and
    the angle JLCPCB turns its own footprint by."""
    offset, (dx, dy) = table[fp['props']['LCSC']][:2]
    if fp['side'] == 'B':
        dy = -dy
    ox, oy = rotate(dx, dy, fp['angle'])
    rotation = ((180 - fp['angle']) if fp['side'] == 'B' else fp['angle']) + offset
    return fp['x'] + ox, -(fp['y'] + oy), 'Bottom' if fp['side'] == 'B' else 'Top', rotation % 360


def writeCpl(path, parts, table):
    rows = []
    with open(path, 'w', newline='') as handle:
        out = csv.writer(handle)
        out.writerow(['Designator', 'Mid X', 'Mid Y', 'Layer', 'Rotation'])
        for fp in parts:
            mid_x, mid_y, layer, rotation = placement(fp, table)
            rotation = round(rotation, 4) % 360
            out.writerow([fp['ref'], f'{mid_x:.4f}mm', f'{mid_y:.4f}mm', layer, f'{rotation:g}'])
            rows.append((fp['ref'], mid_x, mid_y, layer, rotation))
    return rows


def writeHandList(path, footprints, title):
    fit, nothing = [], []
    for fp in footprints:
        why = reasonNotPlaced(fp)
        if not why:
            continue
        p = fp['props']
        side = 'back' if fp['side'] == 'B' else 'front'
        if why == 'not in the BOM':
            nothing.append(f'  {fp["ref"]:<8} {p.get("Value", ""):<24} {fp["footprint"].split(":", 1)[-1]}')
            continue
        what = ', '.join(v for v in (p.get('MPN', ''), p.get('Manufacturer', ''),
                                     f'LCSC {p["LCSC"]}' if p.get('LCSC') else '') if v)
        lines = [f'{fp["ref"]}  {p.get("Value", "")}  ({fp["footprint"].split(":", 1)[-1]}, {side})',
                 f'    why: {why}']
        if what:
            lines.append(f'    part: {what}')
        if p.get('Fitted'):
            lines.append(f'    fitted: {p["Fitted"]}')
        if p.get('Note'):
            lines.append(f'    note: {p["Note"]}')
        fit.append('\n'.join(lines))
    text = [f'{title.get("title", "")} rev {title.get("rev", "")}: parts JLCPCB does not place', '',
            f'To fit after delivery ({len(fit)}):', ''] + (fit or ['  none']) + [
            '', f'Nothing to fit: footprints that are not parts (not in the BOM: holes, test pads, marks) '
            f'({len(nothing)}):'] + (nothing or ['  none'])
    path.write_text('\n'.join(text) + '\n')
    return len(fit), len(nothing)


# ---- Gerbers, drills, netlist -----------------------------------------------------------------------------------
def writeGerbers(folder, name, copper, base, out):
    gerbers = out / 'fab-work' / 'gerbers'      # KiCad's files, zipped below; the work folder is not part of the package
    shutil.rmtree(gerbers, ignore_errors=True)
    gerbers.mkdir(parents=True)
    order = [layer for layer in ('F.Cu', 'In1.Cu', 'In2.Cu', 'In3.Cu', 'In4.Cu', 'B.Cu') if layer in copper]
    order += [layer for layer in copper if layer not in order]
    kicadCli(['pcb', 'export', 'gerbers', '--check-zones', '--subtract-soldermask', '--layers',
         ','.join(order + NON_COPPER), '--output', str(gerbers) + '/', f'{name}.kicad_pcb'], folder)
    kicadCli(['pcb', 'export', 'drill', '--format', 'excellon', '--excellon-units', 'mm',
         '--excellon-separate-th', '--generate-map', '--map-format', 'pdf', '--output', str(gerbers) + '/',
         f'{name}.kicad_pcb'], folder)
    for old in out.glob(f'{base}-drill-map-*.pdf'):
        old.unlink()
    zipped = out / f'{base}-gerbers.zip'
    with zipfile.ZipFile(zipped, 'w', zipfile.ZIP_DEFLATED) as archive:
        for item in sorted(gerbers.iterdir()):
            if item.suffix == '.pdf':
                kind = 'NPTH' if 'NPTH' in item.name else 'PTH'
                shutil.copy(item, out / f'{base}-drill-map-{kind}.pdf')
            else:
                archive.write(item, item.name)
    job = json.loads(next(gerbers.glob('*.gbrjob')).read_text())
    return zipped, job, order


def writeNetlist(folder, name, path):
    kicadCli(['pcb', 'export', 'ipcd356', '--output', str(path), f'{name}.kicad_pcb'], folder)


# ---- checks -----------------------------------------------------------------------------------------------------
def checkZip(zipped, job, order, say):
    names = zipfile.ZipFile(zipped).namelist()
    say(f'Gerber zip {zipped.name}: {len(names)} files')
    for item in names:
        say(f'  {item}')
    specs = job.get('GeneralSpecs', {})
    size = specs.get('Size', {})
    say(f'job file: {specs.get("LayerNumber")} copper layers, board {size.get("X")} x {size.get("Y")} mm, '
        f'{specs.get("BoardThickness")} mm thick, finish {specs.get("Finish", "?")}')
    problems = []
    if specs.get('LayerNumber') != len(order):
        problems.append(f'job file says {specs.get("LayerNumber")} copper layers, the board has {len(order)}')
    functions = [f.get('FileFunction', '') for f in job.get('FilesAttributes', [])]
    copper = [f for f in functions if f.startswith('Copper')]
    if len(copper) != len(order):
        problems.append(f'{len(copper)} copper Gerbers in the job file, {len(order)} layers on the board')
    if not any(item.endswith('.drl') for item in names):
        problems.append('no drill file in the zip')
    for kind in ('F_Paste', 'B_Paste', 'F_Silkscreen', 'B_Silkscreen', 'F_Mask', 'B_Mask', 'Edge_Cuts'):
        if not any(kind in item for item in names):
            problems.append(f'no {kind} Gerber in the zip')
    for problem in problems:
        say(f'  PROBLEM: {problem}')
    if not problems:
        say(f'  copper {", ".join(order)}; drill files {", ".join(i for i in names if i.endswith(".drl"))}: as expected')
    return problems


def checkCounts(lines, bom, cpl, say):
    """The BOM and CPL as written, read back."""
    bom_rows = list(csv.DictReader(open(bom)))
    cpl_rows = list(csv.DictReader(open(cpl)))
    bom_refs = [ref for row in bom_rows for ref in row['Designator'].split(',')]
    cpl_refs = [row['Designator'] for row in cpl_rows]
    say(f'BOM: {len(bom_rows)} lines, {len(bom_refs)} designators; CPL: {len(cpl_rows)} rows')
    problems = []
    if any(int(row['Quantity']) != len(row['Designator'].split(',')) for row in bom_rows):
        problems.append('a BOM line\'s quantity is not its count of designators')
    if set(bom_refs) ^ set(cpl_refs):
        problems.append(f'only in the BOM: {sorted(set(bom_refs) - set(cpl_refs))}; '
                        f'only in the CPL: {sorted(set(cpl_refs) - set(bom_refs))}')
    if len(bom_refs) != len(set(bom_refs)) or len(cpl_refs) != len(set(cpl_refs)):
        problems.append('a designator is listed twice')
    for line in lines:
        if line['clash']:
            problems.append(f'{line["code"]} is on parts with different values or footprints: '
                            f'{" / ".join(line["values"])} | {line["footprint"]} ({",".join(line["refs"])})')
        elif len(line['values']) > 1:
            say(f'  one part under several labels, the BOM names it {line["value"]!r}: {line["code"]} '
                f'({" / ".join(line["values"])})')
    for problem in problems:
        say(f'  PROBLEM: {problem}')
    if not problems:
        say('  every CPL designator is in the BOM and every BOM designator in the CPL')
    return problems


def checkAgainstKicad(folder, name, rows, footprints, table, out, say):
    """KiCad's own position file (absolute origin, mm) against the CPL: for parts whose correction has no shift, the
    positions must be the same; for top parts, the rotation must be KiCad's plus the correction."""
    pos = out / 'fab-work' / f'{name}-kicad-pos.csv'
    pos.parent.mkdir(exist_ok=True)
    kicadCli(['pcb', 'export', 'pos', '--format', 'csv', '--units', 'mm', '--side', 'both',
         '--output', str(pos), f'{name}.kicad_pcb'], folder)
    kicad = {r['Ref']: r for r in csv.DictReader(open(pos))}
    by_ref = {fp['ref']: fp for fp in footprints}
    worst_pos, worst_rot, problems = 0.0, 0.0, []
    for ref, mid_x, mid_y, layer, rotation in rows:
        k = kicad.get(ref)
        if k is None:
            problems.append(f'{ref} is not in KiCad\'s position file')
            continue
        offset, (dx, dy) = table[by_ref[ref]['props']['LCSC']][:2]
        if dx == 0 and dy == 0:
            worst_pos = max(worst_pos, math.dist((mid_x, mid_y), (float(k['PosX']), float(k['PosY']))))
        if layer == 'Top':
            turn = abs((rotation - float(k['Rot']) - offset + 180) % 360 - 180)
            worst_rot = max(worst_rot, turn)
    say(f'against KiCad\'s position file: worst position difference {worst_pos:.4f} mm (parts with no shift), '
        f'worst rotation difference {worst_rot:.3f} degrees (top parts, correction taken out)')
    if worst_pos > 0.001 or worst_rot > 0.01:
        problems.append('the CPL does not follow KiCad\'s position file')
    for problem in problems:
        say(f'  PROBLEM: {problem}')
    return problems


def jlcPadsPlaced(row, theirs):
    """Where JLCPCB's footprint puts each of its pads, placed by a CPL row: page mm, y up. THEIRS: (number, x, y) in
    the EasyEDA footprint's own axes (y down, as converted). A bottom part is seen from below: turned there, then
    mirrored left to right onto the top view."""
    _, mid_x, mid_y, layer, rotation = row
    a = math.radians(rotation)
    placed = {}
    for number, qx, qy in theirs:
        ux, uy = qx, -qy
        rx, ry = ux * math.cos(a) - uy * math.sin(a), ux * math.sin(a) + uy * math.cos(a)
        if layer == 'Bottom':
            rx = -rx
        placed.setdefault(number, []).append((mid_x + rx, mid_y + ry))
    return placed


def onPagePad(point, pad):
    """Whether POINT (page mm, y up) lies on PAD's copper on the board, taken as its rectangle."""
    lx, ly = rotate(point[0] - pad['at'][0], -point[1] - pad['at'][1], -pad['page_turn'])
    return abs(lx) <= pad['size'][0] / 2 + 1e-6 and abs(ly) <= pad['size'][1] / 2 + 1e-6


def checkPads(folder, name, rows, footprints, table, models, say):
    """For every placed part, JLCPCB's pads where its CPL row puts them, against the KiCad pads they must land on
    (paired as jlc_measure pairs them: by pin name where the names carry polarity, else by number). Printed for
    every part that is not a two-pad passive, and for any part that misses: the pad JLCPCB numbers 1 and the KiCad
    pad under it, how far apart their centers are, the worst pair, how far apart the two pad patterns' middles are
    (the body: land patterns differ, evenly about it), and whether every JLCPCB pad center lies on KiCad copper."""
    from . import jlc_measure
    names = jlc_measure.kicadPinNames(folder, name)
    by_ref = {fp['ref']: fp for fp in footprints}
    report, problems, missing = {}, [], set()
    say('pad check: JLCPCB\'s footprint placed by its CPL row against KiCad\'s pads on the board (page mm, y up)')
    say(f'  {"ref":<7} {"LCSC":<10} {"pad":>4}->{"pad":<4} {"JLCPCB pad at":>19} {"KiCad pad at":>19} '
        f'{"miss":>6} {"worst":>6} {"middle":>6} on-copper')
    for row in rows:
        fp = by_ref[row[0]]
        code = fp['props']['LCSC']
        our_names = names.get(fp['ref'], {})
        found = jlc_measure.establish(models, code, fp, our_names)
        if found is None:
            missing.add(code)
            continue
        pairs, status = found['pairs'], found['status']
        placed = jlcPadsPlaced(row, jlc_measure.easyedaPads(models, code))
        count = {}
        for pad in fp['pads']:
            count[pad['number']] = count.get(pad['number'], 0) + 1
        ours = {pad['number']: pad for pad in fp['pads'] if count[pad['number']] == 1}
        used = [(t, o) for t, o in pairs.items() if len(placed.get(t, [])) == 1 and o in ours]
        if not used:           # pad numbers that repeat, or that the two footprints give differently
            same = set(placed) == {pad['number'] for pad in fp['pads']}
            off = [number for number, points in placed.items() for point in points
                   if not any((pad['number'] == number or not same) and onPagePad(point, pad) for pad in fp['pads'])]
            say(f'  {fp["ref"]:<7} {code:<10} no pad number to pair by: '
                f'{"SOME PADS OFF COPPER" if off else "each on its own number" if same else "all on copper, numbered differently"}')
            if off:
                problems.append(f'{fp["ref"]} {code}: JLCPCB\'s pads {", ".join(off)} land off KiCad\'s: check this '
                                f'footprint against the part\'s datasheet, or pick another part')
            elif not same:
                say(f'          JLCPCB numbers its pads {", ".join(sorted(placed))}: check in the datasheet which are joined')
            continue
        miss = {t: math.dist(placed[t][0], (ours[o]['at'][0], -ours[o]['at'][1])) for t, o in used}
        on = all(onPagePad(placed[t][0], ours[o]) for t, o in used)
        a = jlc_measure.center([placed[t][0] for t, _ in used])
        b = jlc_measure.center([(ours[o]['at'][0], -ours[o]['at'][1]) for _, o in used])
        middle = math.dist(a, b)
        first = '1' if '1' in miss else sorted(miss, key=lambda n: (len(n), n))[0]
        partner = dict(used)[first]
        worst = max(miss.values())
        letters = re.sub(r'\d.*', '', fp['ref'])
        passive = (len(fp['pads']) == 2 and letters in jlc_measure.PASSIVE
                   and 'Polarized' not in our_names.get('_lib', ''))
        report.setdefault((letters, fp['footprint'].split(':', 1)[-1]), []).append(
            (round(middle, 3), worst, on, fp['ref'], code))
        bad = middle > 0.1 or not on
        if not passive or bad:
            p1, k1 = placed[first][0], (ours[partner]['at'][0], -ours[partner]['at'][1])
            say(f'  {fp["ref"]:<7} {code:<10} {first:>4}->{partner:<4} ({p1[0]:8.3f},{p1[1]:8.3f}) '
                f'({k1[0]:8.3f},{k1[1]:8.3f}) {miss[first]:6.3f} {worst:6.3f} {middle:6.3f} '
                f'{"yes" if on else "NO"}{ {"names": "  (paired by pin name)", "position": "  (paired by position: EasyEDA numbers the row the other way)"}.get(status, "")}')
        if bad:
            problems.append(f'{fp["ref"]} {code}: JLCPCB\'s pads {"off KiCad copper" if not on else ""} '
                            f'middle {middle:.3f} mm from KiCad\'s')
    say('  worst per part type (middle of the pad patterns apart; worst pad center apart; all on copper):')
    for (letters, footprint), found in sorted(report.items()):
        middle, worst, on, ref, code = max(found)
        say(f'    {letters:<4} {footprint:<62} {len(found):>3} parts: middle {middle:.3f}, worst pad '
            f'{max(f[1] for f in found):.3f}, {"all on copper" if all(f[2] for f in found) else "SOME OFF COPPER"} '
            f'({ref} {code})')
    if missing:
        problems.append(f'pads not checked, EasyEDA footprint not fetched (run boardgen.jlc_measure first): '
                        f'{", ".join(sorted(missing))}')
    for problem in problems:
        say(f'  PROBLEM: {problem}')
    return problems


# ---- stock --------------------------------------------------------------------------------------------------------
def search(words, size=10):
    """Parts in JLCPCB's library matching WORDS, as its own parts page lists them, or 'failed'."""
    body = json.dumps({'keyword': words, 'currentPage': 1, 'pageSize': size, 'searchType': 2}).encode()
    request = urllib.request.Request(STOCK_URL, data=body,
                                     headers={'Content-Type': 'application/json', 'User-Agent': 'Mozilla/5.0'})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                data = json.load(response)
            return ((data.get('data') or {}).get('componentPageInfo') or {}).get('list') or []
        except Exception:
            time.sleep(2 + 3 * attempt)
    return 'failed'


def lookUp(code):
    found = search(code)
    return found if found == 'failed' else next((c for c in found if c.get('componentCode') == code), None)


def writeStock(path, lines, say):
    rows = []
    for line in lines:
        found = lookUp(line['code'])
        time.sleep(0.4)
        need = len(line['refs']) * BOARDS_WORTH
        if found == 'failed' or found is None:
            rows.append((0, line, 'not found' if found is None else 'lookup failed', 0, need))
            continue
        kind = 'basic' if found.get('componentLibraryType') == 'base' else (
            'extended (preferred)' if found.get('preferredComponentFlag') else 'extended')
        stock = found.get('stockCount') or 0
        rows.append((0 if stock < need else 1, line, kind, stock, need))
    rows.sort(key=lambda r: (r[0], r[3] / max(r[4], 1)))
    text = [f'JLCPCB stock, read {time.strftime("%Y-%m-%d %H:%M")}; short = under {BOARDS_WORTH} boards\' worth',
            f'{"":<6} {"LCSC":<10} {"class":<21} {"stock":>9} {"need":>6}  qty  value / designators']
    for short, line, kind, stock, need in rows:
        flag = 'SHORT' if not short else ''
        text.append(f'{flag:<6} {line["code"]:<10} {kind:<21} {stock:>9} {need:>6}  {len(line["refs"]):>3}  '
                    f'{line["value"]} / {",".join(line["refs"])}')
    path.write_text('\n'.join(text) + '\n')
    for item in text:
        say(item)
    return [r for r in rows if not r[0]]


# ---- main -------------------------------------------------------------------------------------------------------
def main():
    args = sys.argv[1:]
    folder, name = Path(args[0]).resolve(), args[1]
    models = Path(args[args.index('--models') + 1]).resolve() if '--models' in args else MODELS
    table = corrections(folder)
    title, copper, footprints = readBoard(folder, name)
    rev = title.get('rev', '')
    base = stem(name, rev)
    out = folder / 'exports'
    out.mkdir(exist_ok=True)
    parts = assembled(footprints)
    missing = sorted({fp['props']['LCSC'] for fp in parts} - set(table))
    if missing:
        raise SystemExit(f'no placement correction for {", ".join(missing)}: run python3 -m boardgen.jlc_measure '
                         f'{args[0]} {name} --write')
    report = []

    def say(text):
        print(text)
        report.append(text)

    say(f'{title.get("title", name)} rev {rev}: {len(footprints)} footprints, {len(parts)} placed by JLCPCB')
    problems = []
    zipped, job, order = writeGerbers(folder, name, copper, base, out)
    writeNetlist(folder, name, out / f'{base}.d356')
    lines = bomLines(parts)
    bom, cpl = out / f'{base}-bom-jlcpcb.csv', out / f'{base}-cpl-jlcpcb.csv'
    writeBom(bom, lines)
    rows = writeCpl(cpl, parts, table)
    fit, nothing = writeHandList(out / f'{base}-fit-by-hand.txt', footprints, title)
    say(f'fit by hand: {fit} parts; {nothing} footprints with nothing to fit')
    problems += checkZip(zipped, job, order, say)
    problems += checkCounts(lines, bom, cpl, say)
    problems += checkAgainstKicad(folder, name, rows, footprints, table, out, say)
    problems += checkPads(folder, name, rows, footprints, table, models, say)
    unverified = sorted({fp['props']['LCSC'] for fp in parts if table[fp['props']['LCSC']][2].startswith('UNVERIFIED')})
    for code in unverified:
        refs = [fp['ref'] for fp in parts if fp['props']['LCSC'] == code]
        say(f'unverified correction: {code} ({",".join(refs)}): {table[code][2]}')
    if '--stock' in args:
        short = writeStock(out / f'{base}-stock.txt', lines, say)
        say(f'stock: {len(short)} of {len(lines)} lines short or not found')
    say(f'problems: {len(problems)}')
    (out / f'{base}-checks.txt').write_text('\n'.join(report) + '\n')
    print('wrote', ', '.join(sorted(p.name for p in out.iterdir() if p.is_file() and p.name.startswith(base))))
    sys.exit(1 if problems else 0)


if __name__ == '__main__':
    main()

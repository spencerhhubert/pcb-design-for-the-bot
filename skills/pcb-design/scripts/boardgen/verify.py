"""Checks KiCad's DRC does not make, on the saved board after boardgen.checks has run erc and drc (it reads their
reports and the refilled zones). Standard library only.

  reports     ERC and DRC reports are there and clean but for allowed warnings
  rules       the project's minimums are no looser than the fabricator's, vias tented, no blind vias or microvias
  size        the outline, and with --max-size whether it fits with 5 mm assembly rails on its two long edges
  holes       nothing but the reference net's copper, filled zones included, within reach of a mounting hole's screw
  plane       on 4 layers, the In1 plane covers most of the board, and no back track runs over a gap in In2's copper
  silk        text no smaller than the fabricator prints, and on the board
  plugs       every side-entry connector faces out of its nearest edge and reaches it
  baseline    with --baseline, no pad changed net against an earlier exports/pads.json
  project     the board's own requirements, from FOLDER/verify.json:
      {"hole_keepout": 3.5, "reference_net": "GND", "allowed_warnings": {"silk_overlap": 3},
       "min_width": {"MOTOR_*": 0.7},
       "vias": [{"ref": "U1", "net": "GND", "within": 1.6, "min": 5, "why": "thermal pad"}],
       "near": [{"ref": "D1", "to": "J1", "mm": 8, "why": "ESD at the plug"}],
       "skew": [{"nets": ["USB_DP", "USB_DM"], "mm": 4}]}

Exit status 1 when anything fails. Passing is not a review: it says these mistakes are absent.
usage: python3 -m boardgen.verify FOLDER NAME [--max-size 100x100] [--baseline PADS.json] [--gap 1.2]"""
import argparse
import fnmatch
import json
import math
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

from .board import PAGE_ORIGIN
from .sexpr import atom, child, children, parse

# The least a standard, no-surcharge JLCPCB order holds reliably, with some margin. Another fabricator: change them.
FLOORS = {'min_clearance': 0.12, 'min_track_width': 0.12, 'min_copper_edge_clearance': 0.3, 'min_hole_clearance': 0.25,
          'min_hole_to_hole': 0.25, 'min_through_hole_diameter': 0.3, 'min_via_diameter': 0.45,
          'min_via_annular_width': 0.1, 'min_text_height': 1.0, 'min_text_thickness': 0.15}
RAIL = 5.0
SIDE_ENTRY = ('Horizontal', 'USB_C_Receptacle', 'USB_Micro', 'BarrelJack')


# ---- geometry ---------------------------------------------------------------------------------------------------
def segmentDistance(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    length = dx * dx + dy * dy
    t = 0.0 if length == 0 else max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / length))
    return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy)


def inside(p, points):
    found = False
    ax, ay = points[-1]
    for bx, by in points:
        if (by > p[1]) != (ay > p[1]) and p[0] < (ax - bx) * (p[1] - by) / (ay - by) + bx:
            found = not found
        ax, ay = bx, by
    return found


def polygonDistance(p, points):
    if inside(p, points):
        return 0.0
    return min(segmentDistance(p, points[i - 1], points[i]) for i in range(len(points)))


def area(points):
    return abs(sum(points[i - 1][0] * points[i][1] - points[i][0] * points[i - 1][1] for i in range(len(points)))) / 2


def bounds(points):
    xs, ys = [p[0] for p in points], [p[1] for p in points]
    return min(xs), min(ys), max(xs), max(ys)


def padDistance(p, pad):
    a = math.radians(pad['angle'])
    dx, dy = p[0] - pad['x'], p[1] - pad['y']
    u, v = dx * math.cos(a) - dy * math.sin(a), dx * math.sin(a) + dy * math.cos(a)
    return math.hypot(max(abs(u) - pad['w'] / 2, 0), max(abs(v) - pad['h'] / 2, 0))


# ---- the saved board --------------------------------------------------------------------------------------------
def point(node):
    return float(node[1]) - PAGE_ORIGIN[0], float(node[2]) - PAGE_ORIGIN[1]


def corners(node):
    """Every start, mid, end and polygon point of a drawing."""
    found = [child(node, key) for key in ('start', 'mid', 'end')]
    pts = child(node, 'pts')
    return [item for item in found if item is not None] + (children(pts, 'xy') if pts is not None else [])


def netOf(node):
    net = child(node, 'net')
    return atom(net[-1]) if net is not None else ''


def readBoard(path):
    root = parse(path.read_text())
    tracks = [dict(a=point(child(s, 'start')), b=point(child(s, 'end')), width=float(child(s, 'width')[1]),
                   layer=atom(child(s, 'layer')[1]), net=netOf(s)) for s in children(root, 'segment')]
    vias = [dict(at=point(child(v, 'at')), size=float(child(v, 'size')[1]), net=netOf(v))
            for v in children(root, 'via')]
    fills = []
    for zone in children(root, 'zone'):
        for fill in children(zone, 'filled_polygon'):
            points = [point(xy) for xy in children(child(fill, 'pts'), 'xy')]
            if len(points) > 2:
                fills.append(dict(net=netOf(zone), layer=atom(child(fill, 'layer')[1]), points=points,
                                  box=bounds(points)))
    edge, texts = [], []
    for kind in ('gr_line', 'gr_arc', 'gr_rect', 'gr_poly'):
        for item in children(root, kind):
            if atom(child(item, 'layer')[1]) == 'Edge.Cuts':
                edge += [point(xy) for xy in corners(item)]
    for item in children(root, 'gr_text'):
        if atom(child(item, 'layer')[1]).endswith('.SilkS'):
            font = child(child(item, 'effects'), 'font')
            thickness = child(font, 'thickness')
            texts.append(dict(text=atom(item[1]), at=point(child(item, 'at')), height=float(child(font, 'size')[1]),
                              thickness=float(thickness[1]) if thickness else 0.15))
    tenting = child(child(root, 'setup'), 'tenting')
    return dict(tracks=tracks, vias=vias, fills=fills, box=bounds(edge) if edge else None, texts=texts, root=root,
                layers=sum(1 for item in child(root, 'layers')[1:] if atom(item[1]).endswith('.Cu')),
                tented=tenting is not None and all(atom(child(tenting, side)[1]) == 'yes' for side in ('front', 'back')
                                                   if child(tenting, side) is not None))


# ---- the checks: each yields (passed, text) ---------------------------------------------------------------------
def checkReports(folder, name, spec):
    allowed = spec.get('allowed_warnings', {})
    for kind in ('erc', 'drc'):
        path = folder / 'exports' / f'{name}.{kind}.json'
        if not path.exists():
            yield False, f'{kind}: no report; run python3 -m boardgen.checks {folder} {name} erc drc first'
            continue
        report = json.loads(path.read_text())
        found = report.get('violations', []) + [v for s in report.get('sheets', []) for v in s.get('violations', [])]
        errors = Counter(v['type'] for v in found if v['severity'] == 'error')
        warnings = Counter(v['type'] for v in found if v['severity'] == 'warning')
        over = {k: n for k, n in warnings.items() if n > allowed.get(k, 0)}
        loose, parity = len(report.get('unconnected_items', [])), len(report.get('schematic_parity', []))
        clean = not (errors or over or loose or parity)
        yield clean, (f'{kind}: {sum(errors.values())} errors, {sum(warnings.values())} warnings, {loose} unconnected, '
                      f'{parity} parity' + (f'; not allowed: {dict(errors) or ""} {over or ""}' if not clean else ''))


def checkRules(folder, name, board):
    rules = json.loads((folder / f'{name}.kicad_pro').read_text())['board']['design_settings']['rules']
    loose = [f'{key} {rules.get(key)} < {floor}' for key, floor in FLOORS.items() if (rules.get(key) or 0) < floor - 1e-6]
    loose += [key for key in ('allow_blind_buried_vias', 'allow_microvias') if rules.get(key)]
    yield not loose, 'rules: ' + ('looser than the fabricator holds: ' + ', '.join(loose) if loose else
                                  'no looser than the fabricator holds')
    yield board['tented'], 'vias: ' + ('tented on both sides' if board['tented'] else 'not tented on both sides')


def checkSize(board, limit):
    x0, y0, x1, y1 = board['box']
    long, short = sorted((x1 - x0, y1 - y0), reverse=True)
    text = f'size: {x1 - x0:.2f} x {y1 - y0:.2f} mm, {long:.2f} x {short + 2 * RAIL:.2f} with assembly rails'
    if limit:
        most = sorted((float(v) for v in limit.lower().split('x')), reverse=True)
        yield long <= most[0] + 1e-6 and short + 2 * RAIL <= most[1] + 1e-6, f'{text} (limit {limit})'
    else:
        yield True, text


def checkHoles(board, pads, spec):
    keep, reference = spec.get('hole_keepout', 3.5), spec.get('reference_net', 'GND')
    holes = {}                          # a plated hole's ring may have vias in it, pads too: its widest pad is the hole
    for pad in pads:
        if re.fullmatch(r'H\d+', pad['ref']) and pad['w'] > holes.get(pad['ref'], {'w': 0})['w']:
            holes[pad['ref']] = pad
    for hole in holes.values():
        at = (hole['x'], hole['y'])
        near = [(segmentDistance(at, t['a'], t['b']) - t['width'] / 2, f'track {t["net"]} on {t["layer"]}')
                for t in board['tracks'] if t['net'] != reference]
        near += [(math.dist(at, v['at']) - v['size'] / 2, f'via {v["net"]}') for v in board['vias'] if v['net'] != reference]
        near += [(padDistance(at, p), f'pad {p["ref"]}.{p["pad"]}') for p in pads
                 if p['ref'] != hole['ref'] and p['net'] not in ('', reference)]
        near += [(polygonDistance(at, f['points']), f'zone {f["net"]} on {f["layer"]}') for f in board['fills']
                 if f['net'] not in ('', reference)]
        distance, what = min(near, default=(99.0, 'nothing'))
        yield distance >= keep - 0.02, f'hole {hole["ref"]}: nearest other copper {distance:.2f} mm ({what}), wants {keep}'


def checkPlanes(board, pads, spec, limit):
    if board['layers'] < 4:
        return
    reference = spec.get('reference_net', 'GND')
    x0, y0, x1, y1 = board['box']
    largest = max((area(f['points']) for f in board['fills'] if f['layer'] == 'In1.Cu' and f['net'] == reference), default=0)
    share = largest / ((x1 - x0) * (y1 - y0))
    yield share >= 0.8, f'plane: the largest {reference} fill on In1.Cu covers {share:.0%} of the board (wants 80%)'
    fills = [f for f in board['fills'] if f['layer'] == 'In2.Cu' and f['net']]
    round_holes = [(p['x'], p['y'], max(p['w'], p['h']) / 2 + 0.45) for p in pads if p['kind'] == 'thru_hole']
    round_holes += [(*v['at'], v['size'] / 2 + 0.45) for v in board['vias']]
    cells = defaultdict(list)
    for x, y, r in round_holes:
        for i in range(int((x - r) // 2), int((x + r) // 2) + 1):
            for j in range(int((y - r) // 2), int((y + r) // 2) + 1):
                cells[i, j].append((x, y, r))

    def covered(p):
        """Over In2's copper, or in the clearance round a via or pin, which every plane has."""
        return any(math.dist(p, h[:2]) < h[2] for h in cells.get((int(p[0] // 2), int(p[1] // 2)), ())) or any(
            f['box'][0] <= p[0] <= f['box'][2] and f['box'][1] <= p[1] <= f['box'][3] and inside(p, f['points'])
            for f in fills)
    gaps = []
    for t in board['tracks']:
        length = math.dist(t['a'], t['b'])
        if t['layer'] != 'B.Cu' or t['net'] == reference or length < limit:
            continue
        steps = max(2, int(length / 0.1))
        run = 0.0
        for k in range(steps + 1):
            p = tuple(t['a'][i] + (t['b'][i] - t['a'][i]) * k / steps for i in (0, 1))
            run = 0.0 if covered(p) else run + length / steps
            if run > limit:
                gaps.append(f'{t["net"]} at ({p[0]:.1f}, {p[1]:.1f})')
                break
    yield not gaps, f'plane: {len(gaps)} back tracks run more than {limit} mm over a gap in In2.Cu' + (
        ': ' + ', '.join(gaps[:6]) if gaps else '')


def checkSilk(board):
    x0, y0, x1, y1 = board['box']
    small = [t['text'] for t in board['texts'] if t['height'] < 1 - 1e-6 or t['thickness'] < 0.15 - 1e-6]
    off = [t['text'] for t in board['texts'] if not (x0 <= t['at'][0] <= x1 and y0 <= t['at'][1] <= y1)]
    yield not small, f'silk: {len(board["texts"])} texts' + (f'; under 1.0 mm tall or 0.15 mm thick: {small}' if small else '')
    if off:
        yield False, f'silk: text off the board: {off}'


def checkPlugs(board):
    x0, y0, x1, y1 = board['box']
    for node in children(board['root'], 'footprint'):
        name = atom(node[1])
        ref = next((atom(p[2]) for p in children(node, 'property') if atom(p[1]) == 'Reference'), '')
        if not ref.startswith('J') or not any(word in name for word in SIDE_ENTRY):
            continue
        at = child(node, 'at')
        a = math.radians(float(at[3]) if len(at) > 3 else 0.0)
        fx, fy = point(at)

        def place(xy):
            x, y = float(xy[1]), float(xy[2])
            return fx + x * math.cos(a) + y * math.sin(a), fy - x * math.sin(a) + y * math.cos(a)
        pins = [place(child(p, 'at')) for p in children(node, 'pad') if atom(p[1]) and p[2] != 'np_thru_hole']
        body = [place(xy) for kind in ('fp_line', 'fp_rect', 'fp_poly') for item in children(node, kind)
                if atom(child(item, 'layer')[1]).endswith('.CrtYd') for xy in corners(item)]
        if not pins or not body:
            yield False, f'plug {ref}: no courtyard to check'
            continue
        px, py = (sum(p[i] for p in pins) / len(pins) for i in (0, 1))
        bx0, by0, bx1, by1 = bounds(body)
        _, side, out, gap = min((px - x0, 'left', px - (bx0 + bx1) / 2, bx0 - x0),
                                (x1 - px, 'right', (bx0 + bx1) / 2 - px, x1 - bx1),
                                (py - y0, 'top', py - (by0 + by1) / 2, by0 - y0),
                                (y1 - py, 'bottom', (by0 + by1) / 2 - py, y1 - by1))
        yield out > 0 and gap <= 3.0, (f'plug {ref}: nearest edge {side}, body {"outside" if out > 0 else "INSIDE"} its '
                                       f'pins, {max(gap, 0):.1f} mm short of the edge')


def checkBaseline(pads, path):
    def table(rows):
        count, found = Counter(), {}
        for p in rows:
            count[p['ref'], p['pad']] += 1
            found[f'{p["ref"]}.{p["pad"]}#{count[p["ref"], p["pad"]]}'] = p['net']
        return found
    before, after = table(json.loads(Path(path).read_text())), table(pads)
    changed = [f'{k} {before[k] or "-"} -> {after[k] or "-"}' for k in before if k in after and before[k] != after[k]]
    gone, new = sorted(set(before) - set(after)), sorted(set(after) - set(before))
    yield not (changed or gone or new), (f'baseline: {len(changed)} pads changed net {changed[:8]}, {len(gone)} gone '
                                         f'{gone[:8]}, {len(new)} new {new[:8]}')


def checkProject(board, pads, spec):
    def middle(ref):
        own = [p for p in pads if p['ref'] == ref]
        if not own:
            raise SystemExit(f'verify.json names {ref}, which is not on the board')
        return sum(p['x'] for p in own) / len(own), sum(p['y'] for p in own) / len(own)
    for pattern, width in spec.get('min_width', {}).items():
        own = [t for t in board['tracks'] if fnmatch.fnmatch(t['net'], pattern)]
        thin = sorted({f'{t["net"]} {t["width"]}' for t in own if t['width'] < width - 1e-6})
        yield bool(own) and not thin, f'width {pattern}: {len(own)} tracks, wants {width} mm' + (
            f'; thinner: {thin[:6]}' if thin else '' if own else '; no such net has a track')
    for rule in spec.get('vias', []):
        at = middle(rule['ref'])
        count = sum(1 for v in board['vias'] if v['net'] == rule['net'] and math.dist(at, v['at']) <= rule['within'])
        yield count >= rule['min'], (f'vias at {rule["ref"]}: {count} of {rule["net"]} within {rule["within"]} mm, wants '
                                     f'{rule["min"]} ({rule.get("why", "")})')
    for rule in spec.get('near', []):
        apart = math.dist(middle(rule['ref']), middle(rule['to']))
        yield apart <= rule['mm'], f'{rule["ref"]} is {apart:.1f} mm from {rule["to"]}, wants {rule["mm"]} ({rule.get("why", "")})'
    for rule in spec.get('skew', []):
        lengths = [sum(math.dist(t['a'], t['b']) for t in board['tracks'] if t['net'] == net) for net in rule['nets']]
        apart = max(lengths) - min(lengths)
        yield min(lengths) > 0 and apart <= rule['mm'], f'skew {"/".join(rule["nets"])}: {apart:.2f} mm, wants {rule["mm"]}'


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('folder', type=Path)
    ap.add_argument('name')
    ap.add_argument('--max-size', metavar='WxH', help='largest size in mm, assembly rails included')
    ap.add_argument('--baseline', help='an earlier exports/pads.json')
    ap.add_argument('--gap', type=float, default=1.2, help='longest run of a back track over a gap in In2.Cu, mm')
    args = ap.parse_args()
    folder = args.folder.resolve()
    pads = json.loads((folder / 'exports' / 'pads.json').read_text())
    spec_path = folder / 'verify.json'
    spec = json.loads(spec_path.read_text()) if spec_path.exists() else {}
    board = readBoard(folder / f'{args.name}.kicad_pcb')
    if board['box'] is None:
        raise SystemExit('the board has no outline')
    found = [*checkReports(folder, args.name, spec), *checkRules(folder, args.name, board), *checkSize(board, args.max_size),
             *checkHoles(board, pads, spec), *checkPlanes(board, pads, spec, args.gap), *checkSilk(board),
             *checkPlugs(board), *checkProject(board, pads, spec)]
    if args.baseline:
        found += checkBaseline(pads, args.baseline)
    for passed, text in found:
        print('ok  ' if passed else 'FAIL', text)
    failed = sum(1 for passed, _ in found if not passed)
    print(f'{len(found) - failed} passed, {failed} failed')
    sys.exit(1 if failed else 0)


if __name__ == '__main__':
    main()

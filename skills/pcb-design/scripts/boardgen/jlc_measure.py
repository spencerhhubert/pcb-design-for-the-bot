"""Measure, for every LCSC part JLCPCB places on a board, how JLCPCB's own footprint (EasyEDA's, for that LCSC
number) sits on the KiCad footprint on the board: the angle that turns EasyEDA's footprint onto KiCad's,
counter-clockwise, and where EasyEDA's origin lands in KiCad's footprint (mm, KiCad's axes as drawn in the library).
Prints a row per part and says where a known row disagrees; --write saves the rows not known yet in the
project's own FOLDER/jlc_parts.json, which fab.py reads.

EasyEDA's footprint and symbol for each LCSC number are fetched with easyeda2kicad (python3 -m pip install
easyeda2kicad) into a shared cache, MODELS/CODE/ (default ~/.cache/boardgen/lcsc), once.

How pads are paired, pad by pad:
  - by name, for parts whose KiCad pins carry polarity or terminal names (K/A, +/-, G/S/D, B/C/E; KiCad's polarized
    capacitor symbols have unnamed pins, pin 1 is +) when EasyEDA's symbol names the same pins: this catches a
    footprint whose pad numbers match KiCad's but whose cathode is on the other pad. EasyEDA also names a diode's
    pins C and A, or - and +. When a two-pin symbol's pins are unnamed, the polarity is read from its drawing: a
    diode's triangle points at the cathode, a + sign stands beside the positive pin;
  - otherwise by pad number (numbers each footprint has once), and the result says when a polarized part's
    polarity could not be checked, or when EasyEDA's pin names and its drawing contradict each other;
  - with fewer than two pads paired, by shape alone (flagged).
For each quarter turn, the shift lays the middle of the box round EasyEDA's paired pads on the middle of KiCad's
(two land patterns for one package often put the pads further in or out, evenly about the body); the turn whose
paired pads then lie closest wins. A row is established when every paired EasyEDA pad center lies on its KiCad
pad's copper and the next best turn is clearly worse; the worst paired miss, the next best turn's, and the worst
miss of any EasyEDA pad to the nearest KiCad pad (mounting tabs, which are not paired) are written in the row.
Anything else is marked UNVERIFIED.

usage: python3 -m boardgen.jlc_measure FOLDER NAME [--models DIR] [--write]"""
import math
import re
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path

from .fab import MODELS, assembled, readBoard, refOrder, rotate
from .jlc_parts import corrections, save
from .kicad import kicadCli
from .sexpr import atom, child, children, parse

VOCABULARY = {'K': 'K', 'CATHODE': 'K', 'A': 'A', 'ANODE': 'A', '+': '+', 'POSITIVE': '+', '-': '-',
              'NEGATIVE': '-', 'G': 'G', 'GATE': 'G', 'S': 'S', 'SOURCE': 'S', 'D': 'D', 'DRAIN': 'D',
              'B': 'B', 'BASE': 'B', 'C': 'C', 'COLLECTOR': 'C', 'E': 'E', 'EMITTER': 'E'}
POLAR = {'K', 'A', '+', '-'}
PASSIVE = ('R', 'C', 'L', 'FB', 'F')     # reference letters of two-pad parts with no polarity (capacitors checked)


# ---- EasyEDA's side ---------------------------------------------------------------------------------------------
def fetch(models, code):
    """EasyEDA's footprint and symbol for CODE into MODELS/CODE/, unless already there. EasyEDA refuses bursts:
    each fetch waits a little and retries."""
    folder = models / code
    log = folder / 'fetch.log'
    if log.exists() and 'Footprint name' in log.read_text():
        return True
    folder.mkdir(parents=True, exist_ok=True)
    for attempt in range(3):
        result = subprocess.run([sys.executable, '-m', 'easyeda2kicad', '--lcsc_id', code, '--symbol', '--footprint',
                                 '--output', str(folder / 'lcsc'), '--overwrite'], capture_output=True, text=True)
        text = result.stdout + result.stderr
        if 'Footprint name' not in text:     # a failed symbol can stop the footprint: ask for it alone
            alone = subprocess.run([sys.executable, '-m', 'easyeda2kicad', '--lcsc_id', code, '--footprint',
                                    '--output', str(folder / 'lcsc'), '--overwrite'], capture_output=True, text=True)
            text += alone.stdout + alone.stderr
        log.write_text(text)
        if 'Footprint name' in text:
            time.sleep(2)
            return True
        time.sleep(30 + 60 * attempt)     # EasyEDA answers 403 for a while after a burst
    return False


def easyedaPads(models, code):
    """(number, x, y) of EasyEDA's numbered pads (unplated holes are pegs: left out), its own axes, or None."""
    log = models / code / 'fetch.log'
    if not log.exists():
        return None
    found = re.search(r'Footprint name: (\S+)', log.read_text())
    path = models / code / 'lcsc.pretty' / f'{found.group(1)}.kicad_mod' if found else None
    if path is None or not path.exists():
        return None
    pads = []
    for pad in children(parse(path.read_text()), 'pad'):
        number, kind = atom(pad[1]), pad[2]
        if kind == 'np_thru_hole' or not number:
            continue
        at = child(pad, 'at')
        pads.append((number, float(at[1]), float(at[2])))
    return pads


def easyedaOutline(models, code):
    """The points of EasyEDA's silkscreen lines (the body's outline as it draws it), its own axes, or []."""
    log = models / code / 'fetch.log'
    found = re.search(r'Footprint name: (\S+)', log.read_text()) if log.exists() else None
    path = models / code / 'lcsc.pretty' / f'{found.group(1)}.kicad_mod' if found else None
    if path is None or not path.exists():
        return []
    points = []
    for item in parse(path.read_text()):
        if isinstance(item, list) and item and item[0] in ('fp_line', 'fp_arc'):
            layer = child(item, 'layer')
            if layer is not None and atom(layer[1]) == 'F.SilkS':
                points += [(float(p[1]), float(p[2])) for p in (child(item, 'start'), child(item, 'end')) if p]
    return points


def easyedaSymbol(models, code):
    """EasyEDA's symbol: (pins {number: (name, x, y)}, segments [(a, b)], closed polylines [[points]]), or None."""
    path = models / code / 'lcsc.kicad_sym'
    if not path.exists():
        return None
    pins, segments, shapes = {}, [], []

    def xy(item):
        return float(item[1]), float(item[2])

    def walk(node):
        for item in node:
            if not isinstance(item, list) or not item:
                continue
            if item[0] == 'pin':
                name, number, at = child(item, 'name'), child(item, 'number'), child(item, 'at')
                if name is not None and number is not None:
                    pins[atom(number[1])] = (atom(name[1]), *xy(at))
            elif item[0] == 'polyline':
                points = [xy(p) for p in children(child(item, 'pts'), 'xy')]
                if len(points) == 2:
                    segments.append(tuple(points))
                elif len(points) >= 4 and math.dist(points[0], points[-1]) < 1e-6:
                    shapes.append(points[:-1])
            elif item[0] == 'rectangle':
                (x0, y0), (x1, y1) = xy(child(item, 'start')), xy(child(item, 'end'))
                if abs(y1 - y0) < 0.1:          # a stroke drawn as a thin rectangle
                    segments.append(((x0, (y0 + y1) / 2), (x1, (y0 + y1) / 2)))
                elif abs(x1 - x0) < 0.1:
                    segments.append((((x0 + x1) / 2, y0), ((x0 + x1) / 2, y1)))
            else:
                walk(item)
    walk(parse(path.read_text()))
    return pins, segments, shapes


def easyedaPinNames(models, code):
    """EasyEDA's pin names by number, from the fetched symbol, or {}."""
    symbol = easyedaSymbol(models, code)
    return {number: name for number, (name, _, _) in symbol[0].items()} if symbol else {}


def drawnPolarity(models, code):
    """For a two-pin symbol, the polarity its drawing shows: {number: 'K' or 'A'} from a diode's triangle (its
    point is the cathode: the largest closed three-cornered shape, so an LED's arrowheads are passed over), or
    {number: '+' or '-'} from a + sign (a short level stroke and a short upright one crossing at their middles),
    whichever pin is nearer. {} when the drawing shows neither."""
    symbol = easyedaSymbol(models, code)
    if not symbol or len(symbol[0]) != 2:
        return {}
    pins, segments, shapes = symbol
    (n1, (_, x1, y1)), (n2, (_, x2, y2)) = sorted(pins.items())
    triangles = [s for s in shapes if len({(round(x, 2), round(y, 2)) for x, y in s}) == 3]
    if triangles:
        def area(t):
            (ax, ay), (bx, by), (cx, cy) = t[:3]
            return abs((bx - ax) * (cy - ay) - (cx - ax) * (by - ay)) / 2
        corners = max(triangles, key=area)[:3]
        axis = 0 if abs(x1 - x2) > abs(y1 - y2) else 1
        point = max(corners, key=lambda c: abs(c[axis] - sum(o[axis] for o in corners if o is not c) / 2))
        near = n1 if math.dist(point, (x1, y1)) < math.dist(point, (x2, y2)) else n2
        return {near: 'K', (n2 if near == n1 else n1): 'A'}
    level = [s for s in segments if abs(s[0][1] - s[1][1]) < 0.01 and 0.3 < abs(s[0][0] - s[1][0]) < 2.0]
    upright = [s for s in segments if abs(s[0][0] - s[1][0]) < 0.01 and 0.3 < abs(s[0][1] - s[1][1]) < 2.0]
    middle = lambda s: ((s[0][0] + s[1][0]) / 2, (s[0][1] + s[1][1]) / 2)
    signs = [middle(a) for a in level for b in upright if math.dist(middle(a), middle(b)) < 0.15]
    if len(signs) == 1:
        near = n1 if math.dist(signs[0], (x1, y1)) < math.dist(signs[0], (x2, y2)) else n2
        return {near: '+', (n2 if near == n1 else n1): '-'}
    return {}


# ---- KiCad's side -----------------------------------------------------------------------------------------------
def kicadPinNames(folder, name):
    """ref -> {pin number: pin name, '_lib': lib:part}, from the schematic's netlist. KiCad's polarized capacitor
    symbols leave their pins unnamed; pin 1 is + on them, so they are named here."""
    out = folder / 'exports' / 'fab-work' / f'{name}-netlist.net'
    out.parent.mkdir(parents=True, exist_ok=True)
    kicadCli(['sch', 'export', 'netlist', '--format', 'kicadsexpr', '--output', str(out),
         f'{name}.kicad_sch'], folder)
    root = parse(out.read_text())
    libparts = {}
    for part in children(child(root, 'libparts'), 'libpart'):
        key = f'{atom(child(part, "lib")[1])}:{atom(child(part, "part")[1])}'
        pins = child(part, 'pins')
        libparts[key] = {atom(child(p, 'num')[1]): atom(child(p, 'name')[1]) for p in children(pins, 'pin')} \
            if pins is not None else {}
    found = {}
    for comp in children(child(root, 'components'), 'comp'):
        source = child(comp, 'libsource')
        key = f'{atom(child(source, "lib")[1])}:{atom(child(source, "part")[1])}'
        pins = dict(libparts.get(key, {}))
        if re.search(r'C_Polarized|:CP(_|$)', key):
            pins.update({'1': '+', '2': '-'})
        pins['_lib'] = key
        found[atom(child(comp, 'ref')[1])] = pins
    return found


def normal(name):
    return VOCABULARY.get((name or '').strip().upper())


def theirNames(models, code, our_names):
    """EasyEDA's pin names as the pairing reads them, and where they came from: 'names', 'drawing' (the pins are
    unnamed, the symbol's drawing shows the polarity), or 'names; the drawing disagrees'. For a diode (KiCad's pins
    K and A) EasyEDA also writes C for the cathode, and - and + for cathode and anode."""
    names = easyedaPinNames(models, code)
    if 'K' in {normal(v) for k, v in our_names.items() if not k.startswith('_')}:
        names = {n: {'C': 'K', '-': 'K', '+': 'A'}.get((v or '').strip().upper(), v) for n, v in names.items()}
    drawn = drawnPolarity(models, code)
    polar = {n: normal(v) for n, v in names.items() if normal(v) in POLAR}
    if drawn and len(polar) < 2:
        return drawn, 'drawing'
    if drawn and len(polar) == 2 and set(drawn.values()) == set(polar.values()) and drawn != polar:
        return names, 'names; the drawing disagrees'
    return names, 'names'


# ---- pairing and fitting ----------------------------------------------------------------------------------------
def pairing(theirs, fp, our_names, their_names, source='names'):
    """({EasyEDA pad number: KiCad pad number}, how, status). Status: 'names' (paired by polarity or terminal
    names, both sides named alike), 'numbers' (by number; nothing to check by name), 'polarity unverified'
    (a polarized part whose names could not be compared), 'shape' (fewer than two pads by number)."""
    ours = Counter(p['number'] for p in fp['pads'])
    their_count = Counter(n for n, _, _ in theirs)
    single_ours = {n for n, c in ours.items() if c == 1}
    single_theirs = {n for n, c in their_count.items() if c == 1}
    shared = single_ours & single_theirs
    by_number = {n: n for n in shared}
    named_ours = {n: normal(our_names.get(n)) for n in single_ours if normal(our_names.get(n))}
    named_theirs = {n: normal(their_names.get(n)) for n in single_theirs if normal(their_names.get(n))}
    letters = re.sub(r'\d.*', '', fp['ref'])
    polar = bool(set(named_ours.values()) & POLAR) or letters in ('D', 'LED') or '+' in named_ours.values()
    raw = {n: our_names.get(n, '') for n in sorted(single_ours)}
    if letters == 'D' and len(single_ours) == 2 and all(re.fullmatch(r'A\d', v or '') for v in raw.values()):
        return by_number, 'bidirectional (KiCad pins A1, A2): pads paired by number', 'numbers'
    if named_ours and len(set(named_ours.values())) == len(named_ours):
        wanted = set(named_ours.values())
        offered = {}
        for n, v in named_theirs.items():
            offered.setdefault(v, []).append(n)
        if all(len(offered.get(v, [])) == 1 for v in wanted):
            by_name = {offered[v][0]: n for n, v in named_ours.items()}
            pairs = {n: n for n in shared if n not in by_name and n not in by_name.values()}
            pairs.update(by_name)
            names = ', '.join(f'{n} {named_ours[n]}' for n in sorted(named_ours))
            theirs_text = ', '.join(f'{k} {named_theirs[k]}' for k in sorted(by_name))
            if 'disagrees' in source:
                return by_number, (f'pads paired by number; EasyEDA\'s symbol contradicts itself: its pin names say '
                                   f'{theirs_text}, its drawing (a diode\'s point, a + sign) the opposite; KiCad '
                                   f'{names}'), 'polarity unverified'
            told = ('pin names show' if source == 'names' else
                    'EasyEDA\'s pins are unnamed; its symbol\'s drawing (a diode\'s point, a + sign) shows')
            if all(k == v for k, v in by_name.items()):
                how = f'pads paired by number; {told} the same polarity (KiCad {names}, EasyEDA {theirs_text})'
            else:
                how = (f'EasyEDA numbers its pads the other way ({told}: EasyEDA {theirs_text}; KiCad {names}): '
                       f'paired by pin name')
            return pairs, how, 'names'
        their_raw = {n: their_names.get(n, '') for n in sorted(single_theirs)}
        if polar:
            return by_number, (f'pads paired by number; KiCad pins {raw}, EasyEDA pins {their_raw}: names do not '
                               f'match, polarity not checked by name'), 'polarity unverified'
    if len(shared) < 2:
        return by_number, f'only {len(shared)} pad numbers shared: placed by shape alone', 'shape'
    if polar:
        return by_number, (f'pads paired by number; KiCad pins {raw}, EasyEDA pins '
                           f'{ {n: their_names.get(n, "") for n in sorted(single_theirs)} }: polarity not '
                           f'checked by name'), 'polarity unverified'
    return by_number, f'pads {",".join(sorted(shared, key=lambda n: (len(n), n)))} paired by number', 'numbers'


def center(points):
    """The middle of the box round POINTS: a land pattern's pads may sit further in or out than another's, evenly
    on both sides of the body, so the box's middle finds the body where an average of pads would not."""
    xs, ys = [p[0] for p in points], [p[1] for p in points]
    return (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2


def onPad(point, pad):
    """Whether POINT (library axes) lies on PAD's copper, taken as its rectangle."""
    lx, ly = rotate(point[0] - pad['lib'][0], point[1] - pad['lib'][1], -pad['turn'])
    return abs(lx) <= pad['size'][0] / 2 + 1e-6 and abs(ly) <= pad['size'][1] / 2 + 1e-6


def fitAt(theirs, fp, pairs, angle):
    """EasyEDA's pads turned by ANGLE and shifted onto KiCad's (library axes) by the paired pads (by shape when
    fewer than two are paired): dict(angle, shift, paired (worst paired pad center's miss), shape (worst EasyEDA
    pad to the nearest KiCad pad), on (every paired EasyEDA pad center lies on its KiCad pad's copper), score)."""
    ours = fp['pads']
    count = Counter(p['number'] for p in ours)
    our_one = {p['number']: p for p in ours if count[p['number']] == 1}
    turned = [(n, *rotate(x, y, angle)) for n, x, y in theirs]
    their_count = Counter(n for n, _, _ in turned)
    their_at = {n: (x, y) for n, x, y in turned if their_count[n] == 1}
    used = [(t, o) for t, o in pairs.items() if t in their_at and o in our_one]
    if len(used) >= 2:
        a, b = center([our_one[o]['lib'] for _, o in used]), center([their_at[t] for t, _ in used])
    else:
        a, b = center([p['lib'] for p in ours]), center([(x, y) for _, x, y in turned])
    cx, cy = a[0] - b[0], a[1] - b[1]
    shape = max(min(math.dist((x + cx, y + cy), p['lib']) for p in ours) for _, x, y in turned)
    paired = max((math.dist((their_at[t][0] + cx, their_at[t][1] + cy), our_one[o]['lib']) for t, o in used),
                 default=shape)
    on = len(used) >= 2 and all(onPad((their_at[t][0] + cx, their_at[t][1] + cy), our_one[o]) for t, o in used)
    return dict(score=paired if len(used) >= 2 else shape, angle=angle,
                shift=(round(cx, 4) + 0.0, round(cy, 4) + 0.0), paired=paired, shape=shape, on=on)


def fit(theirs, fp, pairs):
    """The quarter turn that best lays EasyEDA's pads on KiCad's (fitAt), with next: the next best turn's score,
    how far the answer is from the alternatives."""
    results = [fitAt(theirs, fp, pairs, angle) for angle in (0, 90, 180, 270)]
    ranked = sorted(results, key=lambda r: r['score'])
    best = ranked[0]
    if ranked[1]['score'] < best['score'] + 0.01 and ranked[1]['angle'] < best['angle']:
        best = ranked[1]
    best['next'] = min(r['score'] for r in results if r is not best)
    return best


def bodyApart(outline, fp, result):
    """How far the middle of EasyEDA's silkscreen outline, carried onto KiCad's footprint by RESULT, is from the
    middle of KiCad's courtyard (mm), or None when either is missing. Pads cannot tell which side of a single row
    of pins a connector's body stands; this can."""
    if not outline or not fp['courtyard']:
        return None
    turned = [rotate(x, y, result['angle']) for x, y in outline]
    a = center([(x + result['shift'][0], y + result['shift'][1]) for x, y in turned])
    return math.dist(a, center(fp['courtyard']))


def establish(models, code, fp, our_names):
    """How JLCPCB's footprint for CODE lies on FP: dict(pairs {EasyEDA pad: KiCad pad}, how, status, fit, apart),
    or None without a fetched footprint. Pads are paired as pairing() says. When they are paired by number but
    the bodies then stand apart (a row of pins that EasyEDA numbers from the other end), the turn that puts every
    EasyEDA pad on KiCad copper with the bodies together wins, its pads paired by position."""
    theirs = easyedaPads(models, code)
    if not theirs:
        return None
    their_names, source = theirNames(models, code, our_names)
    pairs, how, status = pairing(theirs, fp, our_names, their_names, source)
    result = fit(theirs, fp, pairs)
    if status == 'shape':     # a switch with two pads 1 and two pads 2, say: each must lie on one of its own number
        for angle in (0, 90, 180, 270):
            trial = fitAt(theirs, fp, {}, angle)
            dx, dy = trial['shift']
            turned = [(n, *rotate(x, y, angle)) for n, x, y in theirs]
            if all(any(p['number'] == n and onPad((x + dx, y + dy), p) for p in fp['pads']) for n, x, y in turned):
                trial.update(on=True, paired=trial['shape'], next=99.0, score=trial['shape'])
                result, status = trial, 'numbers'
                how = 'repeated pad numbers: every EasyEDA pad lies on a KiCad pad of its own number'
                break
    outline = easyedaOutline(models, code)
    apart = bodyApart(outline, fp, result)
    if apart is not None and apart > 1.0 and status == 'numbers':
        options = []
        for angle in (0, 90, 180, 270):
            trial = fitAt(theirs, fp, {}, angle)
            placed = [(n, rotate(x, y, angle)) for n, x, y in theirs]
            nearest = {n: min(fp['pads'], key=lambda p: math.dist((x + trial['shift'][0], y + trial['shift'][1]),
                                                                  p['lib'])) for n, (x, y) in placed}
            by_place = {n: p['number'] for n, p in nearest.items()}
            if len(set(by_place.values())) != len(by_place):
                continue
            trial = fitAt(theirs, fp, by_place, angle)
            body = bodyApart(outline, fp, trial)
            if trial['on'] and body is not None:
                options.append((body, angle, by_place, trial))
        if options:
            options.sort(key=lambda o: o[0])
            body, angle, by_place, trial = options[0]
            if body < 0.5:
                # the alternatives here are the other turns that also put every pad on copper: by their bodies
                trial['next'] = options[1][0] if len(options) > 1 else 99.0
                moved = ', '.join(f'{t} on {o}' for t, o in sorted(by_place.items(), key=lambda i: (len(i[0]), i[0]))
                                  if t != o)
                how = (f'paired by number, the bodies stood {apart:.1f} mm apart (EasyEDA numbers the row from the '
                       f'other end): placed by pad pattern and body instead (next best turn: its body\'s miss), '
                       f'EasyEDA pad {moved} of KiCad\'s')
                return dict(pairs=by_place, how=how, status='position', fit=trial, apart=body)
    return dict(pairs=pairs, how=how, status=status, fit=result, apart=apart)


def compareNames(fp, our_names, their_names):
    """For a part with named pins (not connectors' Pin_N), the pins whose KiCad and EasyEDA names differ."""
    plain = lambda s: re.sub(r'[^A-Z0-9+-]', '', (s or '').upper())
    count = Counter(p['number'] for p in fp['pads'])
    numbers = sorted((n for n, c in count.items() if c == 1), key=lambda n: (len(n), n))
    named = [n for n in numbers if our_names.get(n) and not re.fullmatch(r'(Pin_)?\d+|~|MountPin', our_names[n])]
    if not named:
        return None
    differ = [f'{n} {our_names[n]}/{their_names.get(n, "-")}' for n in named
              if plain(our_names[n]) != plain(their_names.get(n))]
    return len(named), differ


def measure(models, code, fp, our_names):
    """A row for jlc_parts.py: (angle, (dx, dy), how, status), 'UNVERIFIED: ' leading the how when it is."""
    p = fp['props']
    letters = re.sub(r'\d.*', '', fp['ref'])
    what = p.get('Value', '') if letters in PASSIVE else (p.get('MPN') or p.get('Value', ''))
    label = f'{what} {fp["footprint"].split(":", 1)[-1]}'     # the table is shared: the part, not its use
    found = establish(models, code, fp, our_names)
    if found is None:
        return 0.0, (0.0, 0.0), f'UNVERIFIED: {label}: no EasyEDA footprint fetched: KiCad\'s zero assumed', None
    how, status, result, apart = found['how'], found['status'], found['fit'], found['apart']
    if status == 'numbers' and len(fp['pads']) == 2 and letters in PASSIVE and '_lib' in our_names \
            and 'Polarized' not in our_names['_lib']:
        how = 'two-pad passive, pads 1, 2 paired by number'
    text = (f'{label}: {how}; EasyEDA pad centers {"on" if result["on"] else "NOT ALL ON"} KiCad\'s pads, worst '
            f'{result["paired"]:.2f} mm off center (next best turn {result["next"]:.2f}), any pad to nearest pad '
            f'{result["shape"]:.2f} mm')
    names = compareNames(fp, our_names, easyedaPinNames(models, code)) if len(fp['pads']) > 2 else None
    if names:
        text += f'; pin names: {names[0] - len(names[1])} of {names[0]} alike'
        if names[1]:
            text += f' (KiCad/EasyEDA {", ".join(names[1][:6])}{" ..." if len(names[1]) > 6 else ""})'
    if apart is not None:
        text += f'; body middles {apart:.2f} mm apart (EasyEDA silkscreen, KiCad courtyard)'
    if status in ('polarity unverified', 'shape') or not result['on'] or result['next'] < result['score'] + 0.3 \
            or (apart or 0) > 1.0:
        text = 'UNVERIFIED: ' + text
    return float(result['angle']), result['shift'], text, status


def main():
    args = sys.argv[1:]
    folder, name = Path(args[0]).resolve(), args[1]
    models = Path(args[args.index('--models') + 1]).resolve() if '--models' in args else MODELS
    table = corrections(folder)
    title, _, footprints = readBoard(folder, name)
    (folder / 'exports').mkdir(exist_ok=True)
    names = kicadPinNames(folder, name)
    parts = assembled(footprints)
    codes = {}
    for fp in parts:
        codes.setdefault(fp['props']['LCSC'], []).append(fp)
    lines, disagree, new = [], [], {}
    for code, group in sorted(codes.items(), key=lambda item: refOrder(item[1][0]['ref'])):
        fetched = fetch(models, code)
        footprints_seen = {}
        for fp in group:
            footprints_seen.setdefault(fp['footprint'], fp)
        results = [measure(models, code, fp, names.get(fp['ref'], {})) for fp in footprints_seen.values()]
        angle, shift, how, status = results[0]
        refs = ','.join(fp['ref'] for fp in group)
        if len({(r[0], r[1]) for r in results}) > 1:
            how = 'UNVERIFIED: footprints disagree: ' + ' | '.join(r[2] for r in results)
        if not fetched:
            how = how.replace('no EasyEDA footprint fetched', 'no EasyEDA footprint (easyeda2kicad found none)')
        notes = {fp['props'].get('Note', '') for fp in group}
        traps = [n for n in notes if re.search(r'placement|JLCPCB', n)]
        known = table.get(code)
        agrees = known and abs((known[0] - angle + 180) % 360 - 180) <= 0.01 and math.dist(known[1], shift) <= 0.01
        if agrees and how.startswith('UNVERIFIED'):
            how = f'{known[2]} (known already; EasyEDA\'s own data does not settle it)'
        line = f"    '{code}': ({angle:.1f}, {shift}, {how!r}),"
        lines.append(line)
        print(line)
        if code not in table:
            new[code] = (angle, shift, how)
        print(f'        # on {name}: {refs}')
        for note in traps:
            print(f'        # note on the part: {note}')
        if code in table and (abs((table[code][0] - angle + 180) % 360 - 180) > 0.01
                              or math.dist(table[code][1], shift) > 0.01):
            disagree.append(f'{code}: known as {table[code][:2]}, measured {(angle, shift)}')
    print(f'{len(lines)} LCSC numbers placed by JLCPCB on {title.get("title", name)} rev {title.get("rev", "")}; '
          f'{len(new)} not known yet')
    if '--write' in args and new:
        print('saved', ', '.join(new), 'in', save(folder, new, codes))
    elif new:
        print('add --write to save them in the project')
    for item in disagree:
        print('DISAGREES:', item)
    report = folder / 'exports' / f'{name}-jlc-measure.txt'
    report.write_text('\n'.join(lines + ['DISAGREES: ' + d for d in disagree]) + '\n')
    sys.exit(1 if disagree else 0)


if __name__ == '__main__':
    main()

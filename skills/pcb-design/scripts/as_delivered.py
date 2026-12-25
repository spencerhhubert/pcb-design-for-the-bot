#!/usr/bin/env python3
# as_delivered.py MODELS BOARD.kicad_pcb BOM.csv CPL.csv OUT.kicad_pcb [--fit REF,REF] [--own REF,REF] [--snap REF,REF|all]
#     [--zscale REF=F,REF=F] [--origin X,Y] [--mask Black] [--silk White] [--finish "HAL SnPb"]
# A render-only copy of a board as the assembler delivers it. Every part in the fab's BOM and placement file is drawn
# as the fab's own 3D model, at the placement file's position and rotation (MODELS is a fetch_models.sh folder:
# <LCSC>.log, lcsc.pretty, lcsc.3dshapes). The board's own models are removed, except on parts the fab has no model
# for and on parts fitted by hand (--fit, DNP cleared). Mask, silkscreen and finish are set to the order's. A part the
# placement file puts on the Bottom layer goes on the back: JLCPCB gives its rotation as seen through the board from
# the top, 180 minus the angle of the fab's footprint flipped onto the back.
# --origin is where the placement file's 0,0 sits on the board, in mm (the drill and place origin when it was used).
# Prints how far each placed model's pads land from the board's pads, worst first: a rotation the fab would place
# wrongly shows here. For a past order whose placement file put parts' origins somewhere other than the fab's model
# origins (pin 1 instead of the body center, say; the fab corrected them when placing), --snap places each listed part
# that lands more than 0.5 mm off where its fab model's pads best meet the board's (the file's rotation or a quarter
# turn from it). --own draws listed parts with the board's own model instead of the fab's.
import csv
import math
import os
import re
import sys
import uuid

FOOTPRINT_BLOCK = (r'\n\t\(footprint "[^"]+".*?(?=\n\t\(footprint "|\n\t\((?:gr_|segment|via|zone|arc|net |group|'
                   r'embedded|generated|dimension|target|image|table|text|line|poly|rect|circle)|\Z)')
KICAD_MODELS = ('/usr/share/kicad/3dmodels', '/usr/local/share/kicad/3dmodels',
                '/Applications/KiCad/KiCad.app/Contents/SharedSupport/3dmodels')
MODEL_BLOCK = r'\n\t\t\(model "[^"]*"(?:.*?)\n\t\t\)'

args = sys.argv[1:]
models_dir, board_path, bom_path, cpl_path, out_path = args[:5]
opt = {'fit': '', 'own': '', 'snap': '', 'zscale': '', 'origin': '0,0', 'mask': 'Black', 'silk': 'White',
       'finish': 'HAL SnPb'}
rest = args[5:]
while rest:
    key = rest.pop(0)[2:]
    opt[key] = rest.pop(0)
hand_fitted = {r for r in opt['fit'].split(',') if r}
own_models = {r for r in opt['own'].split(',') if r}
snap = {r for r in opt['snap'].split(',') if r}
# a fab model drawn at the wrong height (a generic 8.5 mm header standing for a 5.0 mm socket) scaled in z, from the board
zscale = {r.split('=')[0]: float(r.split('=')[1]) for r in opt['zscale'].split(',') if r}
origin_x, origin_y = (float(v) for v in opt['origin'].split(','))


def fetchedParts():
    parts = {}
    for name in os.listdir(models_dir):
        if name.endswith('.log'):
            log = open(os.path.join(models_dir, name)).read()
            footprint = re.search(r'Footprint name: (\S+)', log)
            model = re.search(r'3D model name: (\S+)', log)
            if footprint and model:
                parts[name[:-4]] = (footprint.group(1), model.group(1))
    return parts


def readFootprint(name):
    text = open(f'{models_dir}/lcsc.pretty/{name}.kicad_mod', encoding='utf-8').read()
    pads = [(n, float(x), float(y)) for n, x, y in re.findall(r'\(pad "?([^"\s]*)"? \w+ \w+ \(at ([-\d.]+) ([-\d.]+)', text)]
    model = re.search(r'\(offset \(xyz ([-\d.]+) ([-\d.]+) ([-\d.]+)\)\)\s*\(scale \(xyz ([-\d.]+) ([-\d.]+) ([-\d.]+)\)\)'
                      r'\s*\(rotate \(xyz ([-\d.]+) ([-\d.]+) ([-\d.]+)\)\)', text)
    return pads, [float(v) for v in model.groups()]


def place(x, y, rotation, local_x, local_y):
    a = math.radians(rotation)
    return x + local_x * math.cos(a) + local_y * math.sin(a), y - local_x * math.sin(a) + local_y * math.cos(a)


def reference(block):
    return re.search(r'\(property "Reference" "([^"]+)"', block).group(1)

_wrl_pts_cache = {}


def parseWrlPoints(wrl_path):
    """Cached list of (x, y, z) vertices in mm from a KiCad/EasyEDA VRML file."""
    if wrl_path in _wrl_pts_cache:
        return _wrl_pts_cache[wrl_path]
    pts = []
    try:
        txt = open(wrl_path, encoding='utf-8', errors='ignore').read()
    except OSError:
        _wrl_pts_cache[wrl_path] = pts
        return pts
    for m in re.finditer(r'point\s*\[(.*?)\]', txt, re.S):
        nums = [float(v) for v in re.findall(r'[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?', m.group(1))]
        for i in range(0, len(nums) - 2, 3):
            pts.append((nums[i] * 2.54, nums[i + 1] * 2.54, nums[i + 2] * 2.54))
    _wrl_pts_cache[wrl_path] = pts
    return pts


def rotXYZ(x, y, z, rx, ry, rz):
    for ang, ax in ((rx, 'x'), (ry, 'y'), (rz, 'z')):
        if abs(ang) < 1e-6:
            continue
        r = math.radians(ang)
        c, s = math.cos(r), math.sin(r)
        if ax == 'x':
            y, z = y * c - z * s, y * s + z * c
        elif ax == 'y':
            x, z = x * c + z * s, -x * s + z * c
        elif ax == 'z':
            x, y = x * c - y * s, x * s + y * c
    return x, y, z


def hasModel(name):
    """Whether a footprint's model path leads to a file: KiCad's own folders, or the board's."""
    if re.match(r'\$\{KICAD\d*_3DMODEL_DIR\}', name):
        name = name.split('}/', 1)[1]
        return any(os.path.exists(os.path.join(folder, name)) for folder in KICAD_MODELS)
    folder = os.path.dirname(os.path.abspath(board_path))
    return os.path.exists(os.path.join(folder, os.path.expandvars(name.replace('${KIPRJMOD}', folder))))


def wrlMismatch(model_path, ox, oy, oz, rx, ry, rz, x, y, rotation, bottom, board_crtyd_center):
    """Compare placed 3D .wrl body bounding-box center against KiCad F.CrtYd/B.CrtYd center.

    Catches EasyEDA .wrl models whose 3D mesh origin or 180 deg rotation is broken even when 2D pads match.
    """
    if not board_crtyd_center:
        return None
    pts = parseWrlPoints(model_path)
    if not pts:
        return None
    bxs, bys = [], []
    # Match KiCad/pcb2blender coordinate convention: VRML Y is up (-KiCad Y); bottom flips footprint Y.
    for vx, vy, vz in pts:
        tx, ty, _ = rotXYZ(vx, vy, vz, -rx, -ry, -rz)
        lx, ly = tx + ox, -ty - oy
        if bottom:
            ly = -ly
        bx, by = place(x, y, rotation, lx, ly)
        bxs.append(bx)
        bys.append(by)
    wcx = (min(bxs) + max(bxs)) / 2.0
    wcy = (min(bys) + max(bys)) / 2.0
    return wcx - board_crtyd_center[0], wcy - board_crtyd_center[1]


fetched = fetchedParts()
bom = {}
for row in csv.DictReader(open(bom_path, encoding='utf-8-sig')):
    code = next(row[c] for c in ('LCSC Part #', 'JLCPCB Part #', 'LCSC') if c in row)  # JLCPCB takes any of these
    for ref in row['Designator'].split(','):
        bom[ref.strip()] = code.strip()


def millimeters(value):
    return float(value.strip().removesuffix('mm'))  # JLCPCB's placement file may carry its unit


cpl = [(r['Designator'], origin_x + millimeters(r['Mid X']), origin_y - millimeters(r['Mid Y']), float(r['Rotation']),
        r.get('Layer', 'Top').strip().lower() == 'bottom') for r in csv.DictReader(open(cpl_path, encoding='utf-8-sig'))]

text = open(board_path, encoding='utf-8').read()
board_pads = {}
board_crtyd, own_model = {}, {}
for match in re.finditer(FOOTPRINT_BLOCK, text, re.S):
    block = match.group(0)
    ref = reference(block)
    at = re.search(r'\n\t\t\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)', block)
    x, y, angle = float(at.group(1)), float(at.group(2)), float(at.group(3) or 0)
    board_pads[ref] = [place(x, y, angle, float(p.group(3)), float(p.group(4)))
                       for p in re.finditer(r'\(pad "([^"]*)" (\w+) \w+\s*\(at ([-\d.]+) ([-\d.]+)', block)
                       if p.group(2) != 'np_thru_hole' and p.group(1)]
    own_model[ref] = any(hasModel(name) for name in re.findall(r'\(model "([^"]*)"', block))
    cpts = []
    for sub in re.finditer(r'\((?:fp_line|fp_rect|fp_poly)[\s\S]*?(?:F|B)\.CrtYd[\s\S]*?\)\s*\)', block):
        for lx, ly in re.findall(r'\((?:start|end|mid|xy) ([-\d.]+) ([-\d.]+)\)', sub.group(0)):
            cpts.append(place(x, y, angle, float(lx), float(ly)))
    if cpts:
        board_crtyd[ref] = ((min(p[0] for p in cpts) + max(p[0] for p in cpts)) / 2.0,
                            (min(p[1] for p in cpts) + max(p[1] for p in cpts)) / 2.0)


def landingOf(x, y, rotation, pads, targets):
    return max(min(math.dist(place(x, y, rotation, lx, ly), q) for q in targets) for n, lx, ly in pads if n)


def snapped(rotation, pads, targets):
    """Where the fab model's named pads best meet the board's: centroids matched, at the file's rotation or a
    quarter turn from it."""
    named = [(n, lx, ly) for n, lx, ly in pads if n]
    tx, ty = (sum(v) / len(targets) for v in zip(*targets))
    best = None
    for turn in (0, 90, 180, 270):
        r = (rotation + turn) % 360
        placed = [place(0, 0, r, lx, ly) for n, lx, ly in named]
        x, y = tx - sum(p[0] for p in placed) / len(placed), ty - sum(p[1] for p in placed) / len(placed)
        d = landingOf(x, y, r, named, targets)
        if best is None or d < best[0] - 0.05:  # a symmetric pattern keeps the file's rotation
            best = (d, x, y, r)
    return best


carriers, landing, unmodelled, moved, bad_wrl = [], [], [], [], set()
for ref, x, y, rotation, bottom in cpl:
    code = bom.get(ref)
    if not code or ref in own_models:
        continue
    if code not in fetched:
        unmodelled.append((ref, code))
        continue
    footprint, model = fetched[code]
    pads, (ox, oy, oz, sx, sy, sz, rx, ry, rz) = readFootprint(footprint)
    if bottom:  # the fab's footprint flipped onto the back (y mirrored, as KiCad stores a back footprint)
        rotation = (180 - rotation) % 360
        pads = [(n, lx, -ly) for n, lx, ly in pads]
    if board_pads.get(ref) and pads:
        d = landingOf(x, y, rotation, pads, board_pads[ref])
        if d > 0.5 and ('all' in snap or ref in snap):
            best = snapped(rotation, pads, board_pads[ref])
            if best[0] < 0.5:
                moved.append(f'{ref} {d:.1f}>{best[0]:.2f}')
                d, x, y, rotation = best
        landing.append((d, ref, code))
    model_path = f'{models_dir}/lcsc.3dshapes/{model}.wrl'  # easyeda2kicad fixes the model's origin in the .wrl only
    off = wrlMismatch(model_path, ox, oy, oz, rx, ry, rz, x, y, rotation, bottom, board_crtyd.get(ref))
    if off is not None and math.hypot(*off) > 2.0:
        print(f'{ref} ({code}): the fab\'s 3D body sits {math.hypot(*off):.2f} mm off its place on the board; ' +
              ('keeping KiCad\'s model' if own_model.get(ref) else 'KiCad has no model, so the fab\'s is moved onto it'))
        if own_model.get(ref):
            bad_wrl.add(ref)
            continue
        x, y = round(x - off[0], 4), round(y - off[1], 4)
    carriers.append(f'''	(footprint "FAB3D:{code}"
		(layer "{'B.Cu' if bottom else 'F.Cu'}")
		(uuid "{uuid.uuid4()}")
		(at {x} {y} {rotation:g})
		(property "Reference" "{ref}_fab" (at 0 0 0) (layer "F.Fab") (hide yes) (uuid "{uuid.uuid4()}") (effects (font (size 1 1) (thickness 0.15))))
		(property "Value" "{code}" (at 0 0 0) (layer "F.Fab") (hide yes) (uuid "{uuid.uuid4()}") (effects (font (size 1 1) (thickness 0.15))))
		(attr smd exclude_from_pos_files exclude_from_bom)
		(model "{model_path}" (offset (xyz {ox} {oy} {oz})) (scale (xyz {sx} {sy} {sz * zscale.get(ref, 1.0):g})) (rotate (xyz {rx} {ry} {rz})))
	)
''')
landing.sort(reverse=True)
print('fab models placed:', len(carriers), '| no fab model, own model kept:', unmodelled)
print('worst pad landing (mm):', [(round(d, 2), r, c) for d, r, c in landing[:8]])
if moved:
    print('snapped onto the board\'s pads:', ', '.join(moved))
print('landing over 0.5 mm:', ','.join(sorted(r for d, r, c in landing if d > 0.5)) or 'none')

keep_models = {ref for ref, code in unmodelled} | hand_fitted | own_models | bad_wrl


def asDelivered(match):
    block = match.group(0)
    ref = reference(block)
    if ref not in keep_models:
        block = re.sub(MODEL_BLOCK, '', block, flags=re.S)
    if ref in hand_fitted:
        block = re.sub(r'(\(attr [^)]*?) dnp\)', r'\1)', block)
    return block


text = re.sub(FOOTPRINT_BLOCK, asDelivered, text, flags=re.S)
# one color line per mask and silk layer: a board's own (an adapter left green, say) would win over an added one
text = re.sub(r'(\(type "(?:Top|Bottom) (?:Solder Mask|Silk Screen)"\))\s*\(color "[^"]*"\)', r'\1', text)
for kind, color in (('Solder Mask', opt['mask']), ('Silk Screen', opt['silk'])):
    for side in ('Top', 'Bottom'):
        text = text.replace(f'(type "{side} {kind}")', f'(type "{side} {kind}")\n\t\t\t\t(color "{color}")')
text = re.sub(r'\(copper_finish "[^"]*"\)', f'(copper_finish "{opt["finish"]}")', text)
text = text.rstrip()
assert text.endswith(')')
open(out_path, 'w', encoding='utf-8').write(text[:-1] + ''.join(carriers) + ')\n')
print('kept own models for', sorted(keep_models), '| wrote', out_path)

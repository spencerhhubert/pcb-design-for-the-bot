"""Photoreal pictures of a board in one command. Run where KiCad 10 and Blender are.

usage: python3 render_board.py FOLDER/NAME.kicad_pcb [top] [bottom] [angle] [--transparent] [--OPTION VALUE ...]

1. Exports the board for Blender with pcb2blender (seconds, on the CPU).
2. Lists every footprint and whether its 3D model reached the export, into exports/NAME-models.txt: a fitted part
   whose model is missing looks unplaced in the picture, and nothing else warns of it.
3. Renders each view in Blender's Cycles on the GPU: exports/NAME-top.png, exports/NAME-bottom.png (the back as seen
   from behind) and, beside each, the .map.json that maps board mm to pixels; or exports/NAME-angle.png, seen from above and to
   one side. render_scene.py is what Blender runs.

The background is white, or clear with --transparent, to lay the board on a picture of your own. Other options go to
render_pcb.py as they are (--elevation 50 --azimuth -65, --exposure -2.5).

The board is drawn as its file has it: each footprint's own model, the stackup's mask and silkscreen colors and its
copper finish; footprints marked "do not populate" are left off. To show the board as an assembler delivers it (their
models, hand-fitted parts), make a render-only copy with as_delivered.py and render that.

From the environment:
  PCB2BLENDER   the folder blender_setup.sh filled (default ~/pcb2blender)
  BLENDER       Blender 5.1 or newer, with pcb2blender's importer installed (default blender)
  RENDER_PX     the picture's longer side in pixels (default 3000)"""
import json
import os
import re
import shutil
import subprocess
import sys
import time
import zipfile
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
KIT = Path(os.environ.get('PCB2BLENDER', '~/pcb2blender')).expanduser()
BLENDER = os.path.expanduser(os.environ.get('BLENDER', 'blender'))
LONG_SIDE = int(os.environ.get('RENDER_PX', '3000'))
MARGIN = 3.0             # white round the board, percent of its longer side
TEXTURE_DPI = 1016.0     # what pcb2blender rasterizes the board's layers at unless the picture needs more
TEXTURE_OVERSAMPLE = 1.5
GRAIN_PX_PER_MM = 21.0   # the scale at which pcb2blender's solder mask grain reads as a faint texture
KICAD_MODELS = ('/usr/share/kicad/3dmodels', '/usr/local/share/kicad/3dmodels',
                '/Applications/KiCad/KiCad.app/Contents/SharedSupport/3dmodels')


def loadPcbnew():
    """KiCad's Python, without the wx assertions its import prints, which mean nothing here."""
    stderr = os.dup(2)
    os.dup2(os.open(os.devnull, os.O_WRONLY), 2)
    try:
        import pcbnew
    finally:
        os.dup2(stderr, 2)
    return pcbnew


def outlineBox(pcbnew, board):
    """The board outline's box in KiCad mm, without the width of the lines that draw it."""
    outline = pcbnew.SHAPE_POLY_SET()
    if not board.GetBoardPolygonOutlines(outline, True) or outline.OutlineCount() == 0:
        sys.exit('the board has no closed outline on Edge.Cuts')
    box = outline.BBox()
    return [pcbnew.ToMM(v) for v in (box.GetLeft(), box.GetTop(), box.GetRight(), box.GetBottom())]


def throughVias(pcbnew, board):
    """Each through via as x, y, drill in mm: render_scene.py closes them."""
    return [[pcbnew.ToMM(v.GetPosition().x), pcbnew.ToMM(v.GetPosition().y), pcbnew.ToMM(v.GetDrillValue())]
            for v in board.GetTracks() if v.Type() == pcbnew.PCB_VIA_T and v.GetViaType() == pcbnew.VIATYPE_THROUGH]


def openHoles(pcbnew, board):
    """Each round unplated hole nothing is fitted in (a screw hole) as x, y, drill in mm: render_scene.py cuts them
    round. Plated ones are left: cutting through their barrels sometimes fills them instead."""
    holes = []
    for footprint in board.Footprints():
        if footprint.IsDNP() or not any(m.m_Show for m in footprint.Models()):
            for pad in footprint.Pads():
                drill = pad.GetDrillSize()
                if (pad.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH and drill.x == drill.y
                        and pad.GetDrillShape() == pcbnew.PAD_DRILL_SHAPE_CIRCLE):
                    holes.append([pcbnew.ToMM(pad.GetPosition().x), pcbnew.ToMM(pad.GetPosition().y),
                                  pcbnew.ToMM(drill.x)])
    return holes


def export(board_path, pcb3d):
    """The board as a .pcb3d: KiCad's VRML of the board and its parts, the layers as SVG, the stackup, the pads.
    Returns the names of the part models it carries and the stackup it will be drawn with."""
    result = subprocess.run([sys.executable, str(TOOLS / 'pcb3d_export.py'), str(board_path), str(pcb3d)],
                            capture_output=True, text=True, cwd=board_path.parent,
                            env=dict(os.environ, PCB2BLENDER_EXPORTER=str(KIT / 'exporter')))
    if result.returncode or not pcb3d.exists():
        sys.exit('the export failed:\n' + (result.stdout + result.stderr)[-2000:])
    with zipfile.ZipFile(pcb3d) as archive:
        models = {Path(n).stem for n in archive.namelist() if n.startswith('components/') and n.endswith('.wrl')}
        stackup = dict(re.findall(r'^(\w+) = "?([^"\n]+)"?$', archive.read('layers/stackup.toml').decode(), re.M))
    return models, (f'{stackup["mask_color"].lower()} mask, {stackup["silks_color"].lower()} silkscreen, '
                    f'{stackup["surface_finish"]} finish, {float(stackup["thickness_mm"]):g} mm thick')


def modelFile(written, folder):
    """Where a footprint's model path leads: ${KIPRJMOD} is the board's folder, KiCad's library variables its
    installed models, unless the environment says otherwise."""
    def variable(match):
        name = match.group(1) or match.group(2)
        if name in os.environ:
            return os.environ[name]
        if name == 'KIPRJMOD':
            return str(folder)
        if re.fullmatch(r'KICAD\d*_3DMODEL_DIR', name):
            return next((d for d in KICAD_MODELS if os.path.isdir(d)), match.group(0))
        return match.group(0)
    return folder / re.sub(r'\$\{([^}]+)\}|\$\(([^)]+)\)', variable, written)


def modelReport(pcbnew, board, folder, exported):
    """One row per footprint: reference, side, footprint, whether it has a body in the picture, and its model or why
    not. EXPORTED is the set of model names the export carries."""
    # as_delivered.py draws a part as the assembler's model, on a footprint of its own called REF_fab
    stand_ins = {f.GetReference() for f in board.Footprints() if f.GetReference().endswith('_fab')}
    rows = []
    for footprint in sorted(board.Footprints(), key=lambda f: [int(t) if t.isdigit() else t for t in
                                                                re.findall(r'\d+|\D+', f.GetReference())]):
        if footprint.GetReference() in stand_ins:
            continue
        models = [m.m_Filename for m in footprint.Models() if m.m_Show]
        a_part = not footprint.GetAttributes() & (pcbnew.FP_EXCLUDE_FROM_BOM | pcbnew.FP_BOARD_ONLY)
        if footprint.IsDNP():
            shown, note = 'no', 'not fitted (do not populate)'
        elif footprint.GetReference() + '_fab' in stand_ins:
            shown, note = 'yes', 'the assembler\'s model'
        elif not models:
            shown, note = ('MISSING', 'the footprint names no model') if a_part else ('-', 'not a part: no body')
        else:
            lost = [m for m in models if Path(m).stem not in exported]
            shown = 'MISSING' if lost else 'yes'
            note = '; '.join(m + ('' if m not in lost else ' (KiCad could not convert it)'
                                  if modelFile(m, folder).exists() else ' (no such file)') for m in models)
        rows.append((footprint.GetReference(), 'back' if footprint.IsFlipped() else 'front',
                     footprint.GetFPIDAsString(), shown, note))
    return rows


def writeReport(path, name, rows, stackup):
    head = ('ref', 'side', 'footprint', 'in the picture', 'model')
    widths = [max(len(r[i]) for r in rows + [head]) for i in range(4)]
    count = {key: sum(1 for r in rows if r[3] == key) for key in ('yes', 'MISSING', 'no', '-')}
    lines = [f'{name}: {len(rows)} footprints: {count["yes"]} drawn with their 3D model, {count["MISSING"]} fitted '
             f'parts missing one, {count["no"]} not fitted, {count["-"]} with no body (holes, pads, marks)',
             f'drawn with {stackup}', '']
    lines += ['  '.join(cell.ljust(width) for cell, width in zip(row, widths)) + '  ' + row[4] for row in [head] + rows]
    path.write_text('\n'.join(lines) + '\n')
    print('\n'.join(lines[:2] + [f'  MISSING {r[0]} ({r[2]}): {r[4]}' for r in rows if r[3] == 'MISSING']))


def render(view, pcb3d, scene, picture, box, res, options):
    command = [BLENDER, '-b', '--python-exit-code', '1', '-P', str(TOOLS / 'render_scene.py'), '--',
               str(TOOLS / 'render_pcb.py'), str(scene), str(pcb3d), str(picture), ','.join(f'{v:.4f}' for v in box),
               '--view', view, '--res', str(res), '--margin', str(MARGIN),
               '--hdri', str(KIT / 'hdri' / 'studio_small_09_2k.exr'), *options]
    started = time.time()
    result = subprocess.run(command, capture_output=True, text=True)
    if result.returncode or not picture.exists() or picture.stat().st_mtime < started:
        sys.exit(f'the {view} render failed:\n' + (result.stdout + result.stderr)[-3000:])
    print(f'{picture} ({time.time() - started:.0f} s)')


def main():
    sys.stdout.reconfigure(line_buffering=True)
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    board_path = Path(sys.argv[1]).resolve()
    rest = sys.argv[2:]
    first = next((i for i, a in enumerate(rest) if a.startswith('--')), len(rest))
    views, options = rest[:first] or ['top'], rest[first:]
    if '--transparent' in options:
        options.remove('--transparent')
    else:
        options.append('--white')
    if board_path.suffix != '.kicad_pcb' or not board_path.exists():
        sys.exit(f'{board_path} is not a board file')
    if set(views) - {'top', 'bottom', 'angle'}:
        sys.exit(f'the views are top, bottom and angle, not {" ".join(views)}')
    for needed in (KIT / 'exporter', KIT / 'hdri'):
        if not needed.exists():
            sys.exit(f'{needed} is missing: set PCB2BLENDER (see the top of {Path(__file__).name})')
    if not shutil.which(BLENDER):
        sys.exit(f'{BLENDER} is not a program here: set BLENDER (see the top of {Path(__file__).name})')
    version = re.search(r'Blender (\d+)\.(\d+)', subprocess.run([BLENDER, '--version'], capture_output=True,
                                                                text=True).stdout)
    if not version or (int(version.group(1)), int(version.group(2))) < (5, 1):
        sys.exit(f'{BLENDER} is {version.group(0) if version else "not Blender"}: set BLENDER to 5.1 or newer')
    folder, name = board_path.parent, board_path.stem
    exports = folder / 'exports'
    work = exports / 'render'  # this run's scratch: gone once the pictures are made, left for a look when one fails
    (work / 'tmp').mkdir(parents=True, exist_ok=True)
    # KiCad's and the exporter's temporary files go in the scratch too. KiCad keeps its instance lock among them, and
    # pcb2blender's exporter empties one fixed folder there: two runs sharing one would collide.
    os.environ['TMPDIR'] = str(work / 'tmp')
    pcbnew = loadPcbnew()
    board = pcbnew.LoadBoard(str(board_path))
    box = outlineBox(pcbnew, board)
    pcb3d = work / f'{name}.pcb3d'
    exported, stackup = export(board_path, pcb3d)
    writeReport(exports / f'{name}-models.txt', board_path.name, modelReport(pcbnew, board, folder, exported), stackup)
    width, height = box[2] - box[0], box[3] - box[1]
    margin = MARGIN / 100 * max(width, height)
    res = round(LONG_SIDE * min(1.0, (width + 2 * margin) / (height + 2 * margin)))
    px_per_mm = res / (width + 2 * margin)
    scene = work / f'{name}.scene.json'
    scene.write_text(json.dumps({'texture_dpi': max(TEXTURE_DPI, px_per_mm * 25.4 * TEXTURE_OVERSAMPLE),
                                 'mask_grain': min(1.0, GRAIN_PX_PER_MM / px_per_mm),
                                 'vias': throughVias(pcbnew, board), 'holes': openHoles(pcbnew, board)}))
    print(f'{width:g} x {height:g} mm at {px_per_mm:.1f} px/mm')
    for view in views:
        render(view, pcb3d, scene, exports / f'{name}-{view}.png', box, LONG_SIDE if view == 'angle' else res, options)
    shutil.rmtree(work)


if __name__ == '__main__':
    main()

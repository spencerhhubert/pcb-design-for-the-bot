#!/usr/bin/env python3
# pcb3d_export.py BOARD.kicad_pcb OUT.pcb3d : pcb2blender's exporter without the PCB editor.
# It normally runs inside pcbnew (pcbnew.GetBoard, pcbnew.ExportVRML). Here the board is loaded from the file and the
# VRML comes from kicad-cli with the same settings: meters, no DNP models, models beside it by relative path, page origin.
import os
import subprocess
import sys

EXPORTER_DIR = os.environ.get('PCB2BLENDER_EXPORTER', os.path.expanduser('~/pcb2blender/exporter'))
KICAD_CLI = os.environ.get('KICAD_CLI', 'kicad-cli')

sys.path.insert(0, EXPORTER_DIR)
import pcbnew  # noqa: E402

board_path, out_path = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
board = pcbnew.LoadBoard(board_path)
pcbnew.GetBoard = lambda: board


def exportVrml(wrl_path, scale, include_unspecified, include_dnp, export_models, relative, models_dir, x_ref, y_ref):
    assert scale == 0.001 and include_unspecified and not include_dnp and export_models and relative
    command = [KICAD_CLI, 'pcb', 'export', 'vrml', '--units', 'm', '--no-dnp', '--user-origin', f'{x_ref}x{y_ref}mm',
               '--models-dir', os.path.basename(models_dir), '--models-relative', '-f', '-o', wrl_path, board_path]
    result = subprocess.run(command, capture_output=True, text=True, cwd=os.path.dirname(wrl_path))
    if result.returncode:
        sys.exit('kicad-cli vrml export failed: ' + (result.stdout + result.stderr)[-800:])
    written = os.path.join(os.path.dirname(wrl_path), os.path.basename(models_dir))
    if written != os.path.abspath(models_dir) and os.path.isdir(written):
        os.replace(written, models_dir)
    return True


pcbnew.ExportVRML = exportVrml
# KiCad 10 numbers drill shapes from 1 (circle 1, oblong 2); the exporter reads KiCad 9's (circle 0, oval 1) and drops
# an oblong hole as unknown, so a slot or an oval light hole would render as solid board.
DRILL_SHAPES = {pcbnew.PAD_DRILL_SHAPE_CIRCLE: 0, pcbnew.PAD_DRILL_SHAPE_OBLONG: 1}
drillShape = pcbnew.PAD.GetDrillShape
pcbnew.PAD.GetDrillShape = lambda pad: DRILL_SHAPES.get(drillShape(pad), drillShape(pad))
from pcb2blender_exporter.export import export_pcb3d, get_boarddefs  # noqa: E402

board_defs, ignored = get_boarddefs(board)
export_pcb3d(out_path, board_defs)
print('wrote', out_path, os.path.getsize(out_path), 'bytes; boards', list(board_defs), 'ignored', ignored)

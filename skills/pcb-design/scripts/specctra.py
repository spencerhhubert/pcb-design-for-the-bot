import os
import sys

import pcbnew

USAGE = "usage: specctra.py export BOARD.kicad_pcb OUT.dsn | specctra.py import BOARD.kicad_pcb IN.ses [OUT.kicad_pcb]"


def loadBoard(board_path):
    project_path = os.path.splitext(board_path)[0] + ".kicad_pro"
    if not os.path.exists(project_path):
        sys.exit(f"missing {project_path}: net classes live there, refusing to export defaults")
    return pcbnew.LoadBoard(board_path)


def exportDsn(board_path, dsn_path):
    board = loadBoard(board_path)
    if any(track.GetClass() == "PCB_ARC" for track in board.GetTracks()):
        print("warning: arc tracks export as straight chords and come back from the session that way", file=sys.stderr)
    if not pcbnew.ExportSpecctraDSN(board, dsn_path):
        sys.exit("ExportSpecctraDSN failed")
    print(f"wrote {dsn_path}")


def importSes(board_path, ses_path, out_path):
    board = loadBoard(board_path)
    if not pcbnew.ImportSpecctraSES(board, ses_path):
        sys.exit("ImportSpecctraSES failed")
    pcbnew.SaveBoard(out_path, board)
    print(f"wrote {out_path}: {len(board.GetTracks())} tracks and vias")


def main(args):
    if len(args) >= 3 and args[0] == "export":
        exportDsn(args[1], args[2])
    elif len(args) >= 3 and args[0] == "import":
        importSes(args[1], args[2], args[3] if len(args) > 3 else args[1])
    else:
        sys.exit(USAGE)


if __name__ == "__main__":
    main(sys.argv[1:])

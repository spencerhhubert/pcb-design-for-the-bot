# boardgen: a board as a Python script

[scripts/boardgen](../scripts/boardgen/) writes a complete KiCad 10 project from one Python file: schematic,
board, routed copper, project rules, then the checks and a JLCPCB order package. Use it for a new board. For a
board someone drew in KiCad, edit the files in place instead ([files.md](files.md)): regenerating would throw their
layout away.

Start from [examples/usb-c-3v3/build.py](../../../examples/usb-c-3v3/build.py), a small board with every step in it.
Read a module's docstring before using it.

## Setup

KiCad 10 and Python 3.10 or newer. `python3 -m pip install numpy numba cairosvg easyeda2kicad`: the router needs the
first two, pictures the third, and measuring placements the last. Put `scripts/` on `PYTHONPATH`. KiCad is found in its
usual place on Linux and macOS; set `KICAD_CLI`, `KICAD_SYMBOLS` and `KICAD_FOOTPRINTS` when it is elsewhere.

KiCad on another computer you reach over SSH? Set `BOARDS_HOST=user@host` and run every command below through
[remote.sh](../scripts/remote.sh): `remote.sh PROJECT 'python3 build.py && python3 -m boardgen.checks . NAME erc drc plot'`.

## What each module does

| Module | Does |
| --- | --- |
| `circuit.py` | Parts, and the net on every pad, in titled groups. A pad with no net is an error; `None` leaves it open on purpose |
| `libs.py`, `footprints.py` | KiCad's libraries, box symbols for parts it lacks, and a project's own footprints |
| `passives.py` | Resistors and capacitors by value, with stocked LCSC numbers. Add rows with `stock()` |
| `schematic.py` | Draws the schematic: labeled groups with their design notes, one sheet per subject |
| `project.py` | The `.kicad_pro`: JLCPCB-safe minimums, strict DRC severities, net classes |
| `board.py` | Outline, placement, zones, keepouts, silkscreen, and the board file |
| `router.py` | Tracks given point by point, and a grid search for the rest (needs numpy and numba) |
| `frame.py` | One block's layout and routing set down several times or on several boards |
| `find.py` | Searches JLCPCB's parts: LCSC number, stock, class, price. `python3 -m boardgen.find "SOT-23 N-channel"` |
| `price.py` | Prices the board bare and assembled at JLCPCB with no upload: by quantity, option and part swap ([ordering](../fabrication/ordering.md)) |
| `fpinfo.py` | A footprint's size and pads, to read before placing it |
| `checks.py` | KiCad's ERC and DRC with zones refilled and parity, pictures of each layer and schematic sheet, close-ups |
| `verify.py` | What DRC does not check, and the board's own rules from `verify.json` |
| `jlc_measure.py`, `jlc_parts.py` | How JLCPCB's footprint for a part sits on KiCad's, pad by pad and pin name by pin name |
| `spice.py` | Runs one block through ngspice and refuses an answer it cannot trust ([simulation](../simulation/index.md)) |
| `fab.py` | Gerbers, drills, IPC-D-356 netlist, BOM and placement file, and a check of each |

## Order of work

1. Write `circuit()`. `passive()` takes stocked resistors and capacitors by value; `add()` takes any part, with its KiCad
   symbol, footprint and LCSC number. Name the project's library something KiCad has no library called. Put the reason for a value in the group's note, where a reviewer sees it.
2. `python3 -m boardgen.fpinfo Library:Footprint` for the parts you will place, then place them.
3. Route the critical copper with `track()`, `via()`, `fan()` and `drop()`; then `route()` nets in order of importance.
   `guide()` takes a net through the points you choose, `why()` says what blocks a straight line. An `Unroutable` net
   means move a part or change the order. Do not loosen the rules.
4. `python3 -m boardgen.checks FOLDER NAME erc drc plot`, and look at every picture. The numbers do not show a
   detour, a cut plane or a label under a part. Check that every plug and screw terminal faces out: the gray outline is
   its body.
5. `python3 -m boardgen.verify FOLDER NAME`, with the board's own limits in `verify.json`: a warning you mean
   to keep goes in its `allowed_warnings`, as the example's USB outline over the edge does.
6. `python3 -m boardgen.jlc_measure FOLDER NAME --write`, then `python3 -m boardgen.fab FOLDER NAME --stock`.
7. The review ([../review/checklist.md](../review/checklist.md)), then JLCPCB's placement preview
   ([../fabrication/assembly.md](../fabrication/assembly.md)).

## Limits

- The router searches two outer layers only and does not route matched pairs. Draw pairs with `track()`, and use inner
  layers through zones and `drop()`.
- Thermal spokes, plane quality and current limits are yours to design. Clean checks show that known mistakes are
  absent, nothing more.
- The rules, stackups and part numbers are JLCPCB's, read October to December 2026. For another fabricator, change
  `project.py`, `STACKUPS` in `board.py` and `FLOORS` in `verify.py`.
- `find.py`, `price.py` and `fab.py --stock` use the addresses JLCPCB's own pages use. They are undocumented and can change.

Sources: written for our own boards, 2026; the example was generated, routed and checked with KiCad 10.0.6.

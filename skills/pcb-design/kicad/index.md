# KiCad

Working in KiCad 10, headless or through a live session: the tools, the file format, the checks,
and the mechanical export.

1. [setup.md](setup.md): where the work runs, the tools, headless or live, version facts, libraries.
2. [boardgen.md](boardgen.md): the toolkit that writes, routes, checks and packages a new board.
3. [files.md](files.md): generating boards and schematics as text, format, nets, `pcbnew` traps, custom pads.
4. [checks.md](checks.md): ERC, DRC with zone refill, parity, routing check scripts, analysis.
5. [mechanical.md](mechanical.md): STEP export and the dimensions to read from it.
6. [live-api.md](live-api.md): driving a running KiCad through the IPC API
   and `kipy` when an interactive session is wanted.

Renders, for review and for product pictures, are in [../rendering/](../rendering/index.md).
Routing syntax and the Freerouting probe round trip are in
[../routing/headless-kicad.md](../routing/headless-kicad.md); fabrication and
assembly exports are in [../fabrication/outputs.md](../fabrication/outputs.md).

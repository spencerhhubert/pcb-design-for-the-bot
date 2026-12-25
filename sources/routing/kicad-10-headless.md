# KiCad 10 without the GUI: sources and tests

Behind [headless KiCad](../../skills/pcb-design/routing/headless-kicad.md), [checks](../../skills/pcb-design/kicad/checks.md)
and [outputs](../../skills/pcb-design/fabrication/outputs.md). Documents first, then what we ran ourselves on KiCad 10.0.6 and
Freerouting 2.4.1 (Ubuntu 22.04, October 2026). Behavior changes between releases, so repeat a test before relying on it.

## Documents

- KiCad, [command-line manual, 10.0](https://docs.kicad.org/10.0/en/cli/cli.html). Primary. `pcb drc` has
  `--refill-zones` and `--save-board`. There is no Specctra command, no autorouter and no separate zone
  fill. `export stats` writes track, via and copper statistics; `export svg` and `export pdf` take `--check-zones`.
- KiCad, [custom design rules, 10.0](https://docs.kicad.org/10.0/en/pcbnew/pcbnew.html#custom-design-rules). Primary for the rule syntax.
- KiCad, [10.0.0 release announcement](https://www.kicad.org/blog/2026/03/Version-10.0.0-Released/), March 2026. Primary.
  Length rules may be written in time, with tuning profiles per layer.
- KiCad, [Python bindings](https://dev-docs.kicad.org/en/apis-and-binding/pcbnew/index.html) and
  [IPC API](https://dev-docs.kicad.org/en/apis-and-binding/ipc-api/for-addon-developers/index.html). Primary. The
  SWIG `pcbnew` module runs without the editor, is deprecated, and is planned for removal in KiCad 11. The
  IPC API needs a running GUI in 9 and 10 (more in [llm-driven-layout.md](llm-driven-layout.md)).
- Freerouting, [documentation and releases](https://github.com/freerouting/freerouting). Primary; details in
  [autorouting.md](autorouting.md). The Linux zip bundles its own Java runtime. Its documentation runs ahead
  of the release: look for "Unknown settings property" in the log.
- Freerouting [issue 582](https://github.com/freerouting/freerouting/issues/582). Maintainer advice for dense boards: match the
  fab's limits, use small vias, escape dense pins first, and do not put keepouts on plane layers, because that blocks vias too.
- JLCPCB, [PCB capabilities](https://jlcpcb.com/capabilities/pcb-capabilities), for the text height and silkscreen clearance compared below.

## Tests: checks and exports

On a two-layer board, unless noted.

- `kicad-cli sch erc --format json` says its units are mm, but positions are 100 times too small: a pin at
  (16.51, 50.8) mm is reported at (0.1651, 0.508). `pcb drc` positions are right.
- `pcb export gerbers --subtract-soldermask` writes the mask openings into the silkscreen Gerber after the
  ink, behind one `%LPC*%` switch. In a review, gerbv's PNG export drew those openings as ink, so silk appeared to cover every pad.
- A board whose `plot_on_all_layers_selection` holds Edge.Cuts gets its outline on every layer, copper
  included, with `--board-plot-params`. An explicit `--layers` list does not.
- With minimum text height 0.8 mm and silk clearance 0 in the project, DRC passed 0.75 mm text and silk touching pads. DRC checks the project's numbers, not the fab's.
- An invalid rule condition, `A.NetName =~ 'OUT_*'`, left `pcb drc` running and exiting successfully while
  clearances went unchecked. Writing `==` with the wildcard restored it.
- On a four-layer fixture with deliberate faults, all seven custom rules fired by name: clearance, creepage, a divider exception and an inner-layer track ban.
- These rules also fired as written: `(constraint disallow track)` with `(layer "B.Cu")`,
  `(constraint length (max 20mm))`, and pair gap, uncoupled length, skew and width with `A.inDiffPair('USB')` on nets `USB_P` and `USB_N`.
- `pcb drc --refill-zones --save-board` wrote the zone fills into the file.
- `pcb export pdf --mode-single --scale 0`, then `pdftoppm -png -r 150`, gives a readable copper plot. The 3D render hides traces under the mask.

## Tests: zones

- A 2.54 mm header with 1.7 mm pads in a ground zone: at 0.5 mm zone clearance no copper remained between the pins; at 0.25 mm it did.
- A rule giving a pair 0.6 mm clearance to zones held the pour back. The same rule with its quotes lost never matched and raised no error.
- 10.0.6 has no Python call for teardrops; the GUI generates them.

## Tests: Freerouting round trip

A 35 x 22 mm two-layer board: one SOIC-8, passives, a 4-pin header and a ground zone.

- `ExportSpecctraDSN(board, path)` and `ImportSpecctraSES(board, path)` work without a window. Each import
  prints a harmless `m_choices.GetCount() > 0` assertion. The skill's [`specctra.py`](../../skills/pcb-design/scripts/specctra.py)
  ran from export through import, refill and a clean DRC.
- Net classes come from the `.kicad_pro` of the same name. A copied board without it exported every net as the default class.
- `.kicad_dru` rules are not exported.
- With default settings Freerouting reported 0 violations, while KiCad DRC found 7 tracks below the board's
  minimum width at SOIC pads and one dangling stub. `--router.fanout.enabled=false` gave a clean DRC; turning off `automatic_neckdown` did not help.
- It put ground and supply nets on the top layer with vias, and one 14.9 mm signal track across the plane.
  A higher trace cost in a `.rules` file changed nothing. `--router.layers.routable=true,false` also removed every plane via and left one net open.
- A locked, hand-routed net came back locked and untouched. An unlocked arc came back as a straight segment. Footprints did not move.
- 2.4.1 rejected the documented `--router.autorouter.enabled`, and accepted
  `--router.copper_to_edge_clearance_um=500`, `-dct 0` and `--router.job_timeout=00:05:00`.
- Board files (format 20260206) refer to nets by name, `(net "GND")`; there is no numbered net table.

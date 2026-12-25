# Autorouting: sources

Behind [the autorouting guidance](../../skills/pcb-design/routing/autorouting.md) and
[the headless round trip](../../skills/pcb-design/routing/headless-kicad.md). Read October 2026. "Vendor"
marks a source that sells what it describes: take its numbers as claims. What we ran ourselves is in
[kicad-10-headless.md](kicad-10-headless.md).

## Freerouting

### Project documents

- [README](https://github.com/freerouting/freerouting), maintained by Andras Fuchs. Specctra DSN in, SES
  out; GUI, command line, REST API and MCP server. The MCP default uses the public API; a local mode keeps the board on your machine.
- [Command-line arguments](https://github.com/freerouting/freerouting/blob/master/docs/command_line_arguments.md).
  `-de`, `-do`, `-dr`, `-drc`, `-mp` passes, `-mt` optimizer threads, `-dct 0`, `-da`, and any setting as
  `--name=value`. `-inc` takes net class names, not net names. A `.rules` file next to the DSN is applied
  without a word, and a leftover `freerouting.json` changes behavior.
- [Settings](https://github.com/freerouting/freerouting/blob/master/docs/settings.md). Precedence from
  defaults up to the API caller; `--router.result_json` for a machine-readable result; `via_costs`,
  `plane_nets`, and `plane_as_obstacle`, which is off by default, so foreign tracks may cross pours.
- [API](https://github.com/freerouting/freerouting/blob/master/docs/API/API_v1.md) and
  [self-hosting](https://github.com/freerouting/freerouting/blob/master/docs/self-hosting.md). The hosted service receives your board file.
- [KiCad plugin and integrations](https://github.com/freerouting/freerouting/blob/master/docs/integrations.md).
- [Releases](https://github.com/freerouting/freerouting/releases). 2.4.1 (September 2026) is built for
  Java 25 (class file version 69 in the jar), although older notes say 21. 2.2.3 fixed routing on boards with more than two copper layers.

### Source code

- [`Wiring.java`](https://github.com/freerouting/freerouting/blob/master/src/main/java/app/freerouting/io/specctra/parser/Wiring.java)
  and [`SesWriter.java`](https://github.com/freerouting/freerouting/blob/master/src/main/java/app/freerouting/io/specctra/SesWriter.java).
  Wires typed `route` or `protect` load as user-fixed, so tracks already on a KiCad board are obstacles that
  are never ripped up. Wires typed `fix` are left out of the session file. The session also carries footprint placements.

### Issues worth knowing

| Issue | What it shows |
|---|---|
| [133](https://github.com/freerouting/freerouting/issues/133), [358](https://github.com/freerouting/freerouting/issues/358) | The DSN differential-pair syntax is not honored |
| [716](https://github.com/freerouting/freerouting/issues/716) | No length matching or tuning |
| [488](https://github.com/freerouting/freerouting/issues/488) | Tiny track artifacts left under hand-routed pairs |
| [152](https://github.com/freerouting/freerouting/issues/152) | A plane left disconnected from itself on a 2-layer board |
| [558](https://github.com/freerouting/freerouting/issues/558) | KiCad does not export copper-to-edge clearance |
| [858](https://github.com/freerouting/freerouting/issues/858) | Violations that were already in the footprints; do not trust its own count, run KiCad DRC |
| [872](https://github.com/freerouting/freerouting/issues/872) | A board that 2.2.4 completed and 2.4.1 did not |
| [879](https://github.com/freerouting/freerouting/issues/879) | Non-convex custom pads become convex hulls |
| [759](https://github.com/freerouting/freerouting/issues/759), [368](https://github.com/freerouting/freerouting/issues/368) | Headless runs that hung on a dialog or wrote no nets; wrap runs in a timeout |
| [837](https://github.com/freerouting/freerouting/issues/837) | `--router.job_timeout`, and the maintainer's view that 8 hours means something is wrong |

## KiCad's side of the round trip

- [KiCad 10 command-line manual](https://docs.kicad.org/10.0/en/cli/cli.html). No Specctra export or import, and no autorouter.
- [KiCad 10 PCB Editor manual](https://docs.kicad.org/10.0/en/pcbnew/pcbnew.html). The GUI export and
  import. It says a session import only adds routing; the code below does more.
- [`specctra_export.cpp`, 10.0 branch](https://gitlab.com/kicad/code/kicad/-/blob/10.0/pcbnew/specctra_import_export/specctra_export.cpp).
  Exports width, clearance and via per net class. It does not export differential pairs, length or skew
  limits, `.kicad_dru` rules, or copper-to-edge and copper-to-hole clearance. Zones go out as planes from
  their outline, custom pads as convex hulls, arc tracks as straight chords.
- [`specctra_import.cpp`, 10.0 branch](https://gitlab.com/kicad/code/kicad/-/blob/10.0/pcbnew/specctra_import_export/specctra_import.cpp).
  Deletes every unlocked track and via, re-adds locked ones, moves footprints to the session's placement
  and does not refill zones. A failed import has already deleted tracks in memory, so do not save after one.
- [`pcbnew_scripting_helpers.h`, 10.0 branch](https://gitlab.com/kicad/code/kicad/-/blob/10.0/pcbnew/python/scripting/pcbnew_scripting_helpers.h).
  `ExportSpecctraDSN(board, path)` and `ImportSpecctraSES(board, path)` work without a window and return False on failure.
- [KiCad 10.0.6 release notes](https://www.kicad.org/blog/2026/08/KiCad-10.0.6-Release/): quoting and duplicate-reference fixes in the exporter.
- [KiCad issue 14439](https://gitlab.com/kicad/code/kicad/-/issues/14439): copper-to-hole clearance is ignored in the export.
- Community pipelines: KiCAD-MCP-Server pull requests [417](https://github.com/mixelpixx/KiCAD-MCP-Server/pull/417)
  (a False return reported as success; strip the placement block before import) and
  [419](https://github.com/mixelpixx/KiCAD-MCP-Server/pull/419) (grow round keepouts so mounting holes get the
  edge clearance), and [specs-to-pcb](https://github.com/bluzername/specs-to-pcb).
- Sierra Circuits, [Autorouting in KiCad with Freerouting](https://www.protoexpress.com/blog/how-to-autoroute-pcb-layout-in-kicad-using-freerouting-plugin/), 2024. A fab's tutorial: set the rules and route critical nets first.

## AI and cloud routers

### Quilter

- [Pricing](https://www.quilter.ai/pricing), [quickstart](https://docs.quilter.ai/get-started/quickstart),
  [differential pairs](https://docs.quilter.ai/physics-constraints/differential-pairs). Vendor. Priced per
  project by pin count; free-tier designs may be used to improve its model. Pairs at 100 or 85 ohm only, microstrip only, no multi-receiver pairs.
- [Project Speedrun](https://www.quilter.ai/project-speedrun) and [the write-up](https://www.quilter.ai/blog/compiling-an-ai-designed-computer).
  Vendor, with design files published. NXP i.MX 8M Mini reference design, 8 layers, 98.4 and 98.7 %
  completion, 38.5 hours of human work against a quoted 428. People placed the module and escaped the BGAs. No EMC or signal-integrity measurements given.
- Independent reactions: [EE Journal](https://www.eejournal.com/article/ai-powered-pcb-layout-tool-delivers-a-working-sbc/)
  and [Hacker News](https://news.ycombinator.com/item?id=46294254), where readers point out that it copies a
  reference design and dispute the manual estimate.
- [User forum](https://community.quilter.ai), 2026. Vendor-hosted user reports: ignored net classes, a
  returned `.kicad_pro` that lost data, and staff saying bus routing is not supported. Reports, not a sample.

### DeepPCB

- [KiCad page](https://deeppcb.ai/kicad-autorouter-alternative/), [plugin](https://github.com/instadeepai/deeppcb-kicad-plugin),
  [benchmarks](https://deeppcb.ai/benchmarks/). Vendor. Cloud router with a KiCad plugin; public tier up to 8
  layers and 1,200 airwires, DDR byte-lane matching listed as future work. Its figures are completion rates.
- [EEVblog 1535](https://www.eevblog.com/forum/blog/eevblog-1535-deeppcb-ai-autorouting-tested!/), March 2023.
  Independent test of an early beta that failed a simple board. Not a verdict on the current product.

### Others

- Flux, [Auto-Layout](https://docs.flux.ai/tutorials/auto-layout). Vendor. For simple to medium boards in Flux's own editor; it advises routing important signals by hand first.
- Cadence, [Allegro X AI announcement](https://www.digitalengineering247.com/article/cadence-introduces-allegro-x-ai), 2023. Vendor claims for small to medium designs.
- Siemens, [Fuse EDA agent](https://www.siemens.com/en-us/products/fuse-eda-ai-system/agent/). Vendor. Coordinates existing tools; no published routing results found.
- Zuken, [AIPR for CR-8000](https://www.zuken.com/us/resource/zuken-introduces-aipr-for-cr-8000-empowering-pcb-designers-with-innovative-ai-powered-place-and-route-technology/). Vendor. Inside CR-8000 only.
- [JITX](https://www.jitx.com/). Vendor. Boards as code with a router built in; it replaces the CAD flow.

## Classic and guided routers

- Altium, [Situs topological autorouter](https://resources.altium.com/p/automated-pcb-routing-with-situs-topological-autorouter),
  2025. Vendor, but frank: it needs planning, and setup can take longer than routing by hand.
- Altium, [ActiveRoute](https://www.altium.com/documentation/altium-designer/pcb/routing/activeroute). Guided routing that places no vias and has no power strategy.
- Eremex, [TopoR](https://t.eremex.com/). Vendor. Reads DSN and writes SES; about USD 2,000 to 10,000.
- Josh Levine, [Adventures in autorouting](https://wp.josh.com/2017/10/23/adventures-in-autorouting/), 2017.
  One small board through several routers: TopoR completed it cleanly, that year's Freerouting did not. One sample.

## Open-source routers to watch

- [KiCadRoutingTools](https://github.com/drandyhaas/KiCadRoutingTools): see [the tool comparison](../tools/agent-pcb-tools.md).
- [fastroute](https://github.com/parisxmas/fastroute), GPL-3.0. A Rust port of Freerouting; speed and pair-routing claims are the author's.
- tscircuit, [13 things I would have told myself before building an autorouter](https://blog.autorouting.com/p/13-things-i-would-have-told-myself),
  with a useful [discussion](https://news.ycombinator.com/item?id=43499992) of why boards have too few layers for chip-style routing.

## What practitioners say

Opinion, not measurement, and some of it old. The common view: place well, write the constraints down,
route critical nets by hand and lock them, and use an autorouter at most for simple low-speed nets or to test whether a placement can be routed.

- EEVblog, [To autoroute or not to autoroute](https://www.eevblog.com/forum/projects/to-autoroute-or-not-to-autoroute-that-is-the-question/), 2015.
- EEVblog, [Open source high quality autorouting](https://www.eevblog.com/forum/kicad/open-source-high-quality-autorouting-is-it-possible/50/), 2016.
- Hackaday, [KiCad autorouting made easy](https://hackaday.com/2023/04/14/kicad-autorouting-made-easy/), 2023, and its comments.
- Zach Peterson, [Should you use an autorouter?](https://www.nwengineeringllc.com/article/should-you-use-an-autorouter-for-pcb-design.php), 2020.
- Philip McGaw, [Never trust the autorouter](https://philipmcgaw.com/never-trust-the-autorouter/), 2022. It routed a tiny badge first time; the author uses it to test placement.
- KiCad forum, [Autorouter ignoring copper fills](https://forum.kicad.info/t/autorouter-ignoring-copper-fills/8296), 2017.

## Unsettled

- The command-line spelling of Freerouting's copper-to-edge setting: the release notes and the settings
  file differ. 2.4.1 accepted `--router.copper_to_edge_clearance_um` in our run.
- The oldest KiCad the DeepPCB plugin supports: its two pages say 6.0 and 10.0.
- Quilter's human-hours comparison is against a quotation, not a measured manual layout.

# Agent-friendly PCB tools compared

Open tools an agent can use to capture, lay out, check, export or measure a board, as of October 2026.
We read documentation and source at the commit shown; we did not install or run them. "Evidence" is the
best public account we found of someone using the tool. None of it shows that a tool makes a board
correct on its own. These projects move fast: a limit below may already be fixed, so check the current version.

## Capture, layout and review

| Tool | What it does | License | Evidence | Main limit |
|---|---|---|---|---|
| [KiStack](https://github.com/American-Embedded/kistack) `8494dbd` | Skill files for schematic, layout, parts, exports and Gerbers in KiCad | MIT-style, logo excluded | One public user report, no results shown | Instructions, not a checking engine |
| [Konnect](https://github.com/mixelpixx/Konnect) `9488e5f` | MCP server for KiCad 10: live PCB edits, schematic edits, review | AGPL-3.0 | [User report](https://news.ycombinator.com/item?id=49574139), who still routes by hand | Beta; most PCB calls need the board open |
| [kicad-mcp-pro](https://github.com/oaslananka/kicad-mcp-pro) `5532e7b` | MCP server, read-only review by default, edit and release modes | MIT | [JLCPCB walkthrough](https://jlcpcb.com/blog/kicad-mcp-how-to-design-a-pcb-with-claude-code); board not built | Needs Python 3.13 or later |
| [KiCadRoutingTools](https://github.com/drandyhaas/KiCadRoutingTools) `48a4e95` | Placement and routing on native KiCad 9 and 10 files | MIT | [Joystick board, built and working](https://blog.ant.org/make-a-pcb-for-the-kempston-joystick-interface/) after a connector fix | May record a relaxed clearance in the project |
| [Backplane](https://github.com/i2cjak/Backplane) `514d092` | Agent workspace on its own headless KiCad fork | MIT; fork GPL | [User report](https://news.ycombinator.com/item?id=50118285) | Needs its own KiCad build |
| [pcb (Zener)](https://github.com/diodeinc/pcb) `ecdc313` | Circuits as code, topology tests, SPICE, KiCad 10 layouts | MIT | [Detailed workflow account](https://github.com/drandyhaas/KiCadRoutingTools/discussions/407) | A second design format to adopt |
| [atopile](https://github.com/atopile/atopile) `619eda7` | Circuits as code with constraints and reusable blocks | MIT | [Blog experiment](https://atomic14.substack.com/p/vibe-coding-a-pcb-surprisingly-good), with human corrections, not yet built | A second design format to adopt |
| [tscircuit](https://github.com/tscircuit/tscircuit) `e739a56` | Circuits in TypeScript and React | MIT | [Its own analysis of agent failures](https://github.com/tscircuit/agent-benchmarking-2026-02/issues/5) | Its own platform, not a KiCad add-on |
| [SKiDL](https://github.com/devbisme/skidl) `881a4d0` | Circuits in Python, KiCad netlists | MIT | [LED panels, built](https://gregdavill.com/posts/2022-07-18-new-d20-panels/) (without agents) | ERC sees pin types, not whether the pinout is right |
| [SKiDL Skills](https://github.com/nickkraakman/skidl-skills) `1b33fb9` | Agent roles for sourcing and SKiDL code | MIT | The author's example | Footprint check tests that the file exists, not that it fits |
| [circuit-synth](https://github.com/circuit-synth/circuit-synth) `3aaff18` | Circuits in Python, SPICE, generated test plans | MIT | Brief recommendations only | Test plans carry built-in guesses, such as ±5 % rails |
| [ThomsonLint](https://github.com/holla2040/ThomsonLint) `8e9099a` | Rule-based review of KiCad and Fusion exports | MIT | [User report](https://www.reddit.com/r/PCB/comments/1snrd7w/ai_for_schematic_reviews_one_year_in/), Fusion | Its KiCad "schematic" nets come from the PCB pads |
| [kicad-tools](https://github.com/rjwalters/kicad-tools) `e2253a3` | KiCad scripts, router and checks | MIT | [Its own router comparison](https://github.com/rjwalters/kicad-tools/blob/e2253a37e75043f5f8af5835537a6a4ec7355012/docs/research/kicad-routing-tools-comparison.md) | A competitor's benchmark; its own failures are included |
| [kicad_skills](https://github.com/sabas0ba/kicad_skills) `730afba` | Containerized review and fabrication exports | Apache-2.0 | None found | A missing schematic or PCB stage can be skipped |
| [KiChad](https://github.com/10-X-eng/KiChad) `10c83fa` | KiCad fork with an embedded agent | GPL-3.0 | No independent test found | Its status page lists release work still open |

## Parts, exports, simulation and instruments

| Tool | What it does | License | Evidence | Main limit |
|---|---|---|---|---|
| [pcbparts-mcp](https://github.com/Averyy/pcbparts-mcp) `0cc9443` | Part search over JLCPCB, LCSC and others | MIT | [Forum recommendation](https://forum.kicad.info/t/kipilot-mcp-server-has-been-released-for-kicad-10-x-pcb-workflows/69049/16) | Unknown specifications can pass as compatible |
| [easyeda2kicad](https://github.com/uPesy/easyeda2kicad.py) `fff10a3` | Imports EasyEDA symbols, footprints and 3D models | AGPL-3.0 | [Walkthrough](https://www.atomic14.com/2024/02/03/easy-kicad-symbol-footprint-3dmodel) | Copies the source library, errors included |
| [KiBot](https://github.com/INTI-CMNB/KiBot) `8a5106e` | Fabrication outputs from CI | AGPL-3.0 | [Working CI pipeline](https://stefan.schueller.net/posts/ci-cd-with-kicad-and-gitlab/) | Filters can drop parts on purpose; reconcile counts |
| [KiKit](https://github.com/yaqwsx/KiKit) `958abd0` | Panels and fab exports | MIT | [Mixed panel](https://0x2a.cz/blog/kicad-jlcpcb-panelization/); [panel built and assembled](https://brandonstangents.com/projects/2024-07-29-magspoof/) | Its DRC step does not request schematic parity |
| [gerber2ems](https://github.com/antmicro/gerber2ems) `39d13fc` | openEMS simulation from Gerbers | Apache-2.0 | [Antmicro's VNA comparison](https://antmicro.com/blog/2025/07/recent-improvements-to-antmicros-signal-integrity-simulation-flow); [tutorial](https://nuclearrambo.com/wordpress/gerber2ems-a-short-tutorial-to-simulate-your-pcbs-in-openems/) | Default model has lossless copper and dielectric |
| [lecroy-mcp](https://github.com/lucasgerads/lecroy-mcp) `3c866b3` | Reads LeCroy oscilloscopes | AGPL-3.0 | [Author's demonstration](https://lucasgerads.com/blog/lecroy-mcp-spice-demo/) | Can also write settings and drive outputs |
| [spicelib-mcp](https://github.com/lucasgerads/spicelib-mcp) `cf5e6e1` | Runs ngspice, LTspice and Qspice | GPL-3.0+ | Same demonstration | Reports that a run finished, not that it met a limit |
| [Saleae Logic 2 MCP](https://docs.saleae.com/mcp/guides/getting-started) | Captures and decodes on Logic analyzers | [Automation API](https://github.com/saleae/logic2-automation) Apache-2.0 | Vendor documentation | Marked experimental |

## Notes on the points the skill uses

### Tool results that need a second look

- **Konnect:** [`audit_decoupling`](https://github.com/mixelpixx/Konnect/blob/9488e5f09717cb508cb25779dc16586d1f06f758/crates/konnect-core/src/tools/design_review.rs)
  checks connectivity and says so with `pcb_distance_checked: false`. Its [review skill](https://github.com/mixelpixx/Konnect/blob/9488e5f09717cb508cb25779dc16586d1f06f758/crates/konnect/assets/skills/kicad-review/SKILL.md)
  returns INCOMPLETE when evidence is missing, a pattern worth copying.
- **kicad-mcp-pro:** the [release check](https://github.com/oaslananka/kicad-mcp-pro/blob/5532e7b83c3ea737020ebd2b2b7a4087e1a5396c/src/kicad_mcp/manufacturing/release_evidence.py#L183)
  counts violations and unconnected items and treats a missing field as zero; it does not read the parity
  list separately. Read from source, not reproduced. In the JLCPCB walkthrough, overlapping labels joined two nets and a pin-by-pin netlist comparison caught it.
- **KiCadRoutingTools:** the [README](https://github.com/drandyhaas/KiCadRoutingTools/blob/48a4e95e4c146a9f82c83890138f2b0561c4c7d5/README.md#4-verify-results)
  says routing steps record the smallest clearance they used in the project file, and the checker then
  grades at that value. Keep the approved rules and check the final board against them. It has no push and shove or blind vias, and zones need refilling.
- **ThomsonLint:** its [exporter](https://github.com/holla2040/ThomsonLint/blob/8e9099a6cd88d05b1e1723038b1e22a5cc4592e1/tools/kicad-export.py#L1043)
  builds schematic nets from PCB pads, so it cannot show schematic-to-board parity.
- **pcb (Zener):** its [SPICE skill](https://github.com/diodeinc/pcb/blob/ecdc31376f62233908e5fbae2f10b48af17e41d8/skills/spice-sim/SKILL.md)
  warns that `pcb sim` can report success after a failed `.meas`, a missing plot or a division by zero. Read the numbers and the log.
- **pcbparts-mcp:** the [alternatives checker](https://github.com/Averyy/pcbparts-mcp/blob/0cc9443c469d5ea593e7a977ebfd4d8f0f191673/src/pcbparts_mcp/alternatives.py#L1406)
  lists unparseable fields separately but can still return `compatibility_verified: true`, and does not require the same package by default.

### Panel and placement exports

- **KiBot** [notes on positions](https://github.com/INTI-CMNB/KiBot/blob/8a5106ecdbdaa0057255496fe768766df493221d/docs/source/notes_position.rst):
  footprint, assembler and reel orientation are three things, and a BOM-based position file of a panel
  with repeated references returns only one of them. [DRC options](https://github.com/INTI-CMNB/KiBot/blob/8a5106ecdbdaa0057255496fe768766df493221d/docs/source/configuration/preflights/DRCOptions.rst)
  can ignore unconnected items or continue after errors, so keep the native report.
- **KiKit** [JLCPCB export](https://github.com/yaqwsx/KiKit/blob/958abd031e3d254d9777f6c192badbdb1c1c3757/docs/fabrication/jlcpcb.md):
  drops DNP and ignored parts, then keeps what both the BOM and the placement file contain. Two matching files can both be missing a part.

### gerber2ems

[The default geometry](https://github.com/antmicro/gerber2ems/blob/39d13fc60a6940214a47ffbcf2e164f2c6533b61/src/gerber2ems/simulation.py#L97)
uses ideal metal and a dielectric without loss tangent ([openEMS materials](https://docs.openems.de/en/latest/concepts/properties.html)).
[Its impedance](https://github.com/antmicro/gerber2ems/blob/39d13fc60a6940214a47ffbcf2e164f2c6533b61/src/gerber2ems/postprocess.py#L123)
is the port's input impedance, which is not automatically a line's characteristic impedance. A [reported wrong result](https://github.com/antmicro/gerber2ems/issues/26)
came from port dimensions and was corrected: refining the mesh cannot fix a bad port. Antmicro's
[slicing article](https://antmicro.com/blog/2024/07/automated-pcb-trace-selection-for-si-simulation) states what geometry it removes and what it replaces.

### Backplane

- Its fork follows KiCad's development branch: [`BACKPLANE_IPC.md` and `PATCHES.md`](https://github.com/BackplaneWorks/Backplane_KiCad/tree/backplane/master)
  say its files are not readable by stock KiCad 10.0.x without a downgrade export and that the SWIG
  `pcbnew` module is gone. The gaps in KiCad's headless API listed in [live-api.md](../../skills/pcb-design/kicad/live-api.md) come from there.
- The [IPC document](https://github.com/i2cjak/Backplane/blob/514d092d19019445164029671dac7b321e813d3d/docs/kicad-ipc.md)
  says its runtime test prints `skipped: no runtime` and exits 0 when no KiCad is present. A green run is not proof the test ran.

## Tests of checkers and agents

- **A checker that passed swapped nets:** [kicad-tools issue 5937](https://github.com/rjwalters/kicad-tools/issues/5937), repaired in
  [PR 5974](https://github.com/rjwalters/kicad-tools/pull/5974), October 2026. A pad-net check accepted a
  connector with swapped nets. Try a checker on a known-good board and on a deliberately wrong one. Both reports are the maintainers' own.
- **[pcba-bench](https://github.com/rjwalters/pcba-bench/tree/e1f63afa4f0fad69ca3977150c8bca5bf7df121f)**, MIT. Plants specific defects and
  requires the matching check to fail. A skipped mutation does not fail the run, so count what ran. No scored runs at that commit.
- **[kicad-agentic-mcp live benchmark](https://github.com/nevenfo/kicad-agentic-mcp/blob/fc568cf188911e5a91ede54798003fe074b19404/docs/benchmark-pcb-live-v2.md)**, AGPL-3.0.
  Compares the live board with the saved file. Its baseline failures include routing to an old pad
  position and reporting zero parity errors when parity was never requested. One Windows setup, small boards.
- **[EEBench](https://eebench.org/blog/can-ai-design-circuit-boards-yet/)**, funded by atopile. Named requirements checked by SPICE with real part
  tolerances. Circuits only, no layout or built boards.

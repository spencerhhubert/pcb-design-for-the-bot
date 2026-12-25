# Checking a KiCad design

Running ERC, DRC and schematic parity and structured analysis, and reading
their results. Renders are in [../rendering/](../rendering/index.md). Read before calling any schematic or board done, and
after every change that moves copper. What to look for beyond the tools is in
[../review/](../review/).

## ERC, DRC and parity

```bash
"$KICAD_CLI" sch erc --severity-all --exit-code-violations --output out/board.erc.rpt board.kicad_sch
"$KICAD_CLI" pcb drc --refill-zones --save-board --schematic-parity --format json --severity-all --exit-code-violations --output out/board.drc.json board.kicad_pcb
```

- `--refill-zones --save-board` fills every zone and writes the filled board
  back, so later exports see the same copper DRC checked. Run on an
  authorized working copy, preserve the change diff, and identify/hash the
  final checked files; an initial commit alone may no longer identify them.
- Use schematic checks when a schematic exists. DRC exit 5 means violations.
- Read `violations`, `unconnected_items` and `schematic_parity` separately;
  zero unconnected pads is not a clean DRC.
- `unconnected_items` includes a ground pin walled off from its pour. A new
  track and via beside a pad can cut its last spokes (`starved_thermal`): rerun
  after every small edit.
- Parity compares footprint fields with their symbol's (KiCad 10:
  `footprint_symbol_field_mismatch`). A script that edits a Value,
  Description or Datasheet on the board alone, or in the schematic alone,
  shows up there; change both sides in the same step.
- Fix the design or write down a specific, justified exception. Never
  disable a rule globally to hide a generation error. Lock critical KiCad DRC
  severities in `.kicad_pro` to `error` (`copper_sliver`,
  `courtyards_overlap`, `solder_mask_bridge`, `starved_thermal`,
  `silk_over_copper`, `holes_co_located`, `annular_width`,
  `copper_edge_clearance`, `hole_clearance`, `hole_to_hole`, and
  `silk_overlap` on tight boards), disable blind/buried/microvias on 4-layer
  standard builds, and run `--all-track-errors`.
- Preserve requirement-derived project/custom rules before using an external
  editing or routing tool. Inspect its rule changes and check the final saved
  output against the approved constraints; a tool's relaxed output rules do
  not redefine acceptance.
- DRC does not check return paths, strap pins, pinouts or ratings: those are
  [../review/checklist.md](../review/checklist.md).

## Routing check scripts

DRC checks clearances and connectivity, not whether the copper is good. When
an agent routes a board by script ([../routing/scripted-routing.md](../routing/scripted-routing.md)),
it also writes check programs once and reruns them after every group of nets.
They read the saved `.kicad_pcb` as text (standard library only, like the
generators; the project's `.kicad_pro` gives the classes) and exit non-zero on
a finding, so they join the DRC run.
[verify.py](../scripts/boardgen/verify.py) already does several of them for
boards made with [boardgen](boardgen.md), with the board's own limits in a
`verify.json`; write the rest for your project:

- **Angles:** every segment is at 0, 45 or 90 degrees, with no acute turn.
- **Spacing in buses:** the tracks of each declared bus share a layer and keep
  one center-to-center pitch along their parallel run; flag a run where it
  changes.
- **Detours:** each signal net's routed length against its Manhattan length,
  sorted, worst first.
- **Width against net class:** no segment narrower than its class, none
  narrower than the net's current needs, no neck at a pad or via
  ([../routing/power-routing.md](../routing/power-routing.md)).
- **Plane layer:** no track on the reference-plane layer; no signal crossing a
  slot or split ([../routing/planes-and-pours.md](../routing/planes-and-pours.md)).
- **Stubs and dead ends:** a track end that touches nothing; a zero-length
  segment; a via with one connection.
- **Via count per net,** and a ground via within 1 to 2 mm of a fast net's
  layer change ([../routing/gotchas.md](../routing/gotchas.md)).
- **Copper under mounting hardware:** after the refill, the distance from each
  mounting hole's center to the nearest copper of every net, per layer
  (pours, tracks, vias), against the washer or standoff radius
  ([../layout/placement.md](../layout/placement.md)). DRC is silent here
  without a rule area. One board had its ground pour 0.25 mm from every hole
  and a USB VBUS track 0.33 mm from one, under the standoff, through four
  review rounds. Inner layers count too when the screw passes through them.
- **Edge connectors face outward:** for every horizontal or edge-mounted
  connector, the body lies between its pads and the nearest board edge, and its
  front is within 3 mm of that edge (or overhangs as its drawing says).
  Qualify it by turning one connector 180 degrees in a copy: it must fail.
- **Assembler's footprint fits:** every placed part has a measured rotation and
  origin, none marked unverified
  ([../fabrication/assembly.md](../fabrication/assembly.md#measure-the-correction-do-not-guess-it)).
- **Return paths over split supply layers:** after the refill, list where a
  signal on one outer layer crosses a gap between pours on the inner layer it
  references, and how long it runs along the gap. Ignore antipads. Crossings
  are square and at most about 1 mm; a run along a gap is a finding; a bundle
  that must cross gets 100 nF from supply to ground within about 5 mm.
- **Slots from via rows:** the longest cut in each ground plane, from merged via
  and pin clearances.
- **Protection and quiet zones:** each TVS or ESD array within about 15 mm of
  its connector; no foreign track inside a crystal's courtyard on any layer or
  under a converter's switch node; pair skew within its budget.
- **Domain gaps:** the smallest copper distance between two grounds or voltage
  domains that must stay apart, per layer, pours included.
- **Router leftovers:** when a search finishes the last nets, list each net it
  touched with length and vias, and read them one by one
  ([../routing/scripted-routing.md](../routing/scripted-routing.md)).
- **Protected blocks unchanged:** after any edit, the copper of every net that
  was not meant to change is identical to the version before.

Qualify custom and external checks on disposable copies with both a valid
control and a deliberate relevant fault. Require the expected check to detect
that fault; an unrelated failure does not prove coverage.
Prove custom DRC rules the same way
([../routing/headless-kicad.md](../routing/headless-kicad.md)). A check script
passing is not a clean board: DRC, the per-layer plots and the review lists
still apply.

## Structured analysis

```bash
"$PYTHON_BIN" "$KICAD_HAPPY/scripts/analyze_pcb.py" board.kicad_pcb --analysis-dir out/analysis --full
"$PYTHON_BIN" "$KICAD_HAPPY/scripts/analyze_schematic.py" board.kicad_sch --analysis-dir out/analysis
```

Read the toolkit's own skill for its full review workflow. Run an analyzer
with `--schema` before assuming JSON fields; tracks are a summary object
unless `--full` is given. Check findings against the raw files and the
component datasheets: a parser report is not proof of ratings, pinout,
current capacity or contact life.

For each claimed check, retain the executed command/configuration and enabled
check modes; inspect its input origin, coverage fields and failure/skip
behavior. A decoupling-connectivity result with
`pcb_distance_checked: false` says nothing about placement. Missing runtime,
skipped analysis, empty coverage and successful process exit remain distinct
from a completed passing check. Require the expected result fields and declared
hierarchy coverage; missing or malformed data stays unverified even when the
wrapper reports PASS. Preserve these states in the report.

Sources: our own boards, 2026 (mounting hardware, split-supply crossings, domain gaps);
[LLM-driven layout notes](../../../sources/routing/llm-driven-layout.md)
(the routing check scripts), [KiCad 10 headless notes](../../../sources/routing/kicad-10-headless.md),
[inspected agent-tool contracts](../../../sources/tools/agent-pcb-tools.md); [original checker evaluation cases](../../../sources/tools/agent-pcb-tools.md#tests-of-checkers-and-agents).

# Electrical checks before ordering

Run the [review process](../review/process.md),
[checklist](../review/checklist.md) and [KiCad checks](../kicad/checks.md)
first. Use this procedure to make the critical electrical claims auditable.
Freeze the candidate and record evidence using
[evidence-and-release.md](evidence-and-release.md). These are predictions
and representation checks; physical qualification remains unperformed.

The workflow below is engineering synthesis from the cited sources. Exact
part datasheets and product requirements supply the limits.

## Separate the claims

Record tool version, severity settings, ignored checks and reviewed
exclusions. ERC depends on symbol electrical types; a power flag asserts a
source. Parity checks agreement between schematic and board. Neither
establishes agreement with the physical part or functional requirements.
Keep datasheet correctness, CAD agreement and
[fabrication-output correctness](manufacturing.md) separate. [DV01–DV02]

## Audit critical endpoints independently

- Build an expected table from the exact purchased package's datasheet:
  reference, physical pin, function, required net and source section.
- Compare it with exported symbol-pin data and schematic netlist endpoints;
  account for hidden supplies, exposed pads and deliberately unused pins.
  Check the [footprint mapping](../parts/footprints.md) separately. [DV01]
- Mark checked endpoints and unresolved mismatches. Do not derive the
  expected table from the same symbol being checked; agreement would
  preserve its mistakes.
- Trace each export to its native source. A purported schematic netlist
  reconstructed from PCB pads is not independent schematic/PCB parity
  evidence; compare the native schematic export with the saved board.
- Reconcile firmware configuration through MCU package pin and CAD net to
  external function. Include peripheral instance/channel, direction,
  polarity and reset state. Re-export after the final configuration change.
  STM32CubeMX can export alternate-function CSV; pin fixed assignments to
  prevent automatic remapping. For other MCUs use their own documentation.
  Pinmux validity does not establish external electrical compatibility. [DV10]

## Qualify critical input data

For each input that controls a limit or model, retain the exact part/package,
operating configuration, source revision and page/table. Label values as
specified, derived, estimated or unknown; preserve derivations and assumptions.
Missing parasitic or switching data must not become zero.

Check the original document and its scope before reusing a cached component
record. Match supply mode, pin bank, temperature and measurement boundary;
a newer revision or a different configuration can invalidate the old limits.
A field with unresolved provenance cannot support an unconditional pass.

## Calculate critical margins

For each critical function, record requirement, equation, parameter sources,
load/temperature conditions, bounded inputs, dependency assumptions,
predicted range and remaining margin. Prioritize regulator setpoint,
current limit, reset/strap thresholds and analog scaling. [DV03]

- Cross-check simulation with a hand approximation. Keep a shared physical
  parameter consistent throughout one scenario; do not use both its minimum
  and maximum simultaneously. Separate systematic biases from random
  variation; RSS requires justified random terms and correlations. [DV03]
- Enumerate justified min/max corners for a small block and retain the worst
  case identity with numeric results. N independent indexed parameters
  require 2^N combinations plus nominal in the demonstrated LTspice method.
  Check for interior extrema before claiming corner coverage. [DV04]
- Distinguish nominal, bounded and statistical results. Record assumed
  distributions, correlations and sample count. A tolerance does not specify
  a Gaussian distribution; finite Monte Carlo extrema are sample extrema,
  not guaranteed bounds. [DV05]

Use the existing [interface guidance](../schematic/signals.md) and
[power/interface tests](power-and-interfaces.md) for compatibility and
partial-power evidence; exact device conditions control the limits.

## Propagate the power budget

Draw sources, converters and loads as a connected tree. For each operating
scenario, propagate downstream power upstream through conversion losses;
report per-stage dissipation and source demand. Record voltage ranges,
loads and efficiency assumptions. A child rail's output current is not its
parent's input current. [DV06]

Include simultaneous loads that can occur, startup demand and connector,
cable, fuse and switch losses. Keep regenerative/reverse-flow analysis
separate: a forward budget cannot prove the source can absorb returned
energy. Compare results with the existing
[power-review requirements](../review/checklist.md).

## Qualify simulation evidence

- Require the named measurements to exist, be finite, use the expected
  units/time windows and satisfy explicit limits. Inspect simulator logs:
  a wrapper can exit successfully with failed `.meas`, absent plots or
  invalid arithmetic. Distinguish execution/model errors from a simulated
  electrical failure.
- Record exact model file/version, device/package, terminal mapping,
  supported mechanisms and validity ranges. Match key datasheet conditions
  before using its results in the design. Unsupported behavior stays
  unverified. AC analysis is local small-signal behavior; large-signal claims
  need transient stimuli and a model containing the relevant behavior. [DV07]
- Check thermal boundaries explicitly. In Nexperia's five-pin models,
  fixing junction temperature disables self-heating; mounting-base behavior
  needs the intended external thermal path. Typical electrical curves do
  not represent process limits. Their validity table excludes gate leakage
  and temperature dependence for some charge parameters. Do not generalize
  these properties to other model families. [DV08]
- Tighten maximum time step and relevant tolerances for critical conclusions;
  compare numeric peak/settling/oscillation results. Preserve solver version,
  settings and warnings. Numerical damping can conceal instability;
  convergence alone does not validate the model or circuit. Investigate
  materially changing results before accepting them. [DV09]

Sources: [desk-review originals](../../../sources/testing/desk-review.md),
DV01–DV10; [component-record and configuration sources](../../../sources/testing/primary-sources.md); [agent-tool source contracts](../../../sources/tools/agent-pcb-tools.md). The endpoint audit, evidence fields and scenario workflow are
engineering synthesis; no source establishes a particular board's validity.

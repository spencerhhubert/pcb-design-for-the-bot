# Isolation and partial-power diagnostics

Use after mapping [supplies and interface returns](power-and-interfaces.md).
Verify the fitted part, suffix, local reference and pin limits. These are
conditional diagnostic methods, not insulation qualification or hardware
results. Keep stimuli within the approved operating envelope; use a qualified
lab for intentional CMTI, surge or withstand stress.

## Correlate common-mode transients with output errors

During permitted system switching, hold an isolator input high then low.
Capture local output and ground-to-ground transient with appropriately rated
isolated instrumentation; correlate errors with polarity, slew and local
supply. Use the receiver's thresholds and permitted pulse widths. Passing
bounds only the observed environment, not rated CMTI across process and
temperature. Separate intentional pulse injection from this diagnostic. [I01]

## Verify what an absent supply actually does

Capture both local supplies and output through allowed sequences. Compare
source absent with input quiet versus specified drive, only where pin limits
permit. A backpower warning is not permission to drive an unpowered input
beyond its supply-relative rating. A driven input can lift floating VCC.
ISO772x Table8-2 defines an intermediate supply region and output-side-off
state as undetermined; verify the exact device's table. Stop on unintended
injection. An undefined state is not a failed device default; if the system
requires a benign output there, prove that external circuitry provides it. [I02]

## Measure timing after optical saturation

Capture LED current and loaded collector waveform over required pulse widths
and duty cycles. Judge receiver threshold crossings and pulse distortion,
including permitted temperature/load corners. Adequate static CTR can coexist
with delayed turn-off from phototransistor charge storage. Preserve the
actual load and pull-up. Storage-like tails are not unique evidence: input
slew and output capacitance can also delay edges. [I03]

## Match CTR measurements to the operating point

Measure LED current, output load and sink margin at the intended low-state
voltage and permitted temperatures. Compare with the exact part/bin's
minimum specifications and corresponding conditions. Linear and saturated
CTR are different operating points. Typical normalized curves guide corner
selection, but do not guarantee a population; example lifetime allowances
cannot establish another part's aging margin. Verify timing separately. [I04]

## Separate apparent aging from changed bias

Before attributing weak optical response to age, repeat comparisons at
matched LED current, collector-emitter voltage, temperature and load. Use an
appropriate known-good same-bin reference where available; preserve operating
history. Recovery under matched conditions identifies a confound. A persistent
CTR deficit cannot alone distinguish LED aging from transistor, assembly or
contamination damage. Escalate when that distinction affects disposition. [I05]

## Account for AC current across the barrier

Inventory intended and parasitic barrier capacitances, including isolated
power and instruments. At permitted load states, correlate local rail noise,
ground differential and errors with independent timing; keep fixture geometry
fixed. A new return path can reroute noise and hide a symptom. Do not add
barrier capacitance without isolation-design review. Device-specific spectral
examples and bench results do not establish compliance. [I06]

## Include isolated-probe geometry in the fixture

Record probe-head placement and nearby conductors. With unchanged electrical
connections and safe clearances, compare normal operation at positions
permitted by the instrument manufacturer; observe errors independently.
Galvanic isolation does not remove common-mode capacitance. Geometry
sensitivity implicates loading but cannot establish the unprobed waveform.
Use the actual instrument's ratings and capacitance; retain protective earth. [I07]

## Exercise control pins separately from signal pins

Extend the partial-power matrix to permitted I/O and SEL/EN states while
measuring the off rail and downstream physical pin. Powered-off signal-path
protection does not establish fail-safe control-pin protection. Identify
debugger/generator paths; stop on excess injection. A downstream edge alone
cannot distinguish capacitive feedthrough, back-powered conduction or receiver
pickup without rail/current observations. [I08]

Sources: [I01–I08 isolation evidence](../../../sources/testing/isolation.md).

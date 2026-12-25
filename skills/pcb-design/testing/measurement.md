# Measurements that can be trusted

## Validate the probe connection first

- Map earth, supply negative, host USB, programmer and scope grounds before
  attaching them. Use an appropriately rated differential or isolated
  measurement for a floating node. A normal probe's ground clip is not an
  independent negative input. [R03]
- For ripple, minimize the loop at the capacitor with a ground spring or
  suitable coax fixture with appropriate DC blocking, termination and input
  ratings; do not load a DC rail directly with a 50-ohm scope input.
  Repeat a suspicious spike with a smaller loop;
  long leads can create ringing. Check probe attenuation, dynamic range,
  noise floor and bandwidth before interpreting millivolts. [R03]
- Record coupling and bandwidth. AC coupling helps inspect small ripple but
  does not establish the DC rail value or its entire startup excursion.
  Capture those separately. [R03]

## Prove the actual connection

With all sources removed and stored charge discharged, check accessible
component lead to component lead where possible. Pad-to-pad continuity can
miss an unsoldered lead. Account for parallel paths before concluding that
one component or joint is good. [R02]

## Capture startup, not only the settled display

Trigger on input or enable and capture input, output and enable together.
Distinguish no switching from an attempted startup followed by shutdown.
Compare UVLO, enable, soft-start and protection behavior with the exact
converter's datasheet. A DMM showing zero can miss those attempts. [R01]

Current limiting plus collapsed voltage is a symptom. Stop sustained
abnormal operation, then distinguish a short from inrush, excessive load,
UVLO cycling and startup/protection behavior. Increasing the limit without
that diagnosis can damage the board. [R01]

## Measure resistance and contact quality deliberately

For a low-resistance path, use separate force and sense connections at the
actual endpoints, within a safe test-current envelope. Report the measured
voltage and current, not only a continuity beep. A two-wire reading includes
lead/contact resistance and can conceal the quantity being assessed. [R04]

For precision milliohm work, assess thermal EMFs, contact nonlinearity and
self-heating. Current reversal or offset compensation is useful only where
the isolated circuit permits it. If a connector specification calls for
dry-circuit testing, do it before higher-energy testing: otherwise the test
can alter the contact film and erase the original condition. Use the exact
connector's method and limits. [R07]

Check [range-dependent semiconductor conduction](instrument-errors.md#record-what-a-component-measurement-actually-applies-and-derives)
on populated boards and [non-damaging connector probing](interconnects.md#verify-harness-coverage-separately)
before inserting a probe into a mating contact.

## Check whether the instrument changed the circuit

For weak pulls, dividers and enable/strap nodes, calculate the meter's input
resistance in parallel with the measured node. A plausible reading can be
the voltage of the loaded circuit. Record instrument range and input
impedance; compare with a less intrusive measurement if material. [R05]

Account for probe capacitance on clocks and fast edges, even when the probe
has a high DC input resistance. Prefer a specified buffered clock output
or suitable low-capacitance probe. If touching the probe changes boot or
communications, preserve that observation and investigate loading. [R06]

Initially verify generator amplitude and DC offset into a safe representative
load, then at the connected DUT within its limits. A 50-ohm load
setting with an actual high-impedance input can produce twice the displayed
voltage. Match the generator's display convention to the load and check the
actual waveform before connecting a sensitive pin. [R09]

## Preserve events that processing can hide

Record acquisition mode, actual sample rate, record length, trigger and
pretrigger interval. Long records/timebases can change sample processing;
averaging and high-resolution modes can hide an isolated glitch. Retain an
appropriate single-event capture and use peak detection when supported to
find narrow events, then resolve them with sufficient time resolution.
Screenshots alone do not preserve every acquired sample. [R10]

Treat a decoded logic frame as conditional on analyzer threshold, hysteresis
and sampling. Compare suspicious transitions with a suitable analog capture
at the receiver. The analyzer's analog channel may have much less bandwidth
than its digital input. Keep an unfiltered capture; lowering the sample rate
or enabling a glitch filter is not evidence that a fault disappeared. [R11]

Save actual channel and threshold settings after enabling extra channels;
some analyzers change available digital/analog sample rates together. Check
the exact model's threshold and voltage ratings, not just the protocol
decoder's selected logic family. [R12]

## Interpret thermal images as surface measurements

Record ambient conditions, emissivity setting, distance and the observed
surface. Shiny metal can reflect another hot object and appear misleadingly
cool or hot. Compare equivalent surfaces and corroborate suspect components
electrically; an uncorrected camera color is not a junction-temperature
measurement. [R08]

For a junction estimate, use the package maker's applicable method and
actual dissipated power. Datasheet theta-JA depends on board/environment;
theta-JC is not a general multiplier for a measured package-top temperature.
Psi-JT can support a case-based estimate under its stated conditions, but
not with an applied heatsink using the same method. Fine thermocouple wire
and attachment matter: the sensor can cool the surface it measures. [R13]

## Measure current without creating the failure

Include meter/shunt burden in the voltage budget. Measure the DUT rail
while measuring current, especially at startup or on a low-voltage rail.
A range change can change the inserted resistance. Do not apply a linear
correction formula to a converter or other nonlinear load. [R16]

Choose a shunt/probe for both steady and peak current, bandwidth and common
mode. For a shunt, account for dissipation, inductance and differential
measurement range. For a suitable clamp probe, degauss/zero with no test
current as its manual directs, select a range that does not clip, and avoid
adding a long loop merely to fit the jaws. AC-only sensing cannot establish
DC current. Deskew voltage/current channels before multiplying waveforms
for instantaneous power or energy. [R17]

## Verify the source and load behavior

Check [off-state impedance, threshold gating and voltage recovery](instrument-errors.md#verify-source-and-load-states-at-the-dut)
when the intended stimulus includes startup, dips or discharge.

Measure the achieved load-current waveform, including near zero volts.
Electronic-load current and slew capability can fall at low terminal voltage;
its programmed setting is not proof of the applied stress. Check the actual
model's operating envelope. A boost supply workaround adds dissipation,
noise and possible reverse bias; use only a reviewed protected fixture. [R21]

Record where the supply senses voltage. Remote sensing compensates lead
drop, but an open sense lead can disturb regulation; verify the instrument's
documented response and wire it with output off. Capture voltage at the DUT
during load steps to distinguish source/cable droop from a board failure. [R22]

Engineering check: a regulated bench source that compensates harness loss
does not represent a deployed source that leaves that loss uncompensated.
Test the intended source impedance and wiring as a separate condition.

## Match uncertainty to the claimed margin

Build a short uncertainty budget for close decisions: instrument/range
specification, probe ratio/offset, shunt tolerance and heating, repeatability,
setup differences and relevant corrections. Combine quantities with an
appropriate measurement model; do not treat every displayed digit as
accuracy. NIST's budget method uses sensitivity coefficients to relate
inputs to the reported result. [R15]

Report the result with units, uncertainty basis and coverage factor where
used. A bare ± number without its meaning is incomplete. [R14]

Engineering decision rule: if uncertainty overlaps a release limit, mark
the result unresolved until the agreed acceptance rule or a better
measurement resolves it. Do not round it into a pass.

## When ordinary checks cannot localize a fault

If a suitable signature analyzer is available, compare power-off V/I curves
at corresponding nodes of the same revision and assembly variant. Remove
sources, discharge, and choose stimulus voltage/current/frequency within
the connected devices' limits. Parallel parts can dominate a signature;
different manufacturers can produce normal differences. Use mismatches as
localization leads, then isolate and confirm the cause. [R18]

A published solder-bridge case combined signature comparison with visual
confirmation and retest after removal; it also reported unstable signatures
that were not the defect. An unexplained match or mismatch alone is not a
functional acceptance test. [R19]

For crystal-clock uncertainty, characterize startup, frequency and drive
level across the specified supply/temperature envelope. Follow the MCU's
oscillator method rather than treating one boot as margin evidence. ST
AN2867's drive measurement requires a probe no greater than 1 pF and
recommends 0.1 pF for its sensitive LSE measurement. Its series-resistance
startup test and safety-factor limits apply to the named STM8/STM32
oscillators; do not transfer their numbers to a different MCU. [R20]

Check that diagnostic timing does not derive from the suspect clock. Record
the reference's accuracy, resolution and acquisition validity; reject reset
or overflow results. Preserve startup and permitted drive-state transitions.
Where reciprocal substitutions are justified, compare the full symptom on
both boards and control rework/temperature effects. A passing replacement
alone does not establish whether the part or circuit caused the failure. [C32]

Sources: [R01–R22](../../../sources/testing/measurement-and-method.md).
Clock diagnostic example: [practitioner sources](../../../sources/testing/practitioner-failures.md), C32.

# Environment and intermittent faults

Use after basic [power and interface checks](power-and-interfaces.md), with
[measurement controls](measurement.md) and [persistent test records](evidence-and-release.md).
The sequence below is engineering synthesis. Source IDs support the adjacent
methods; they do not select a product standard, stress profile or acceptance
limit. Keep qualification, production screening and diagnostic experiments
separate.

## Define the represented system

Record enclosure, mounting, harness routing/length, attached hosts, loads,
firmware and operating modes. Define observable performance during the
stimulus and recovery, including disabled outputs and communication loss.
Select requirements, editions, levels, sample plan and stop conditions
before applied immunity or environmental stress. IEC 61000-4-2:2025 is a
basic system-ESD method; it does not choose tests/severity for a particular
product. Its public abstract is not a complete procedure. [E01]

Keep component HBM/CDM ratings, handling protection and system immunity as
separate evidence; their voltage numbers are not interchangeable. [E02]

## Capture normal-use intermittents first

Freeze the failing configuration before reseating or resetting. Preserve
reset/clock/peripheral error causes before initialization clears them.
Reproduce the same symptom and recovery with the same firmware, grounding
and surroundings before comparing fixes. MCU register names and remedies
come from the exact device. [E03]

- Trigger on an appropriate rail excursion, reset, runt pulse or missing
  heartbeat; retain pretrigger cause and posttrigger recovery. Use segmented
  acquisitions for sparse events at adequate sample rate. Save waveforms
  and timestamps; characterize trigger sensitivity and rearm gaps with a
  safe known event. No trigger means no detected event within that coverage. [E06]
- Capture rail/reset, external output-enable and motor-command/current
  markers together where safe. Time-correlated near-field or cable-current
  measurements and a gated FFT can locate noise associated with a failure.
  Compare successful events and change one suspected coupling variable;
  correlation alone does not establish the cause. [E05]

## Separate emissions debugging from immunity

Fix near-field probe position and harness geometry for relative before/after
comparisons. Save operating mode and product-off ambient traces. A smaller
local spectrum does not prove lower final-system emissions. A representative
prescan needs the selected method's transducers, corrections, detector and
setup; ambient subtraction can miss changing external signals. Use rated
input protection for conducted measurements. Neither a near-field scan nor
an emissions result demonstrates immunity. [E04]

For planned immunity tests, exercise the required modes with representative
loads and harness. Monitor actual external PWM/analog outputs against
functional limits, not only a communications heartbeat. Agree a monitoring
path that tolerates the applied disturbance and preserves required
bandwidth; optical links can avoid conductive measurement paths. Save
violations with stimulus identity. Validate missing-output detection
separately: an edge-triggered mask check can stop acquiring when the output
vanishes. Distinguish monitor upset from DUT upset; retain DUT recovery as
an event. [E13]

## Distinguish thermal cycling from soak

Choose limits, ramps, plateaus and cycles from requirements and the target
failure mechanism, within the approved test envelope. Monitor functionality
through transitions, perform defined checks at extremes, and verify
permitted hot/cold starts. Control dew point/condensation and define responses
to chamber or monitoring failure. A steady soak does not exercise this
thermal history. [E07]

Log specimen temperatures and stabilization evidence as well as chamber
setpoint; chamber-air rate does not prove the PCB experienced that rate. [E08]
For interconnect fatigue investigations, observe representative continuity
or function during cycling, preserving intermittent opens rather than only
a room-temperature final pass. Package-specific daisy-chain results do not
establish another assembly's lifetime. [E09]

## Evaluate moisture and process residues when relevant

Use a controlled biased-humidity/SIR investigation when service moisture,
residue, coating or sensitive nodes justify it. Match process chemistry and
geometry; monitor leakage over time and preserve excursions/images.
Higher temperature can volatilize some residues and hide the intended
mechanism. Do not infer suitability from “no-clean” or choose a universal
humidity/temperature recipe. [E10]

Use the governing method's controls to separate incoming-board, chamber,
fixture and assembly-process effects. Validate measurement isolation and
stability; retain sample/channel mapping and environmental history.
Distinguish specially handled material-qualification coupons from normal
production-process handling. Maintain chamber connectors and prevent
unintended condensation. [E11]

## Preserve handling and mechanical evidence

Handle sensitive assemblies in a suitable verified protected area, including
receiving, inspection, test and repair. Check personnel/workstation bonding
and appropriate tools/fixtures. Grounding cannot discharge an insulator;
packaging outside protected areas also needs discharge shielding, beyond
low charging/dissipation. Preserve packaging and handling history. These
controls do not establish final-product immunity. [E12]

When service vibration, transport or handling is relevant, use an approved
mechanical fixture/profile with representative mounting and cable support.
Monitor live discontinuities as well as pre/post contact resistance. Define
the significant interruption and validate the detector/sample combination
with a safe simulated event. An occurrence detector need not measure event
duration; a beep, reseat or hand-bent board is not equivalent evidence. [E14]

Sources: [E01–E14 environment and intermittent-fault methods](../../../sources/testing/environment-and-intermittents.md).

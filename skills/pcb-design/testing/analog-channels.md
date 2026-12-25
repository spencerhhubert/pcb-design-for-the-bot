# Analog channels and thresholds

Apply only if an ADC, analog threshold, sensor input or current-sense channel
is fitted. Establish that from the actual schematic/BOM; this page makes no
claim about any particular board. These procedures are engineering synthesis,
not manufacturer-approved qualification or universal numerical limits.

## Prepare the channel

Use [desk review](desk-review.md) to trace connector, conditioning, physical
MCU pin and firmware channel/scaling. Record transfer function, reference
source, permissible input/common mode, output swing, source impedance,
sampling configuration and requirements. Use [measurement controls](measurement.md)
for grounding, burden, stimulus accuracy and uncertainty before connection.
Do not drive an unpowered or out-of-range pin. Inhibit actuators while
challenging readings or thresholds; establish safe fixture energy and stops.

## Exercise the actual path

1. Apply characterized substitutes through the external connector; record
   connector/front-end signal, raw code and application reading. Injection
   after conditioning bypasses it. A simulated sensor's electrical response
   does not establish its physical/environmental behavior; test the real
   sensor separately where required. [A03, A06]

2. Preserve raw results and fitted-part identity before calibration. Use two
   separated permitted linear-region inputs, then independent intermediate
   and threshold-adjacent validation points. Check headroom. Compare unexpected
   coefficients against the BOM/error budget: correction does not establish
   correct parts or exclude saturation. Independent validation/coefficient
   rejection are synthesis; no universal spacing or error limit. [A02, A03]

3. Compare repeated sampling with production scan order, large permitted
   channel changes and representative source impedance. Record ADC clock,
   acquisition time and sample order. Resolve changes with time/order; a
   low-impedance calibrator pass does not cover slow sensor settling.
   Previous-channel history depends on ADC architecture. [A01]

4. Record measured reference/input and raw codes rather than assuming nominal
   supply. Identify intentional shared-source cancellation. A stable ratio
   cannot independently verify shared-source absolute voltage. This
   independence check is synthesis. [A05, A06]

5. For current sensing, use independently known safe currents in the linear
   region; measure shunt differential voltage, amplifier output and ADC result
   where accessible. Check offset/gain, common mode and output loading.
   Injection at amplifier output bypasses shunt/amplifier; mark that limited
   coverage. No high-current source example prescribes a controller fixture. [A04]

## Define an honest pass

For an analog decision, step or sweep permitted inputs through both directions
and compare transition/recovery against its actual threshold, hysteresis and
timing requirements. Observe the external controlled output with a safe load
or inhibit fixture, not only a software status bit. This is a functional
coverage rule, not a precision-comparator characterization recipe.

Retain stimulus measurements, raw and corrected readings, coefficient/version,
settling interval, stimulus order and uncertainty in [the evidence record](evidence-and-release.md).
A test at calibration inputs alone does not validate intervening response.
Stop on clipping, unexpected channel coupling, unsafe output or an unresolved
margin. Mark bypassed stages and physical-sensor behavior untested.

Sources: [A01–A06 original sections](../../../sources/testing/analog-channels.md).

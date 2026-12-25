# Power components under actual operating conditions

Use with [power and interfaces](power-and-interfaces.md). First establish
the exact component, required operating envelope and instrument validity.
The methods below do not authorize destructive stress or substitute a
similar part's limits for the fitted part.

## Measure the component in the condition being claimed

For capacitance/impedance, record frequency, actual AC voltage at the DUT,
DC bias, temperature and relevant thermal history. A low-impedance capacitor
can reduce the delivered AC amplitude below the programmed value. Check
the instrument's level-control behavior before diagnosing a bad part.
In-circuit parallel paths can invalidate the interpretation. [D04]
Also record the [equivalent-circuit model](instrument-errors.md#record-what-a-component-measurement-actually-applies-and-derives).

Use the bias fixture's own calibration sequence and verify actual DUT bias.
In the documented Bode 100/J2130A setup, changing bias requires recalibration
and a DC-conductive DUT can drop voltage in the injection path. Class II
ceramic capacitance also depends on aging and deaging history; an isolated
measurement does not establish regulator stability or lifetime. [D01]

For electrolytics, match each parameter to its specified frequency,
temperature and conditioning. Capacitance, ESR and leakage may use different
conditions. An endurance specification may assess parts after temperature
restoration. Compare a suitable isolated baseline; do not turn an in-circuit
ESR reading or one catalog family's endurance limits into remaining life.
Use a rated fixture for any leakage or conditioning operation. [D12]

## Separate saturation, ripple and thermal limits

Capture inductor current and voltage within the reviewed operating envelope.
Increasing current slope under comparable applied voltage can indicate
falling inductance; account for probe error and circuit dynamics first.
Compare the actual peak and RMS current with the part's definitions:
saturation ratings use different inductance-drop criteria, and RMS ratings
do not automatically cover waveform-dependent core loss. Stop at the
predetermined current or temperature limit. [D02]

Record regulator mode and load history. Capture both switching cycles and
the slower burst envelope through increasing and decreasing load. Burst,
pulse-skipping and forced-continuous modes can have different ripple and
transient behavior; a full-load capture does not characterize idle operation.
Use the fitted regulator's mode definitions, not another evaluation board's
thresholds. [D05]

Zoom into the beginning of startup as well as the complete ramp. Minimum
on-time and early pulse skipping can produce a nonmonotonic low-voltage
region hidden by a full-scale trace. Correlate enable, rail and switching
behavior with actual downstream reset/voltage requirements. Pulse skipping
alone is not a failure. [D13]

## Check the whole output network and off-state

Include the actual capacitor network and its temperature-dependent ESR.
For some regulators, a small low-ESR bypass in parallel with a larger
capacitor can move the network outside the stable region. Compare the
fitted part's requirements and capture the relevant corners. Oscillation
or a ringing load step does not by itself quantify phase margin. [D03]

Distinguish disable with valid input/bias from loss of that input. Quick
output discharge or reverse blocking can depend on enable and supply state;
a discharge path can continuously load another source on a shared rail.
Capture voltage and current through the complete decay and recovery, using
the downstream reset threshold and dwell requirement. Do not infer a reset
from an enable command or a brief dip. [D08]

Some active-discharge circuits have a slow residual-voltage tail or different
behavior when the input is driven to ground. Treat that as a separate state
from leaving an input disconnected. Test the allowed load/capacitance states
and preserve the whole decay; an initial steep fall is not proof of complete
power-down. The cited LT3063 behavior is device-specific. [D11]

## Resolve switching and protection events

For suspected false turn-on, capture gate-to-local-source voltage, drain
voltage and current with suitable common-mode rejection and compensated
channel delay. A gate bump or current spike alone is inconclusive: displacement
current and diode recovery can contribute. Probe insertion inductance can
alter the event. Double-pulse work needs its own bounded fixture and plan. [D06]

Test allowed power-order states that expose a switch while its gate driver
is unpowered, separately from normal driven-off switching. Preserve driver
bias and gate measurements through the transition. The unpowered pull-down
path and temperature-dependent device behavior can differ from normal
operation; derive limits from the actual devices. [D07]

Separate startup into a fault, an overload with blanking, and a fault applied
after operation. Establish which protection mode/variant is fitted; capture
input voltage, current, status and retry behavior against an energy and time
limit. Source current limiting makes the test inconclusive only when it
prevents the required overload or valid input condition. Record the actual
stimulus instead of assuming the load setting produced it. [D09]

Verify a suspect electronic load or current jig independently before blaming
the supply. Compare its actual dynamic current with the commanded waveform,
and check gate/control instability and probe-loop pickup. A published hobby
case supports these competing hypotheses, not an approved jig construction
or universal repair. [D10]

Sources: [power-component originals](../../../sources/testing/power-components.md), D01–D13.

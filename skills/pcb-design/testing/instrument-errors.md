# Instrument errors that imitate board faults

Use after the basic [measurement setup](measurement.md). Select the actual
instrument, range, connection and timing before judging a small margin.
These procedures are engineering synthesis; the sources describe particular
instrument behavior and error mechanisms.

## Challenge differential-probe rejection

Check common-mode rating and CMRR at the edge frequencies, not just DC or
the switching repetition rate. With power off, connect both rated probe
inputs to the node carrying the actual common-mode transient; within the
reviewed test envelope, observe the residual response. A quiet-ground test
does not reproduce that challenge. Preserve that capture alongside the real
measurement. It is not a correction waveform to subtract, and this setup
misses degradation from unequal source impedances. A differential probe can
produce a plausible false pulse without violating its nominal voltage range.
Use the exact probe manual and preserve matched input paths. [N01]

## Match meter aperture to the claim

Record NPLC/aperture, trigger delay, range and autozero settings with actual
sample timing. Integer-cycle integration can reject line-frequency noise;
long averaging can hide the transient under investigation. A fast host query
does not make the analog aperture shorter. For a transient limit, use a
suitable acquisition and verify its trigger/dead-time coverage separately.
After range/function changes or disabling autozero, include the manual's
settling and accuracy consequences. Characterize the actual sequence rather
than treating rated readings-per-second as guaranteed per-step timing. [N02]

## Separate tiny DUT leakage from the fixture

Characterize the empty fixture and connected DUT under the same permitted
bias, humidity and timing. Secure low-noise cables; movement, stressed
insulators and contamination can generate current. Use the instrument's
documented guard connection, whose potential follows the sensitive node;
a guard is not an arbitrary earth connection. Preserve the initial condition
before cleaning. Record settling after bias/connection changes: cable and
DUT capacitance can make high-resistance readings take far longer than the
display update. A stable-looking number before settling is insufficient. [N03]

## Keep fixture correction attached to its reference plane

Record the calibration plane, fixture/cable identity and enabled corrections.
Use the exact instrument's open/short/load and electrical-length sequence,
then check a suitable independent reference through the assembled path.
In the E5061B example, length correction precedes open/short compensation;
port extension does not correct loss and can remain active when fixture
compensation is off. Do not assume a correction applies to every displayed
measurement type. [N04]

## Specify which RMS quantity the meter reports

Distinguish AC-only, DC and total AC+DC RMS for the claim being made. An
AC-coupled true-RMS reading excludes DC; an average-responding meter's
sine-wave scaling can be wrong for pulses. Check actual waveform peaks,
crest factor, range and frequency content against the instrument's limits.
Low duty cycle can demand both peak headroom and small-signal resolution.
The label true RMS does not remove bandwidth or overload limits. [N05]

## Make spectral comparisons use compatible scaling

Preserve sample rate, record length, window, equivalent noise bandwidth,
units and averaging. A lower per-bin noise floor after a longer FFT does
not establish lower integrated noise. Distinguish tone amplitude from
spectral density; integrate power density over the declared band before
taking its square root. Average power estimates before converting to
amplitude, with stationary data. Validate custom processing with known
signals; do not copy approximate DC/Nyquist-bin treatment blindly. [N06]

For FFTs from meter/SMU samples, verify actual uniform timestamps and missing
readings. The cited analyzer example uses fixed range to retain constant
timing; host query spacing is not proof of sampling cadence. Characterize
the instrument/fixture noise floor in the same range and bandwidth before
attributing a plateau to the DUT. Changing range or acquisition time changes
the measurement as well as its apparent noise. [N07]

## Verify source and load states at the DUT

Record the source's output-off mode and measure terminal voltage/current
and decay. Output disable can leave a discharge path or residual voltage;
High-Z does not establish physical disconnection. Match the connection to
the intended partial-power/backfeed condition before judging the DUT. [N08]

After approved discharge and source isolation, recheck voltage over a justified
interval. Dielectric absorption can restore voltage after the discharge path
is removed. Preserve charge/discharge history and distinguish this recovery
from hidden supplies before assigning a cause. One near-zero reading does
not establish a persistently discharged node. [N13]

Record the electronic load's input-enable threshold and latch behavior.
Capture actual current throughout startup, dips and recovery. A load may
automatically disconnect below its threshold, creating an apparently clean
recovery; remaining enabled near zero does not establish sink capability.
Select behavior from the required stimulus and exact load manual. [N10]

Preserve cable geometry, local voltage/current, load mode and loop response.
Load-loop interaction can create oscillation. Slower response is not a
universal cure, particularly in CV mode. If a bounded fixture change quiets
the trace, verify that the required load amplitude and slew still occur
before accepting the result. [N11]

## Check current-probe pulse limits and history

For transformer probes, check pulse width/ampere-seconds, low-frequency
droop, frequency-dependent RMS limits and termination as well as peak
current. A falling pulse can be probe response. Corroborate with a suitable
independent path; these AC probes cannot establish DC current. [N09]

After an overload or strong magnetic exposure, follow the exact probe's
degauss/autobalance procedure and recheck a reference before trusting later
measurements. Retained magnetization can shift readings after the original
event; do not attribute that baseline shift to DUT drift without checking
the instrument. [N12]

## Record what a component measurement actually applies and derives

For resistance on a populated board, record meter/function/range, polarity,
test current and voltage/compliance. The stimulus can activate semiconductor
paths differently by range. Compare only permitted stimulus conditions; a
changed reading need not mean a changed resistor or intermittent short.
Do not transfer one meter's silicon-junction advice to other devices. [N14]

Record frequency and the LCR meter's series/parallel model, including Cs/Cp
or Ls/Lp identity; retain impedance and phase where available. Match the model
to the component specification and question before grading. Changing the
equivalent model changes derived values without changing the physical part;
switching models merely to obtain a pass is invalid. [N15]

Sources: [instrument-error originals](../../../sources/testing/instrument-errors.md), N01–N15.

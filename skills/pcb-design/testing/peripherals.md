# Physical inputs and outputs

Apply only to fitted peripherals. Trace the connector, conditioning, pin,
peripheral routing and application behavior before testing. Use the
[measurement setup](measurement.md) and [power-state limits](power-and-interfaces.md).
Inhibit unintended motion and use safe representative loads. Define allowed
stimulus, expected count/state, timing and physical response from exact
parts and application requirements. These methods are engineering synthesis.

## Observe inputs before and after conditioning

Capture real switch voltage, conditioned input and accepted application
events during repeated representative presses and releases. Include the
shortest legitimate actions. Compare event count and acceptance/release
latency with requirements. Use bounded synthetic waveforms separately.
Microcontroller logs can miss transitions, and analog threshold crossings
can create apparent bounce. No universal debounce interval follows from
another switch population. [B01]

For Hall inputs, establish latch/switch type and magnetic polarity. Exercise
the intended magnet trajectory, then test the downstream path with a
permitted electrical substitute. Check loaded levels, edge timing and startup
against exact sensor limits. A latch may require opposite polarity to release;
magnet removal is insufficient. A released open-drain line and disconnected
wire can both read high without supervision. [B03]

For optical inputs, record receiver level, conditioned logic and application
event for required target positions/speeds, blocked/open extremes and
relevant ambient, alignment and contamination conditions. Compare state
margins and timing with exact sensor/receiver requirements. Electrical
injection bypasses optical coupling. A clean-target room-light pass does
not establish field margin; avoid historical generic derating recipes. [B09]

## Separate pulse delivery, acquisition and accounting

Inject independently counted permitted pulses through the connector. Observe
the conditioned pin and recorded counts/timestamps while varying high/low
width, gaps, rate and phase relative to the MCU clock across requirements.
Use production filter/prescaler settings and representative interrupt/DMA
load. Check missed/extra counts and latency; configurable input filters can
reject valid narrow pulses. The stimulus reference must be independent of
the measured timer. [B05]

For quadrature, apply known legal A/B sequences in both directions and
through reversals; compare signed counts with the selected resolution.
Check index routing/qualification, rollover and supported rates separately;
do not assume the timer consumes index automatically. Observe
both phases/index at receiver pins, then independently verify known real
movement. Final position alone can hide compensating extra/lost counts.
Define required handling of illegal transitions from the actual device. [B06]

Repeat verified sequences under representative communications, logging,
display activity and permitted critical sections. Compare input acquisition,
decoder count and application report separately, including recovery after
bursts. Software decoding can lose transitions during interrupt blocking or
slow polling even with clean pins; a hardware counter can continue counting.
Check overflow/capture service separately. An isolated maximum count rate does not qualify
the complete application or bound its worst blocking interval. [B11]

Prove connector-to-pad-to-mux-to-peripheral-to-software routing with a known
sequence and observed peripheral result. Preserve runtime channel/pin-mux
configuration after initialization and supported mode changes. A firsthand
STM32 case had changing GPIO input bits and valid waveforms but no timer
count until alternate-function routing was corrected. Blinky and raw input
readback do not establish peripheral connectivity. [B12]

## Verify delivered outputs and external action

Command relevant states under representative safe loading; capture the MCU
pin, final connector/load voltage or current, and intended action. Where
supported, distinguish input-buffer readback from the output latch. An
internal loopback may bypass pad, driver, connector and load; even pin
readback only tests a digital threshold. Compare loaded levels and edge
timing with exact output/load requirements. [B04]

For LEDs, record actual drive current/voltage and emitted light together,
including each channel/color and supported dimming states. Timing/PWM claims
need an optical detector with adequate response. Quantitative optical limits
require controlled calibration, spectrum, geometry and ambient light.
Electrical current or a clear fault bit does not establish delivery through
a light pipe; generic photodiode current does not directly establish lumens. [B07]

For fans, observe connector supply/control, tach waveform and independently
verified rotation through supported start/run/stop commands. Use the exact
fan's pull-up/current limits, pulse conversion and low-duty behavior. A
stopped rotor can leave tach high or low; test missing-edge timeout using
a safe fixture. Tach indicates rotation, not unobstructed airflow, and zero
PWM need not mean stopped for every model. [B02]

For STEP/DIR, capture signals at the receiving driver through first/last
pulses, direction changes, enable/reset/sleep transitions and maximum
supported rate. Check high/low duration, setup/hold and wakeup against that
part's tables. Independently count pulses and observe bounded actual travel.
Record microstep configuration. Average frequency, accepted indexer steps
and shaft position are different evidence; no deliberate stall is required. [B08]

For electromechanical relays, capture coil command/voltage/current and actual
contact/load transition with fitted suppression and a safe representative
load. Compare operate/release delay, bounce and final state with requirements
at relevant power/temperature corners. Suppression changes release dynamics;
GPIO-low does not prove contacts opened. A continuity load does not qualify
rated-load welding or life, and no universal clamp choice is implied. [B10]

Sources: [peripheral originals](../../../sources/testing/peripherals.md), B01–B12.

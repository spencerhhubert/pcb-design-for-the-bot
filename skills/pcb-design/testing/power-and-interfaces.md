# Power and interfaces

Use these tests after inspection and unpowered checks. A checklist is not a
measurement. Record board revision, fitted parts, source/cable, firmware,
load, ambient temperature, instruments/settings, waveform files and the
limit's document/table. Stop before exceeding a limit; absolute maximum is
a stress limit, not an operating target. Qualify faults on designated samples only. Test sequences and fixtures here
are engineering synthesis; source IDs support adjacent technical facts, not
a manufacturer-approved qualification procedure.

## Prepare limits before energizing

Make a rail table with recommended operating range, absolute maximum,
startup requirements, load envelope and allowed ripple/transients for every
connected part. Include modules, capacitors, connector ratings and gate-source
limits. State uncertainty and margin. Establish supply grounding and current
limit behavior using its manual and a dummy load before connecting the board.
Choose the limit from the isolated load's expected startup and fault energy;
there is no universal first-power current.

Account for stored output-capacitor energy; the current setting does not bound every instantaneous pulse. [P16]

A collapsed voltage does not alone prove a short: inspect inrush, UVLO cycling,
foldback and constant-power loads. [P19]

## Characterize without deliberately applying faults

| Test and prerequisites | Probe/action | Expected observation and limit | Evidence and stop/diagnosis |
|---|---|---|---|
| Input turn-on; verified polarity, detached actuators, documented voltage/current settings | Scope the board input at its local capacitor, differential probe or grounded probe only where the grounding map permits; monitor input current. Capture source enable before attempting connector insertion. | No excursion beyond the rail table; settle into intended operation. Cable inductance and low-ESR capacitance can produce substantial ringing; nominal source voltage is insufficient evidence. | Save peak, ringing and source/cable configuration. Stop on an approaching limit, unexpected heating or repeated restart. Investigate damping and input network before representative hot-plug. [P01] |
| Regulator ripple; stable DC operation | Measure across local output capacitor using a ground spring or a coaxial fixture with appropriate DC blocking and termination; record bandwidth, coupling and probe attenuation. | Compare to regulator and load requirements under the specified measurement bandwidth. | Save waveform/setup photo. Repeat with smaller probe loop before attributing spikes to the board. [P03] |
| Load steps; rated electronic load or switched resistor, adequate load/probe bandwidth and safe dissipation | Observe actual current and voltage at both regulator and load; start inside known load range, vary slew/duration to represent use. | Peak/dip/recovery remain within load operating limits; check both load application and removal. | Save current and voltage together. Stop on growing oscillation, reset or boundary approach; separate cable drop from converter response. [P02] |

## Power-state and interface matrix

Disconnect expensive hosts before evaluating an unknown power path. Use a
breakout/fixture with controlled sources and current measurement. For every
supported combination of main input, USB, host, programmer, peripheral power
and isolation-side supplies: record steady state, each turn-on/off order,
reset, brownout and recovery. Do not drive an unpowered pin until its exact
datasheet permits that state and defines the voltage/current limit. [P10]

| Test and prerequisites | Probe/action | Expected observation and limit | Evidence and stop/diagnosis |
|---|---|---|---|
| USB and alternate-power paths; schematic traced including module diodes | First leave the upstream USB host disconnected; measure VBUS/VSYS and current into disabled supplies using a suitable fixture. Then test permitted simultaneous-source states. | Intended source selection; no prohibited upstream energization. For Pico, follow its §4.5 power-ORing circuit, not assumptions from pin names. | Save source-state table and rail/current traces. Stop on backfeed beyond specified leakage or absent reverse-current rating. [P09] |
| Logic levels and power-off leakage; exact transmitter/receiver tables available | Scope receiver pins under actual cable/load and permitted partial-power states; measure disabled rail/interface current. | Loaded levels meet VIH/VIL; overshoot/injection obey ratings. Ioff at VCC=0 does not establish ramp/brownout behavior or hot-plug permission. | Save extrema, edges and state. Stop on rail/injection limits; inspect clamp paths and translator direction. [P10] |
| Isolated UART; map every supply return, shield, USB and instrument common | Unpowered, check intended separation with a DMM in both polarities. Exercise only specified supply/input combinations and verify their outputs/traffic; see [partial-power diagnostics](isolation.md). Use differential or separately isolated inputs across domains. | No unintended DC bridge; outputs match the exact variant's specified states and system requirements. An undefined IC state supplies no safe-output guarantee. A DMM open reading does not prove dielectric withstand. | Record ground map, cable states and outputs. Stop if test equipment bridges domains; never remove scope protective earth. [P11, P14] |
| Half-duplex bus; one slave connected, outputs disabled until configured | Scope master TX, shared line and direction enable, then add nodes. Measure any series-resistor differential voltage to infer contention current. | Valid idle, single driver or documented resistor-combined signaling, clean turnaround and correct addressed response. Limits come from pin ratings/timing and actual pull-up load. | Save decoded frame plus analog trace; stop on unexplained intermediate voltage, excessive contention current or overheating. FEETECH documents half-duplex TTL; exact model/protocol still controls. [P13] |

Two grounded scope channels with A-minus-B math remain grounded;
subtraction does not provide isolation. [P14]

TMC2209 §4.3 specifies a 1 kΩ TX connection and four readable addresses/channel;
use selection or separate channels for more. With multiple nodes set
SENDDELAY ≥ 2 (register value); output releases four bit times after the final
stop bit. Verify CRC-valid addressed reads and IFCNT write increments, not echo. [P08]

## Load, startup and regeneration

- Check exact regulator input range, allowed output capacitance, minimum
  load, temperature derating and reverse-output-current rule before testing.
  A converter's nominal output current does not establish actuator startup
  capability. RECOM's R-78B-1.5 series explicitly specifies capacitive-load
  conditions and reverse-current diode protection. [P12]
- Use the exact MLCC part's bias/temperature curve in capacitance calculations;
  an unpowered capacitance reading is insufficient. Recheck stability after
  substitutions. [P07]
- Establish whether the supply can sink returned energy. Compute the worst
  retained energy and where it goes, including disconnected source and
  blocked reverse path. Deriving from `E = ½ C V²`, an ideal constant-capacitance estimate,
  assuming all returned energy enters that capacitor, is
  `C >= 2 * E_returned / (V_limit² - V_initial²)`, with `V_limit > V_initial`.
  Account for bias-dependent capacitance, tolerance, ESR and other stored
  energy; do not credit uncertain dissipation. This energy
  balance is only a sizing bound, not a waveform or qualification result.
  Then start with bounded motion and observe input and actuator rail at
  acceleration, deceleration, disable and commanded stop. Save simultaneous
  rail/current traces; stop before operating limits or unexplained source
  OVP trips. Do not hand-spin or disconnect a powered motor as an improvised
  test. [P17]
- TMC2209 §3.1 bounds VS slope below 1 V/µs and warns of returned energy.
  §20's internal-regulator mode operates at 5.5–29 V; §19's 32 V inductive
  absolute maximum is not an operating target. Other regulator modes and
  carrier parts need their own limits. [P08]
- Capture startup with discharged and permitted prebiased outputs,
  including interrupted input and quick restart. Proceed with prebias only
  if the converter permits it, including VIN-present requirements. Expected
  ramp and recovery must meet its startup and load-rail limits; save VIN,
  VOUT, enable, reset and reverse current where relevant. Stop on an output
  being dragged down or unintended cross-supply current. [P18]

## Reset, boot and bus startup

| Test and prerequisites | Method | Expected/limit | Evidence and stop/diagnosis |
|---|---|---|---|
| Reset/strap behavior; motors mechanically safe and enables inhibited, selected MCU/flash reset requirements tabulated | Capture rails, reset, boot straps and driver-enable from before power to firmware initialization; exercise permitted slow/fast ramps, short interruption and external reset. Probe straps without changing their bias materially. | Reset release and strap sample levels meet actual device timing/thresholds; outputs remain in the intended safe state through startup and reset. Pico RUN and flash boot strap have distinct roles. | Save successful and failing startup traces plus reset-cause logs. Stop on unintended enable or motion, bootloader entry, reset chatter or violated pin limits. [P22] |
| Isolator loss of data/input-side supply; exact fail-safe variant known | With output side validly powered, stop frames, hold permitted static input states, then remove input-side power under its specified conditions. Capture output and receiving firmware state. | Electrical default matches datasheet; application detects missing/stale data within its defined timeout. Default high/low alone cannot establish communication health. | Save no-data duration, output waveform and timeout response; stop on an unintended enable. [P11] |
| PIO half-duplex turnaround; single peripheral, safe currents and pin ownership reviewed | Capture first/last frame bits and release/response interval through boot, reset, packet timeout and controlled FIFO/DMA starvation. Correlate firmware direction control with shared-line voltage. | Master releases or uses its documented resistor-combined state before reply; baud, stop-bit and reply timing meet the actual protocol. Do not assume state-machine disable means pin release. | Save boundary traces and protocol errors. Stop on excessive contention or a held line preventing a valid reply. Pico SDK pin-direction initialization helpers require a disabled state machine; review runtime turnaround separately. [P23] |

On RP2040, PIO retains a pin level/direction when no state machine writes
it. Verify the actual output enable, not just whether the state machine is
running. Log reset cause; a quick power interruption need not recreate a
fully discharged power-on condition. Supply-monitor thresholds are not safe
operating voltages. [P25]

## Combined actuator demand and regulator stability

After one actuator works within its rated envelope, test the simultaneous
conditions the product permits, including starts, changes of direction,
deceleration and hold. Use bounded mechanical loads and the installed
harness length/gauge/connectors. Record current on shared and branch rails,
voltage at the farthest actuator, logic rail/reset and connector/regulator
temperature. Expected peaks, duty cycle, thermal limits and reset behavior
come from the requirement and exact hardware. Stop before their limits,
unintended movement or unstable rail behavior. A single unloaded motor pass
does not cover shared-source demand or harness drop; a deliberate blocked
shaft is a separate fault test. Build this envelope from branch current
budgets and simultaneous-use requirements; the rail sum is a system
calculation, not a servo no-load-current specification.

FEETECH separately lists idle, running and stall currents, illustrating why the distinction
matters. [P13]

A clean load transient at one operating point does not measure loop phase
or gain margin. When margin is required, follow the converter maker's
frequency-response injection procedure; maintain the DC feedback path,
use a small perturbation that avoids nonlinear clipping, and characterize
relevant input/load/capacitor/temperature corners. Record injection point,
amplitude, load/mode and gain/phase plots against justified margin targets.
Do not cut a module's feedback network without a supported method. Stop
if the fixture changes the DC output or causes unsafe oscillation. [P21]

Keep large-signal transient tests as well: Bode measurement describes the
linearized operating point and does not replace startup, load rejection,
mode-transition or current-limit recovery tests. Do not infer a universal
phase margin from a fixed number of visible ringing cycles. [P24]

## Protection review before fault tests

Perform this paper check before deliberately challenging protection. List
normal maximum source voltage, surge source impedance/waveform, tolerances,
temperature, protected-node operating/absolute limits and parasitic overshoot.

- TVS part names describe neither a guaranteed clamp voltage nor a continuous
  power rating. Compare specified VCL at the relevant pulse current with
  protected ratings, including wiring overshoot and temperature. For example,
  ST's SMBJ26A table specifies 26 V standoff but 42.1 V clamp at 14.9 A for a
  10/1000 µs pulse. Check pulse shape, initial temperature and sustained
  fault until disconnection; pulse wattage does not cover continuous
  overvoltage. Do not transfer this to another maker unchecked. [P04]
- Trace the P-FET body diode and gate clamp. Verify VGS, VDS and dissipation
  through startup and input removal. Reverse-polarity protection does not
  establish reverse-current blocking. [P06]
- For a series MOSFET, capture or calculate VDS, ID and duration together;
  compare the trajectory with the temperature-derated SOA for the actual
  device and repetition rate. A current rating or `I²R` calculation covers
  fully-on conduction, not linear startup/fault stress. [P05]
- Coordinate fuse voltage/interrupt ratings and time-current behavior with
  available fault current. Integrate measured `I²t = ∫ i(t)² dt` for normal
  pulses and apply the exact fuse's cycle/temperature guidance. Do not treat
  nominal melting I²t as total clearing. [P15]
- Compare actual fuse clearing stress, peak current and arc voltage with
  downstream limits. A fuse may contain damage without saving semiconductor
  function. Establish DC interruption capability at the applied voltage,
  fault-current range and applicable circuit L/R; an AC rating alone is
  insufficient. For restricted breaking ranges, check minimum as well as
  maximum interrupt current. Use the exact fuse's data, not industrial
  high-speed-fuse conversion curves on an unrelated PCB fuse. [P20]

## Deliberate faults and qualification

These require a separate written test envelope: designated samples,
prospective source energy/current, fixture ratings, remote cutoff, duration,
expected protective response, stop criteria and post-test inspection. No
limits or unknown energy path means do not run. Keep attached hosts and
unrelated loads out of the fixture.

| Fault and prerequisites | Method | Expected/limit | Evidence and stop/diagnosis |
|---|---|---|---|
| Reverse input; body diode/TVS paths and negative ratings reviewed | Start with a bounded, current-limited source and defined duration; observe input/protected rail, VGS and current. Increase only within the written envelope. | Downstream negative voltage, leakage and device stress stay within plan. | Save traces and temperature; stop at threshold. A low-energy pass proves only that condition. [P06] |
| Output overload/short; converter's fault mode and fixture SOA known | Ramp electronic load first, then use a rated switched short fixture if required; capture current, rail, protection status and recovery. | Specified current limiting/hiccup/latch-off; neighboring rails remain within requirements. | Record trip/retry duration and peak energy, including capacitor discharge. Stop if protection fails to act by its deadline. Supply output capacitors can exceed a programmed current limit briefly. [P16, P19] |
| Fuse clearing; fault source and interrupt capability established | Qualified fixture reproduces declared prospective current and wiring; record current until interruption. | Clearing time/let-through remain within coordinated limits; intended fuse clears safely. | A supply held in CC that never opens a fuse is not a successful clearing test. Retain failed parts and compare pre/post measurements. [P15] |
| Surge/ESD/withstand | Use specified generator, coupling network, product-standard setup and qualified operator/lab. | Test level and acceptance criteria from the applicable requirement. | A bench-supply voltage increase is not a surge test, and continuity is not a withstand test. Do not infer compliance from TVS/isolator component ratings. |

After every intentional fault, isolate and discharge, inspect, repeat rail
resistance/leakage and the normal functional test, and label samples. Record
any parametric drift even when functionality returns.

Sources: [power and interfaces research](../../../sources/testing/power-and-interfaces.md)

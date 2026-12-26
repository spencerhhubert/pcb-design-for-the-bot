# Power entry, protection and regulators

Reverse polarity, fuses, TVS and ESD parts, hot-plug overshoot, inrush,
back-feeding between supplies, and the regulator choices that kill boards.
Read when drawing the power input, any connector that leaves the board, and
every regulator. Placement of these parts is layout
([../layout/emc-esd.md](../layout/emc-esd.md),
[../layout/power-distribution.md](../layout/power-distribution.md)).

## First write down what the input will see

For each power input and connector: nominal voltage and its range, the
highest transient (load dump, hot plug, an inductive load switching), whether
it can be plugged in backwards or into the wrong supply, whether people touch
it (ESD), cable length, and what is connected downstream. Every choice below
follows from that list. Put it on the schematic as a note.

## Reverse polarity

- **Series Schottky diode:** simplest; costs its forward drop (0.3 to 0.5 V)
  and dissipates Vf x I. Fine below about 1 A when the drop is affordable.
- **P-MOSFET in the high side:** the FET's body diode points in the direction
  of normal current (drain toward the input, source toward the load), gate
  pulled to ground through a resistor. Reversed input leaves the gate off and
  the body diode blocking (TI SLVA139). Loss is RDS(on) x I^2. If the input
  can exceed the FET's VGS maximum, add a zener (gate to source, about 10 to
  12 V) and a series gate resistor.
- **N-MOSFET in the ground return:** cheaper FETs, but board ground is no
  longer the input's negative. Avoid it when any other connector (USB, a
  sensor cable, a programmer) also references ground.
- **Ideal-diode controllers** (LM74610, LM74700, LTC4359 classes) for high
  current or automotive inputs; they also block reverse current.
- A P-FET protector conducts both ways once on: it is polarity protection,
  not an OR-ing diode.
- Label power connectors with polarity and voltage on the silkscreen, and use
  keyed connectors that cannot mate reversed.

## Fuses

- Fuse first, at the input, before protection and regulators.
- Size from the normal current with temperature derating (a PTC's hold
  current at 70 degC can be only 50 to 60 % of its 25 degC rating; use the
  manufacturer's derating curve), the circuit's maximum voltage, and the
  available fault current.
- Slow-blow (time-delay) types for loads with inrush: motors, servos, big
  capacitor banks.
- PTCs reset but trip slowly, have higher resistance, leak after tripping and
  drift. A fuse followed by a reverse-biased diode across the input makes a
  crowbar: reversed polarity blows the fuse instead of the board.
- Current-limit every power output that leaves the board (USB host ports,
  sensor power on a connector) with a load switch, eFuse or PTC, so a shorted
  cable takes out a fuse, not the board. On a port whose voltage the user picks
  (3.3 or 5 V by jumper), protect both legs and print the default.
- **A fuse may never see its fault current.** A supply that limits at 110 to 160 %
  of its rating holds a short below a generously sized fuse's melting current:
  the wiring heats and nothing blows. Compare the fuse's time-current points
  with the supply's limit; where they do not cross, an eFuse is the protection
  and the fuse only the backstop.
- An eFuse with auto-retry protects the supply, not the uptime: list what
  happens to the MCU or host when it opens, and whether anything can turn the
  board back on.

## TVS on power inputs

- Reverse standoff voltage (Vrwm) at or a little above the highest normal
  input, including charger and tolerance. Choosing a much higher Vrwm to be
  "safe" raises the clamping voltage.
- **The clamping voltage at the expected surge current, not the nominal
  input, sets the minimum absolute-maximum rating of everything behind it.**
  A 12 V input with an SMBJ15A-class TVS can sit near 24 V during a surge:
  the regulator after it needs a 28 to 30 V or higher input rating.
- Unidirectional on DC rails; size the package (SMAJ/SMBJ/SMCJ) for the
  surge energy.
- **No TVS protects 28 to 36 V parts on a 24 V rail.** Clamp over standoff is
  about 1.6 at full pulse current: an SMBJ26A starts at 28.9 to 31.9 V and
  reaches 42 V at 14 A, past a TMC2209 (29 V), a 30 V MOSFET and a 36 V
  regulator. Use higher-rated parts, or an eFuse or overvoltage switch, and fix
  the supply's voltage.
- A TVS across a supply that stays above its breakdown (a 36 V adapter on a
  24 V input) conducts until it burns, and it fails short. If a wrong adapter
  fits the jack, choose the TVS above that adapter's voltage and let an
  overvoltage cutoff do the protecting.
- **Write the tolerances of a cutoff as a window.** Lowest trip and lowest
  re-arm voltage, with chip and resistor tolerance, must both sit above the
  regulator's highest output. A guard that re-arms at 5.11 V worst case stays
  off for good behind a buck that may sit at 5.30 V. The same goes for an
  undervoltage lockout meant to refuse the next adapter size down.

## Hot plug and inrush

- Plugging a live supply through a cable into a board with only ceramic input
  capacitors rings the input LC: overshoot reaches about twice the supply
  voltage (Linear Technology AN88), and about 3 times was measured on 0.9 m
  leads ([../layout/power-distribution.md](../layout/power-distribution.md)). A 24 V adapter can put about 48 V on the
  regulator pin. Add a bulk electrolytic (its ESR damps the ringing) and/or a
  TVS at the input, and choose regulator ratings with margin.
- **Some parts limit how fast their supply may rise.** The TMC2209 asks for
  under 1 V/us on its motor supply; plugging in a live 24 V lead gives several
  V/us in simulation, and over 100 A through the reverse-protection FET's body
  diode for microseconds. A soft-start eFuse solves both. Without one, the
  procedure is to connect first and switch the supply on after, printed on the
  board ([connectors](../parts/connectors.md#live-plugging)).
- Large input capacitance draws inrush that trips supplies and USB hosts and
  welds switch contacts. Use a soft-start load switch, an eFuse, or an NTC.
  USB devices are limited to 10 uF on VBUS at plug-in ([usb.md](usb.md)).
- A load switch feeding several loads needs capacitance before the switch
  too; switching on ten decoupled loads at once browns out the source.

## Several supplies on one board

- Never connect two supplies (USB VBUS and a battery or external 5 V)
  directly. Use a power mux or ideal-diode OR-ing (LM66200, TPS2113 classes),
  Schottky OR-ing, or a charger with power-path management. Never drive
  VBUS back into a USB host.
- Check modules and dev boards you plug in: many feed their 5 V pin straight
  from USB.
- Large output capacitance with little load can hold a regulator's output
  above its input at power-down and push current backwards through it. Read
  the datasheet; add a diode from output to input if it calls for one.

## ESD on connectors

- Select ESD protection for every exposed or cable-carried signal against
  its interface specification and required stress. Normally put the TVS or
  array at the connector, sized for the line: below a few pF for USB 2.0 data
  and other fast lines, working voltage just above the signal swing,
  bidirectional or dedicated parts for lines that swing negative (RS-485 and
  CAN have their own protector families).
- Slow GPIO to a connector: series resistor (22 to 100 ohm) plus ESD diode.
- **Add up ESD diode leakage on high-impedance nodes.** Two diodes in parallel
  on a push-button line leaked up to 1.4 uA at temperature against a controller
  that gives the button 1 uA: it reads as pressed. Use one low-leakage part at
  the connector.
- **Isolation needs its gap measured.** Between two grounds that must stay apart,
  measure the smallest distance on the Gerbers, all layers, pours included: one
  board meant for 1 mm came out at 0.88 mm where a pour rounded a pad.
- **Check multi-channel protector pinouts against the datasheet.** The
  USBLC6-2SC6 has I/O on pins 1, 3, 4, 6, GND on 2 and VBUS on 5; wiring a
  data line to the VBUS pin shorts the rail to ground. Some arrays pass the
  signal through between opposite pins; others only tap the line.
- Placement and a short, low-inductance discharge path determine protection
  ([../layout/emc-esd.md](../layout/emc-esd.md)). Follow the PHY's topology
  relative to coupling capacitors. **GMSL2 with power over coax or line-fault
  use is an exception to connector-side placement:** ADI puts the
  unidirectional TVS on the IC side of the AC capacitor to isolate it from
  cable DC/fault stress; without either, it permits connector-side placement.
  ESD protection does not establish sustained-fault survival. Check device
  ratings and permitted configurations; ADI's illustrated line-fault circuit
  cannot be combined with PoC.

## Inductive and motor loads

- Flyback diodes across relay coils and solenoids; TVS or snubbers across
  motors; a separate servo or motor rail with its own bulk capacitance so
  stall currents do not brown out the logic.
- A clamp across a low-side switched load sits at the full supply in
  reverse for as long as the switch is on. A small Schottky there can heat
  itself into thermal runaway on its own leakage: take the leakage limit at
  temperature (many sheets give one only at 25 degC, up to 1 mA for a 1 A
  SOD-323 part), times the supply, times the package's thetaJA, and
  iterate. Up to about 0.25 A of freewheel current, a silicon switching
  diode cannot run away (BAS316: 30 uA at 25 V with a 150 degC junction);
  above that, a Schottky with a stated hot leakage limit, or a bigger
  package.
- Motor drivers decelerating can pump energy back into the supply; size bulk
  capacitance and a TVS on the motor rail for it. Bench supplies and adapters do
  not absorb it: estimate the energy (half the capacitance times the difference
  of the squared voltages) against the lowest-rated part on the rail. An active
  clamp needs hysteresis ([simulated](../simulation/index.md#run-one)) and a threshold above the supply's highest output;
  without hysteresis it sits half on and heats.
- **Loads that push back into a regulator** (servos turned by hand, motors
  braking) can lift its output: put a series diode after a DC/DC module that
  cannot sink, where its datasheet shows one (it often also raises the allowed
  load capacitance), or use a synchronous buck whose reverse path you have
  checked. Budget servos at stall, and check what the regulator does in
  overload.
- **Lamps and logic that share a supply with motors show it.** A constant-voltage
  LED strip changes its light by about 7 % for 1 % of voltage, so half an ohm of
  cable, plugs and adapter turns each motor start into a flicker. Give lamps a
  current regulator or their own feed from the input connector.

## Regulator traps (schematic level)

- **Fixed versus adjustable variant.** A fixed-output part wants its FB or
  SENSE pin on the output; an adjustable part wants a divider. An external
  divider on a fixed part's FB, or no divider on an adjustable part, sends
  the output toward the input voltage. The suffix is easy to miss (LT1766 is
  adjustable, LT1766-5 is fixed 5 V); the full ordering code goes in the BOM.
- **Feedback divider** from the datasheet's own Vref (0.6, 0.8, 1.0 and 1.25 V
  are all common) with real E96 values; write the calculation on the sheet.
- **Dropout.** The input must exceed the output by the dropout at full
  current and lowest input. AMS1117-class LDOs drop about 1.1 V and draw
  milliamps of quiescent current; they cannot make 3.3 V from a Li-ion cell.
- **LDO dissipation** is (Vin - Vout) x I. 12 V to 3.3 V at 200 mA is 1.7 W:
  a switcher's job.
- **Output capacitor type and ESR** must match the stability requirement.
  Older LDOs need some ESR and can oscillate with only ceramics.
- **Enable pins** never float: tie or drive them.
- **Boost duty cycle at the lowest input.** Compute it with the longest LED
  string's highest voltage and the diode drop, against the guaranteed maximum
  duty at your switching frequency; it shrinks as frequency rises.
- **Inductor saturation current** above the converter's peak inductor
  current at maximum load, not just its RMS rating.
- **Capacitor voltage ratings** after DC-bias derating
  ([../parts/passives.md](../parts/passives.md)).
- **Sequencing:** chips with several rails may need them in order; check.
- Switching regulator layout is its own topic
  ([../layout/switching-regulators.md](../layout/switching-regulators.md)).

Sources: [protection and USB notes](../../../sources/schematic/protection-and-usb.md);
our own boards, 2026 (24 V motor boards: datasheet margins and simulation, except the
LED flicker, seen on hardware);
[GMSL2 manufacturer guidance](../../../sources/testing/primary-sources.md).

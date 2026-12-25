# Power distribution

Decoupling, bulk capacitance, power pours and planes, trace and via current,
voltage drop, cable-fed inputs, and heavy loads such as motors, servos and LED
strings. Read when placing decoupling caps and when routing any supply rail.
Switching regulator layout is in
[switching-regulators.md](switching-regulators.md).

## Decoupling: inductance decides

- **A decoupling cap is only as good as its loop inductance**: cap body plus
  pads, traces, vias, and the distance down to the planes. Typical connection
  inductance (Archambeault): an 0402 with vias 0.25 mm from its pads and the
  plane 0.25 mm below is about 0.9 nH; the same cap with the plane 2.5 mm
  below is about 3.2 nH; moving the vias 1.3 mm out adds about 0.5 nH.
- **Mount every decoupling cap like this:**
  - smallest practical package (0402, or 0201 where assembly allows);
  - a via at each pad (or via-in-pad when the fab plugs and caps them), the
    two vias as close together as the pads allow;
  - never a trace from cap to plane: the via sits at the pad;
  - on the board face nearest the ground plane (on a 4-layer board with ground
    on L2, the top);
  - its own vias, shared with neither the IC's pin via nor another cap;
  - vias on the long sides of the pads where the footprint allows (lower
    inductance than at the ends). UG583: with a poor via structure "the
    capacitor might not be effective at all".
- **Value matters less than you think.** ESL is set by package and mounting,
  not value; above self-resonance an 0402 100 nF and an 0402 1 uF behave the
  same, and below it the 1 uF is better. Bogatin, Smith and Sandler call the
  "10 uF + 1 uF + 100 nF (+ 10 nF) per pin" ladder a myth from leaded-part
  days, and caps of very different value in parallel create anti-resonance
  peaks (Hubing lists this as a cause of EMC failures). Use one or two values.
- **Follow the IC's datasheet as the minimum.** MCU vendors specify, for
  example, 100 nF at every VDD pin plus 4.7 to 10 uF per rail (STM32), or
  10 uF plus 0.1 uF at the module's 3.3 V pin (ESP32 modules). Meet that, then
  apply the mounting rules above.

### Placement by board type

- **2-layer, or planes more than about 0.5 mm apart:** distance is
  inductance. Put the cap right at the pin; route the supply into the cap pad
  first and then to the pin, so the cap sits between the source and the
  load; orient the cap so its pin for the more distant plane is nearest the
  IC pin.
- **4-layer with a plane on L2:** distance along the plane matters less than
  the via mounting, but the local charge for a fast transient still comes
  from the nearest cap, so place them close anyway; it costs nothing.

## When a rail needs impedance analysis

Identify the specification's voltage port and divide its voltage budget among
regulator DC error, distribution drop and dynamic variation without counting
the same allowance twice. Start with
`Z_target = allowed_dynamic_voltage / maximum_expected_current_step`;
record input sources, the load transition and the applicable frequency band.
Refine with the actual current spectrum when available.

Model the regulator, effective capacitors and mounting, plane and package
paths relevant to that band. Retain per-rail impedance plots and worst-frequency
identity, then check representative edges, pulse lengths and repetition in
time domain. Assumed-input results remain conditional; list unassessed rails
separately. An over-target region needs a requirement-based disposition and
valid excitation evidence. A warning-color change or generic multiplier is
not a pass. Keep predictions distinct from bench measurements.
Details: [target impedance notes](../../../sources/layout/power-distribution.md#target-impedance).

## Bulk capacitance

- Put bulk at each regulator output and near each load cluster; total bulk
  of about 1 to 10 times the total high-frequency decoupling.
- MLCC capacitance falls with DC bias: a small-case X5R or X7R part can lose
  half or more of its rating near its rated voltage, and Y5V parts lose over
  90 percent. Read the vendor's DC-bias curve and use a larger case or higher
  voltage rating for bulk MLCCs.
- An ESP32-class radio pulls about 350 mA peaks during transmit; give its
  rail the datasheet's bulk at the module pin and a supply rated for at least
  500 mA, or it browns out and resets.

## Cable-fed inputs and hot-plug spikes

- **A ceramic-only input on a cable or plug rings when connected.** Cable
  inductance and a low-ESR ceramic form an undamped LC: spikes reach twice the
  supply (Linear AN88) and about 3 times in Pololu's measurement (40 V from a
  12 V supply on 0.9 m leads).
- **Fix:** at the power input connector, add an electrolytic or polymer cap
  with some ESR (about 47 to 100 uF or more) in parallel with the ceramics, and
  a TVS rated above the maximum input. Choose regulators with absolute maximum
  ratings well above the nominal input.

## Pours and planes

- On 4-layer stackup B ([stackup.md](stackup.md)), give each rail its own
  pour on L3. With L2 and L3 about 1 mm apart the plane capacitance is
  negligible (about 4 pF/cm2, against about 16 pF/cm2 at 0.25 mm and
  37 pF/cm2 at 0.1 mm), so the caps do the decoupling and the pours only need
  to carry current with little drop. On stackup A, route each rail as wide
  traces or pours on the outer layers.
- Keep power island boundaries out from under fast signals on the adjacent
  layer.
- A rail feeding three or more power pins at the same voltage on a fast IC is
  worth a pour or plane; a rail feeding one or two pins can be a wide trace.
- Power on a layer adjacent to ground is better than power between signal
  layers.

## Current capacity

IPC-2221 widths for a 10 C rise, outer layer, 1 oz (35 um):

| Current | 1 oz, 10 C | 1 oz, 20 C | 2 oz, 10 C |
|---|---|---|---|
| 0.5 A | 0.12 mm | 0.08 mm | 0.06 mm |
| 1 A | 0.30 mm | 0.20 mm | 0.15 mm |
| 2 A | 0.8 mm | 0.5 mm | 0.4 mm |
| 3 A | 1.4 mm | 0.9 mm | 0.7 mm |
| 5 A | 2.8 mm | 1.8 mm | 1.4 mm |
| 10 A | 7.2 mm | 4.7 mm | 3.6 mm |

- Width is not linear in current: doubling current needs about 2.6 times the
  width. For other cases use the IPC-2221 formula `I = k x dT^0.44 x
  A^0.725` (A in mil2, k = 0.048 outer, 0.024 inner; 1 oz is 1.378 mil
  thick), solved for A, divided by the thickness.
- **IPC-2152 (2009) replaced IPC-2221's chart.** Its testing found internal
  traces run about as cool as external ones (the board and planes spread the
  heat), so the old IPC-2221 internal chart (half the current) is overly
  conservative. Size inner traces like outer ones, but remember inner copper
  is often 0.5 oz by default: half the cross-section. Nearby planes lower the
  rise further; for anything above a few amps use an IPC-2152 calculator
  (Saturn PCB Toolkit implements it).
- **The table suits traces over a plane and is optimistic for isolated ones.**
  Brooks's fit to the IPC-2152 data for an outer trace with no plane nearby
  asks for more above 2 A (1 oz, 10 C: about 0.9 mm at 2 A, 1.9 mm at 3 A,
  4.5 mm at 5 A; extrapolated), while in Brooks and Adam's model a 5 mm trace
  at 15 A rose 95 C alone and 34 C with a plane 0.25 mm below.
- Vendor shortcuts for converter power paths: at least 0.38 mm per amp (TI
  AN-1149) to 1 mm per amp on 1 oz (ROHM). Use the table, then check drop.

## Voltage drop

- Copper sheet resistance at 25 C: 1 oz is about 0.5 mohm per square; 0.5 oz
  about 1 mohm per square. R = sheet resistance x length / width. Copper
  rises about 0.4 percent per C.
- Example: 0.25 mm x 100 mm of 1 oz is 0.2 ohm, so 1 A drops 0.2 V, which is
  6 percent of a 3.3 V rail. Budget drop (1 to 2 percent of the rail is a
  sensible target) as well as heating; on low-voltage rails drop usually sets
  the width.
- For a rail that must be exact at the load, sense at the load (remote
  sense or feedback taken at the load).

## Vias

- A 0.3 mm via in 1.6 mm board is about 1 mohm. TI's IPC-2152-based table
  for 10 C rise on 1 oz: 0.25 mm drill 0.8 A, 0.4 mm 1.1 A.
- Use at least one via per amp where current changes layer, more where room
  allows, placed at the pads where current enters or leaves a pour. Do not
  line them up into a slot across another signal's return path.
- One per amp is conservative: Brooks and Adam's simulations show a via runs
  about as cool as the trace feeding it (TI's converter notes range from
  200 mA to 1 A per via). Extra vias still buy lower resistance, lower
  inductance and redundancy.

## Motors, servos and LED strings

- **Route supply and return from the input connector straight to the loads**
  as wide copper, with the loads near the entry; the current must not cross
  the logic area ([placement.md](placement.md)).
- **Bulk at the load.** Electrolytic bulk near the motor driver's supply pins
  or the servo headers (hundreds of uF for a bank of hobby servos), with
  ceramics of up to about 10 uF right at each driver supply pin. A standard
  hobby servo can draw 1 to 3 A at stall; check the part and size header copper
  and connector pins for all servos stalling at once.
- **Current-sense shunts:** Kelvin connections (sense traces from the inner
  edges of the shunt pads, routed as a tight pair to the amplifier), filter
  caps at the amplifier. Track in series with a small shunt is part of it: 2 mm
  of 0.25 mm track is about 4 mohm, a 3 % current error on a 130 mohm stepper
  sense resistor. Widen the shunt's own current path into a pour.
- **LED strings:** a WS2812B-class LED draws up to about 60 mA at full white,
  so 60 LEDs is 3.6 A. Compute the drop along the pours, inject power at both
  ends of long runs, and place each LED's datasheet decoupling cap at its
  pins.
- **Parallel LED strings on one rail:** a ballast resistor per string, and feed
  plus from one end and minus from the other, so every string sees the same
  length of copper.

Sources: [research notes](../../../sources/layout/power-distribution.md);
our own boards, 2026 (shunt tracks, LED strings)

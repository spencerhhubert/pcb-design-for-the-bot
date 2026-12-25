# Switching regulator layout

Placement and routing for buck, boost and buck-boost converters, whether the
switches are inside the IC or external FETs, and the same thinking for motor
driver power stages. Read whenever a board has a switching regulator. Layout
is part of the circuit: a bad one causes spikes, poor regulation, jitter,
radio desense and failed EMC tests, and no part change fixes it.

## Start from the datasheet

- **Copy the datasheet's layout example or the evaluation board layout** as
  closely as the board allows: placement, orientation, copper shapes, via
  positions. It is the least risky layout there is.
- Read the datasheet's layout section in full. It overrides the generic rules
  below (for example, where AGND joins PGND, or which pins need copper for
  heat).

## Find the hot loop

The hot loop carries current that switches on and off at every edge (high
di/dt). Its inductance makes voltage spikes (V = L di/dt) that can exceed the
IC's ratings, and its area radiates a magnetic field.

- **Buck:** input capacitor, high-side switch, low-side switch (or diode),
  back to the input capacitor's ground. The input cap is the most important
  part on the board for the converter.
- **Boost:** output capacitor, low-side switch, diode or high-side switch,
  back to the output capacitor. The output cap is the most important part.
- **Inverting buck-boost, SEPIC, flyback:** both the input and output sides
  carry pulsed current; both caps belong in tight loops.
- To find it on an unfamiliar topology, draw the current path for each switch
  state; the hot loop is the part that differs between them.
- Arrange the loops of the two switch states so current circulates in the
  same direction in both (TI AN-1149).

## Placement order (buck; swap input and output for a boost)

1. **Input ceramic cap**: same layer as the IC, terminals directly at the VIN
   and PGND pins, joined by short wide copper, **no vias inside the loop**.
   Put a small high-frequency cap (0.1 to 1 uF, 0402 or 0603) closest and the
   bulk ceramic (10 uF and up) next to it; the bulk can sit about 2 cm away
   when the small cap is at the pins. ICs with two VIN/PGND pin pairs want a
   cap at each pair. Route this before anything else so nothing gets in its
   way.
2. **Inductor** close to the SW pin. Make the SW copper only as large as the
   current needs: SW swings the full input voltage in nanoseconds, and every
   square millimeter of it couples noise capacitively into everything nearby.
   No SW copper on other layers. Do not enlarge SW for cooling.
3. **Output cap** at the inductor's output, its ground next to the input
   cap's ground so the power grounds form one compact area.
4. **Catch diode** (non-synchronous parts): beside the SW and PGND pins on
   the same layer, no vias.
5. **Bootstrap cap** right at the BOOT and SW pins.
6. **Feedback and small-signal parts**: the divider at the FB pin (FB is high
   impedance, so keep that node tiny); the sense trace runs from the output
   cap (or from the load, for remote sensing) to the top of the divider, away
   from SW, the inductor and the diode, never under the inductor. It may run
   on an inner or bottom layer, shielded by the ground plane. Compensation,
   soft-start and frequency-set parts go at their pins.
7. **Enable, power-good and pull-ups last**; their placement barely matters.

## Ground under and around the converter

- **A solid ground plane on the layer directly under the power stage.** The
  hot loop's image current in the plane cuts its inductance and radiation.
  Never put a split or slot under a regulator.
- Power grounds (input cap, output cap, PGND pins) join on the top layer as
  one compact pour, and drop to the plane through several vias at the input
  and output cap grounds (at least one via per amp).
- Quiet grounds (FB divider bottom, compensation, soft-start, AGND pin) return
  to the AGND pin or exposed pad, which joins PGND at one point as the
  datasheet shows. Do not drop quiet-part ground vias beside the input cap's
  ground vias.
- Solder the exposed pad to a copper pad with thermal vias
  ([thermal.md](thermal.md)).

## Keep-outs and neighbors

- Nothing sensitive (FB, ADC inputs, crystal, clocks, RF, audio) under or
  beside the SW copper or the inductor, on any layer. No traces between the
  inductor's pads or directly under it.
- **Prefer shielded inductors.** Contested: ROHM recommends no ground copper
  directly under an inductor (eddy currents lower its inductance and Q);
  most other guidance keeps the plane solid. Our call: shielded inductor,
  plane kept solid, no signals under it.
- Keep converters well away from the antenna, the crystal and analog front
  ends, by distance (a couple of centimeters where the board allows).
  Switching harmonics land in the 2.4 GHz band and desense radios.
- **Do not let filtered and unfiltered copper overlap** on different layers or
  run side by side (the input before and after an EMI filter, VBAT and the
  regulated rail). 50 to 500 pF of overlap bypasses the filter.
- An RC snubber, if fitted, goes directly across SW and PGND with the smallest
  loop possible.
- Several converters: give each its own compact cell, a few millimeters apart,
  and never run one converter's SW near another's FB.

## Linear regulators

- Input and output caps at the pins as the datasheet requires; some LDOs are
  only stable with a particular output cap value and ESR.
- Heat is P = (Vin - Vout) x I. 5 V to 3.3 V at 300 mA is 0.51 W: an SOT-23
  part (about 180 to 250 C/W) would rise about 100 C, too hot; an SOT-223 or
  DPAK on copper (about 50 to 70 C/W) rises about 30 C. 12 V to 3.3 V at
  200 mA is 1.7 W: use a buck ([thermal.md](thermal.md)).

## Check after routing

- Trace the hot loop on the layout: one layer, no vias, as small as the
  datasheet example.
- SW copper is minimal and nothing sensitive is near it on any layer.
- FB is short, starts at the output cap, and stays away from SW and the
  inductor.
- Via counts per amp on input, output and ground; thermal vias under the pad.
- The plane under the converter is unbroken.

Sources: [research notes](../../../sources/layout/switching-regulators.md)

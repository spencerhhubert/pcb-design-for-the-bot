# Thermal

Getting heat out of regulators, drivers, LEDs and other hot parts through
copper and vias, and keeping heat away from parts that suffer from it. Read
when any part dissipates more than about 0.25 W, and when placing
electrolytics, sensors, crystals or batteries.

## Estimate first

For a motor driver, budget its own conduction, switching/dead-time and
auxiliary losses at the selected current, PWM and recirculation settings.
Total motor power is not driver heat. Separate peak/OCP ratings from sustained
thermal capability on the actual board at the intended ambient.
A driver chip soldered to your board, in place of a plug-in module, takes your
copper as its heatsink and cannot be swapped when it fails: follow its
datasheet's pad and via drawing from the first ampere, and leave margin on its
continuous current.

- **Junction temperature: TJ = TA + P x thetaJA.** Design for a TJ well below
  the part's maximum (for a 125 C part, aim at or below about 100 to 110 C at
  the highest ambient).
- **Datasheet thetaJA is measured on a JEDEC test board** (a 76 x 114 mm
  board, usually 4-layer with full planes). Your board's real value depends
  on its copper and can be much worse. Use thetaJA to compare packages, then
  design the copper.
- Package ballparks on a reasonable board: SOT-23 about 180 to 250 C/W;
  SOT-223 and DPAK on copper about 50 to 70 C/W; packages with exposed pads
  and via arrays down to about 20 to 40 C/W.
- **Board area:** a two-sided board with solid copper on both sides, in still
  air with no heatsink, needs about 15 cm2 of area per watt for a 40 C rise
  (TI). A 4-layer board with inner planes does up to about 30 percent better.

## Copper as heatsink

- Solder exposed pads and tabs to a copper area, and connect that area to the
  inner and bottom planes with thermal vias. Most heat in an exposed-pad
  package leaves through the pad.
- **Use at least 1 oz copper; 2 oz above about 3 W in one part** (TI).
  Doubling copper thickness halves lateral thermal resistance.
- **Do not cut the heat path.** Keep the pour around a hot part continuous
  and wide. A trace slicing through the pour perpendicular to the heat flow
  makes a hot spot (TI measured 5.5 C against 1.5 C for the same cut parallel
  to the flow). Route traces radially out of a heat spreader, not across it.
- **No thermal-relief spokes on thermal pads, thermal vias or high-current
  pads**: connect them solid. Keep reliefs only where hand soldering or
  reflow balance needs them (small passives on large pours, through-hole
  pins on planes).

## Thermal vias

- **A 0.3 mm via through 1.6 mm board conducts about 160 to 260 C/W** each,
  depending on plating thickness. An array divides that: 16 vias of 260 C/W
  are about 16 C/W.
- Put as many as fit under the exposed pad on about a 1.0 to 1.2 mm pitch,
  0.3 mm drill (TI and ROHM both use this), plus more in the copper around
  the part.
- **Solder wicking:** open vias in a paste-printed pad steal solder and leave
  voids. Use small drills (0.2 to 0.3 mm), split the paste into windows
  between vias, or order filled and capped vias (costs more). Do not cover
  thermal vias with solder mask on the pad side; tented vias in the pad trap
  gas.
- Connect thermal vias to every plane they pass with full connections, not
  spokes.

## Placement

- Spread hot parts apart; give each its own copper.
- **Keep heat away from:** electrolytic capacitors (life roughly halves for
  every 10 C), crystals, voltage references, temperature and humidity
  sensors, batteries, and the antenna area.
- **Temperature and humidity sensors:** no copper under the sensor beyond its
  pads, thin traces to it, distance from heat sources, and slots milled
  around it to break heat conduction through the board (Sensirion).
- On a vertically mounted board, hot parts go at the top. Do not put hot
  parts under a connector, a display or a cable.
- A heatsink on the board side under an exposed pad (through the via array)
  beats one on top of a plastic package, which sits behind 50 to 200 C/W of
  plastic.

Before fitting a heatsink, include its interface/insulator thermal resistance
and verify [tab potential and fastener isolation](../testing/manufacturing.md#verify-mechanical-fit-without-power).

Sources: [research notes](../../../sources/layout/thermal.md);
[TI driver-loss and current-rating methods](../../../sources/testing/primary-sources.md).

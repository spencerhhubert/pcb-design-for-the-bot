# Passive components

Ceramic capacitor DC-bias derating and dielectrics, tantalum and aluminum
capacitors, resistor power and voltage limits, inductors and ferrite beads.
Read when choosing any capacitor for a power rail, any resistor that sees
voltage or power, and any inductor or bead.

## Ceramic capacitors (MLCC)

- **Class 2 ceramics (X5R, X7R, Y5V) lose capacitance with DC voltage.** The
  temperature code says nothing about voltage behavior; any material that
  meets the temperature limits can carry the X7R name. Measured examples from
  Maxim's Mark Fortunato: a 4.7 uF X7R 0805 at 12 V gave about 1.5 uF, the
  same value in 1206 about 3.4 uF; a 4.7 uF 6.3 V Y5V 0603 at 5 V was down to
  0.33 uF.
- Smaller case and lower voltage rating lose more. For a regulator's input or
  output, size by **effective capacitance at the working voltage**, which is
  what regulator datasheets specify, from the exact part's curve: Murata
  SimSurfing, KEMET K-SIM, TDK characteristic sheets, Samsung characteristic
  data (linked from distributor pages). Assembler basic parts are usually
  Samsung or Yageo; look up those curves, not a generic one.
- Rules of thumb when no curve is at hand: voltage rating at least twice the
  working voltage for rails, one case size larger than the minimum, and
  margin on the nominal value.
- **Behind a TVS, rate the capacitor above the clamp voltage, not the rail.**
  A 10 V part on a 5 V input is under an SMF6.0A's 10.3 V clamp; use 16 V or
  more. The same goes for an input a wrong supply can reach.
- **Dielectric by job:** C0G/NP0 for crystal loads, timing, filters and
  anything whose value must hold; X7R or X5R for decoupling and bulk; avoid
  Y5V and Z5U.
- MLCCs crack when the board flexes: keep them away from V-scores, break-off
  tabs, mounting screws and connectors that get levered, orient them parallel
  to a break line, and consider soft-termination parts near stress.
- MLCCs on rails with audible-frequency ripple can sing; in audio paths they
  are also microphonic.

## Tantalum and aluminum capacitors

- **Tantalum polarity: the band marks the positive terminal**, the opposite
  of aluminum electrolytics, whose stripe marks negative. Check the footprint
  marking and the assembler's polarity preview for both.
- Derate MnO2 tantalum capacitors to 50 % of rated voltage on low-impedance
  rails (battery, converter inputs): their failure mode is a short, sometimes
  burning. Polymer tantalum: about 20 % derating above 10 V, 10 % at 10 V and
  below (KEMET guidance).
- Aluminum electrolytics: life roughly halves for every 10 degC hotter, so
  keep them away from heatsinks, regulators and inductors; check the ripple
  current rating; their ESR usefully damps hot-plug ringing on an input
  ([../schematic/protection.md](../schematic/protection.md)).
  On a motor supply take a series with a stated ESR and ripple rating at
  100 kHz: generic parts give only a 120 Hz figure, and the electrolytic, not
  the ceramics, carries most of a 20 to 40 kHz chopper's ripple.

## Resistors

- Typical thick-film limits (Yageo RC series): 0402 1/16 W and 50 V working,
  0603 1/10 W and 75 V, 0805 1/8 W and 150 V, 1206 1/4 W and 200 V. Power
  ratings fall above about 70 degC; design for half the rated power. The
  voltage limit applies even when the power is tiny: split a high-voltage
  divider across several resistors.
- Inrush and pulse loads need pulse-rated parts. Current-sense resistors need
  low temperature coefficient and a Kelvin (4-wire) footprint.
- Zero-ohm jumpers have current ratings too (a 2512 is often only about 2 A);
  check them on power paths. A 5 mohm 2512 shunt costs little more, carries
  far more, and turns the link into a current measurement.
- Indicator LED resistors on 12 V and up: work out the power. 5.1 kohm from
  24 V is about 95 mW, three quarters of an 0805's rating; 10 kohm still lights
  a modern LED.

## Inductors and ferrite beads

- Choose a power inductor's saturation current above the converter's peak
  inductor current at full load and lowest input; its RMS (heating) rating is
  a separate limit. Inductance falls sharply near saturation. Prefer shielded
  types near sensitive circuits.
- A ferrite bead is specified by impedance at 100 MHz; that impedance drops
  with DC current, often by most of its value at rated current. It is a
  resistor at high frequency, not an inductor for low-frequency filtering, and
  with capacitors it can form a resonance. Use one where a vendor design does
  (for example an analog or RF supply pin), not on every rail.

## Diodes and LEDs

- Diode band marks the cathode. LED polarity marks are not standard across
  manufacturers (dot, notch, green tint, T shape): set the footprint marking
  from the exact LED's datasheet and check the assembler's preview.
- Schottky leakage rises steeply with temperature and voltage; it can hold a
  rail up, light an LED, or heat a diode that sits reverse-biased into
  thermal runaway ([../schematic/protection.md](../schematic/protection.md)).

Sources: [passives notes](../../../sources/parts/passives.md);
our own boards, 2026 (clamp ratings, links, LED resistors, chopper ripple)

# Gotchas

The mistakes that most often kill or cripple small boards, drawn from public
review threads, designers' "what went wrong" posts and checklists. Each says
what happens and how to catch it. Read before every order; skim it while
designing. Layout and routing gotchas live in those folders.

## Pins and footprints

- **Symbol pins do not match footprint pads.** Three-pin transistors,
  MOSFETs and regulators number their pins differently between manufacturers;
  a generic symbol with the wrong order passes ERC and DRC. Boards have
  shipped with base and emitter swapped on every transistor. *Catch:* compare
  each three-pin part's datasheet pin 1-2-3 with the symbol's letters
  ([../parts/footprints.md](../parts/footprints.md)).
- **Mirrored footprints** from bottom-view drawings, and connectors whose
  mating half is mirrored. *Catch:* check view direction on every package
  drawing; trace pin 1 to pin 1 across every mating pair; print new
  footprints at 1:1 and lay the part on them.
- **Wrong package for the MPN**: SOIC versus SOP, metric versus imperial
  chip codes, a different exposed-pad size. *Catch:* footprint from the MPN's
  own drawing; BOM package column checked against footprints.
- **Missing mechanical features**: a connector's locating peg or underside
  notch without its hole or cutout makes the part sit proud and solder badly.

- **The assembler's part is numbered the other way.** A diode whose pad 1 is
  the cathode in KiCad and the anode in the assembler's library passes every
  check by number and is soldered backwards. *Catch:* compare pin names, and look
  at `+`/`-` in the placement preview
  ([../fabrication/assembly.md](../fabrication/assembly.md#polarity-names-and-marks-never-pin-numbers)).
- **A module clone with other pins.** Same outline, one pin missing or two
  swapped. *Catch:* the seller's drawing for the module you will plug in.

## Swapped pairs

- **UART TX/RX, SPI MOSI/MISO, SWDIO/SWCLK, USB D+/D-, RGMII TX/RX.** The
  most common bring-up failure in public threads, and experienced designers
  still do it. *Catch:* name nets from the MCU's side; check each pin name
  on both datasheets; on rev A add crossable 0 ohm links on UART.

## Boot and reset

- **Floating or mis-pulled strap pins.** ESP32 GPIO12 or ESP32-S3 GPIO45 high
  at reset selects 1.8 V flash and the module will not boot; a floating ESP32
  GPIO0 gave a board that booted only after a quick power cycle. *Catch:* a
  table of every strap pin with its required level and everything attached
  to it ([../schematic/mcu-support.md](../schematic/mcu-support.md)).
- **Reset or enable left floating**, or an EN capacitor missing so
  auto-programming fails. *Catch:* every reset/EN pin has a defined level.
- **Actuators on pins that toggle at boot.** A boot-looping MCU left MOSFET
  outputs on and a relay coil overheated. *Catch:* gate pull-downs; no
  actuators on strap pins; hardware timeouts where a stuck output is
  dangerous.

## USB

- **One resistor shared by CC1 and CC2, or none.** No power from C-to-C
  cables and chargers. *Catch:* two separate 5.1 kohm resistors
  ([../schematic/usb.md](../schematic/usb.md)).
- **More than 10 uF on VBUS.** A first board carried 1000 uF there.
- **ESD array wired to the wrong pins.** A USBLC6-2SC6 with a data line on
  its VBUS pin shorted 5 V to ground. *Catch:* every multi-channel protector
  pin checked against its datasheet.
- **Wrong series resistor value**: 27 kohm fitted where 27 ohm belongs; the
  device never enumerated.

## Power

- **Fixed versus adjustable regulator mix-up.** External divider on a fixed
  part, or none on an adjustable one: the output goes to the input voltage
  and kills what it feeds. *Catch:* decode the suffix; follow the variant's
  own application circuit.
- **LDO that cannot regulate from the source**: AMS1117-3.3 from a Li-ion
  cell, or 12 V to 3.3 V linear at hundreds of mA. *Catch:* dropout and
  (Vin - Vout) x I for every LDO.
- **Rated input exceeded by transients**: hot-plug ringing to about twice
  the supply with ceramic input capacitors (about 3 times measured on long
  leads); TVS clamping voltage above the
  regulator's maximum. *Catch:* rate parts for the clamp and the overshoot,
  not the nominal input.
- **MLCC DC-bias loss**: a small "10 uF" at 5 V can be a few uF. *Catch:*
  effective capacitance from the exact part's curve
  ([../parts/passives.md](../parts/passives.md)).
- **Two supplies tied together** (USB and a battery or adapter), or current
  pushed back into a USB host. *Catch:* a power path or OR-ing part for every
  second source.
- **Backwards polarized parts**: tantalum band marks positive, LED marks vary,
  a flyback diode or TVS drawn the wrong way. Reviewers catch "D2 is
  backwards" more than almost anything. *Catch:* check every diode symbol's
  direction and every polarized footprint's mark against the datasheet.

- **Protection that opens and never closes again**, or closes on a normal day:
  thresholds chosen at nominal, with no tolerance window. *Catch:* worst-case
  trip and re-arm against the regulator's extremes
  ([../schematic/protection.md](../schematic/protection.md)).
- **A 24 V rail "protected" by a TVS** that clamps at 42 V, above what sits on
  it. *Catch:* each part's maximum beside the clamp's curve.
- **Capacitors in the wrong voltage class behind a clamp.** *Catch:* the same
  table.

## Levels

- **Right pins, wrong volts.** A pin audit found no error on a board that still
  had a gate driven to 1 V through a host's level translator, a bus low 0.2 to
  0.4 V too high because of a series resistor, and a button held down by diode
  leakage. *Catch:* a level table for every link, resistors included, with the
  host's own schematic open
  ([../schematic/signals.md](../schematic/signals.md#logic-levels)).
- **UART lines low in reset.** The far side sees a break. *Catch:* pull-ups on
  idle-high lines.

## Schematic connectivity

- **Hidden power pins** silently joined to a global net named after the pin.
- **Net label typos** (`SDA` and `SDA1`) making two nets with no warning.
- **PWR_FLAG on every net** to quiet ERC, hiding a missing regulator.
- **Missing pull-ups** on I2C and open-drain lines, or several modules'
  pull-ups in parallel making the bus too stiff.
- **3.3 V logic into 5 V inputs** (WS2812 data needs 3.5 V at 5 V supply) and
  5 V into pins that are not 5 V tolerant.
- **Back-powering**: an idle-high UART line or a signal into an unpowered
  chip lights LEDs and holds rails up through ESD diodes.
- *Catch:* [../schematic/erc.md](../schematic/erc.md) and
  [../schematic/signals.md](../schematic/signals.md).

## Outputs and ordering

- **Position file in inches** (the KiCad CLI default) or with KiCad's
  column names; **BOM with `R1-R5` ranges**; **duplicate BOM lines** for one
  part number (a set of ferrite beads went unfitted). *Catch:*
  [../fabrication/outputs.md](../fabrication/outputs.md).
- **Rotations and centroids**: raw KiCad positions put many ICs 90 or 180
  degrees off at JLCPCB, bottom-side parts 180 degrees off, and through-hole
  connectors shifted. *Catch:* corrections plus a part-by-part preview check
  ([../fabrication/assembly.md](../fabrication/assembly.md)).
- **Outputs checked only in KiCad.** Missing inner layers, unfilled zones,
  inverted planes and exporter bugs show only in an independent viewer, layer
  by layer. A fab once built a board with no inner-layer copper and an
  exporter once skipped two layers of six.
- **A part swapped on order day** without redoing its rotation and polarity.
  *Catch:* a swap is a new part ([../parts/selection.md](../parts/selection.md#swapping-a-part-that-ran-out)).
- **Two values with one part number**, from a copied symbol: every 10k is a 1k.
  *Catch:* a script over the BOM.
- **The board file's options are not the order's.** Inner copper weight, finish
  and color come from the form. *Catch:* read the cart line back.
- **Solder mask webs below the fab's minimum** get removed without notice,
  and fine-pitch parts bridge.
- **Hundreds of boards ordered before a test run.** Every new design, BOM
  revision and assembler gets a small run first.

## Mechanical and assembly

- **Forgotten mounting holes**, holes without keepouts, or metal standoffs
  shorting planes. Place holes right after the outline.
- **No clearance for the mating cable** or the enclosure wall; SMD-only
  connectors torn off by the first cable.
- **Silkscreen under parts**: reference designators and polarity marks that
  vanish after assembly.
- **Small pads tied straight into pours** tombstone in reflow and resist
  rework; **open vias in pads** wick the solder away.
- **MLCCs near V-cuts, tabs and screws** crack when the board flexes, and so do
  those beside a socket with no standoff near it.
- **A bought cable numbered from the other end**: 24 V on a sensor's output pin.
  *Catch:* a meter on the real cable before first power.
- **Plugged in live.** The supply pin touches first and the current goes home
  through a signal clamp. *Catch:* power off to plug, printed at the plug.

## Bring-up insurance

- **No test points, no UART, no programming header** on rev A. Debugging
  without them takes weeks instead of days, by one designer's account.
  *Catch:* [../bring-up/design-for-bring-up.md](../bring-up/design-for-bring-up.md).
- **Tested only from USB.** The board's own supply path was open and nobody knew
  until it was installed. *Catch:* each supply alone, on the bench.

## Process

- **Values nobody can justify.** Every value needs a datasheet, calculation
  or reference design behind it, including values suggested by tools or AI.
- **Parts that vanish or change**: out of stock between design and order,
  NRND, a marketplace clone with a different pinout, a cheap part whose
  pinout changed under the same number. *Catch:* stock and lifecycle checked
  on order day; ICs from authorized sources.
- **A revision ordered before its designer saw it.** Every check and agent
  review can pass on a board its designer would still reject: straps tied
  straight to a rail, thin power feeds, looped tracks, leftover DNP
  alternatives. *Catch:* [revising.md](revising.md).
- **Two boards with one revision name.** A fix published under the label
  already printed on ordered boards makes every later report ambiguous.
  *Catch:* bump the revision after every order.

Sources: [review notes](../../../sources/review/checklists-and-threads.md);
our own boards, 2026 (levels, polarity by name, swaps, supply paths)

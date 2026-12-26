# Reading datasheets

Every chip's datasheet comes before its symbol. Then where the traps hide in one:
ratings, conditions, thermal numbers, pinout views and ordering codes.

## First: a quirk list for every chip

Before drawing the schematic, download the datasheet of every IC, module, connector
and power part, from its maker, for the exact ordering code. Do not design a chip in
from memory, however common it is. Look for the errata, the hardware design guide and
the evaluation board's schematic too. Read them, and write down for each part what it
asks for that a generic circuit would miss, with the page. Keep the list in the
project and tick each line off on the finished schematic, then on the layout.

| Ask of every part | An example of what it finds |
|---|---|
| Which capacitors must it have, what value and type, how close? | RP2040's internal regulator wants 1 uF at both its input and output pins. AMS1117 is specified stable with 22 uF of solid tantalum on its output; a ceramic there needs checking |
| Which resistors? | RP2040's USB pins need 27 ohm in series, near the chip |
| Which pins may not float, and which are pulled inside, which way? | TPS560430's EN must not float. DRV8833's nSLEEP is pulled down inside, so left open the driver never wakes |
| Which pin changes meaning with the supply? | CH340's V3 pin takes a capacitor on a 5 V supply, and ties to VCC on 3.3 V |
| What must not be connected? | TXS0108E carries its own pull-ups: an outside pull-down lowers its levels, and a heavy load such as a long cable can outlast its edge booster |
| What happens at power-up and reset? | ESP32-S3 reads GPIO0, 3, 45 and 46 at reset to set how it boots and its flash voltage, and several of its pins glitch low as it powers up |
| Is there a minimum load, a start-up order, a minimum on-time? | AMS1117 needs up to 10 mA of load to regulate |
| What does the layout section insist on? | Which route stays short, wide or away from what, where the ground vias go, which copper is the heat sink ([layout](../layout/switching-regulators.md#start-from-the-datasheet)) |

A part whose datasheet you cannot find, or only find in a language nobody on the
project can check, is a reason to pick another part.

## Ratings

- **Absolute maximum ratings are damage limits, not operating limits.**
  Functional operation is only specified within the recommended operating
  conditions. Design inside those, with margin; exposure near absolute
  maximum degrades reliability even when nothing fails at once.
- Pin voltage limits are relative to the chip's own supply (often VDD +
  0.3 V). They apply when the chip is unpowered too: driving a signal into an
  unpowered chip violates them and back-powers it through its ESD diodes.
- Every transient counts against absolute maximum: hot-plug ringing, TVS
  clamping voltage, inductive kick ([../schematic/protection.md](../schematic/protection.md)).

## Electrical characteristics

- Design to min and max columns. Typical values describe one part at 25 degC;
  production spread is in the limits.
- Read the test conditions column: supply voltage, temperature, load, and
  frequency the number was measured at. An RDS(on) at VGS = 10 V says nothing
  about a 3.3 V gate drive.
- Graphs are typical and usually at 25 degC. Do not read a guaranteed limit
  off a curve.
- "Guaranteed by design" or "not production tested" means no part was
  measured; leave extra margin.
- Footnotes and boxed notes are where conditions and exceptions live. Read
  them.

## Thermal

- Junction temperature: `Tj = Ta + P x thetaJA`. The datasheet's thetaJA is
  measured on a JEDEC test board (a 4-layer high-K board with thermal vias for
  exposed-pad parts, per JESD51-7). A small 2-layer board is worse, often much
  worse.
- An exposed pad reaches its rated thermal performance only when soldered to
  copper with the vias the datasheet shows
  ([footprints.md](footprints.md)).

## Pinout and package

- Check whether each pinout drawing is a top view or a bottom view. QFN and
  connector drawings are often bottom views; a mirrored footprint follows.
- One part family can ship in several packages with different pinouts (QFN
  versus SOIC versus TSSOP). Use the table for your package.
- Read the pin function table for NC (no connection) versus DNC (do not
  connect) pins, pins that must be tied, and the net the exposed pad belongs
  to.
- Read the default state of every pin at reset (internal pulls, high
  impedance, briefly driven) before connecting actuators.

## Ordering, revision and errata

- Decode the ordering code: package, output-voltage variant, temperature
  grade, packing ([selection.md](selection.md)).
- Download the latest datasheet from the manufacturer, not a distributor's
  cached copy, and read the revision history: pinouts, ratings and
  recommendations change.
- Read the errata for the silicon revision you will receive.

## Application information is the best part

- The typical application circuit, the layout example and the evaluation
  board's user guide (schematic, BOM and layout) are the most reliable
  reference for component values and placement. Copy them unless you have a
  reason, and write the reason on the schematic.
- Requirements hide here: input and output capacitor value, type and ESR
  window for regulator stability, minimum load, sequencing, start-up current,
  the inductor's saturation current.
- For modules, the module datasheet overrides the chip's: which pins are
  free, which go to flash, the antenna keepout.

Sources: the makers' datasheets for the table (listed in the notes); [sourcing and datasheet notes](../../../sources/parts/sourcing-and-datasheets.md)

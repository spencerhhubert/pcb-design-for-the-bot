# Reading datasheets

Where the traps hide in a datasheet: ratings, conditions, thermal numbers,
pinout views and ordering codes. Read before committing to any IC, and when a
number from a datasheet is about to decide a design choice.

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

Sources: [sourcing and datasheet notes](../../../sources/parts/sourcing-and-datasheets.md)

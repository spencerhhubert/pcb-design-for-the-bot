# Schematic structure

How to draw a schematic that a reviewer, a firmware author, or you at the
bench can check quickly. Read before drawing the first sheet and again before
exporting it for review.

## Drawing

- **Flow left to right, top to bottom.** Inputs and their connectors on the
  left, outputs on the right. A power chain reads left to right: connector,
  protection, regulator, output.
- **Positive rails point up, ground and negative rails point down.** Draw
  pull-ups above the signal they pull, pull-downs below.
- **Wire within a block, label between blocks.** A sheet where every IC is an
  island hung with net labels ("label soup", "Where's Waldo") is the most
  common complaint in public reviews; one giant wired sheet is the other
  failure. Reviewers trace wires faster than they search for labels.
- **Each decoupling capacitor sits next to the IC it serves, wired to that
  IC's supply pin.** Never a separate cluster of capacitors. A grouped cluster
  on the schematic predicts a grouped cluster on the board, which is wrong
  ([../layout/power-distribution.md](../layout/power-distribution.md)).
- **Draw symbols by function, not by package.** Power pins top, ground bottom,
  inputs left, outputs right; regulators with In left, Out right, GND or ADJ
  at the bottom; op amps and logic gates as their standard symbols, not as
  pin-numbered boxes. Exception: draw connectors and debug headers in physical
  pin order, so the drawing matches what you probe.
- **Show every power pin.** Hidden power pins join a global net by name
  ([erc.md](erc.md)). For multi-unit parts, place the power unit.
- No 4-way junctions (use two offset T junctions), no text touching wires or
  symbols, no wires drawn through symbols, no crowding. Export with a white
  background and no grid.

## Hierarchy

- One sheet per function: power entry and regulation, MCU, each interface,
  each motor or LED driver. Put a block diagram on the root sheet.
- Repeated channels (eight identical servo outputs) are one hierarchical sheet
  instantiated eight times, so a fix lands in all of them.
- Do not give a divider and a capacitor their own sheet. Too many sheets and
  links is as hard to read as none.
- Sheet interfaces use hierarchical labels and sheet pins. Use global labels
  only for nets that really are global; power symbols are already global.

## Names

- **Name every net that crosses a block boundary, that you will probe, or
  that firmware uses, by function:** `MOTOR_EN`, `LED_DATA`, `I2C_SDA`,
  `SERVO_PWR`. Not `GPIO12`; the pin number is on the symbol.
- **Name UART and SPI nets from one fixed side**, the MCU's: `MCU_TX` goes to
  the peripheral's RX. Bare `TX`/`RX` labels are how boards ship with the pair
  crossed twice or not at all.
- Keep names valid as C identifiers (no `$`, spaces, slashes) so pin maps can
  be generated. Active-low nets get one convention (`_N` suffix or the KiCad
  overbar `~{RESET}`).
- Reference designators: R, C, L, D (diodes, LEDs, TVS), Q, U, J (connectors),
  SW, F (fuses), FB (ferrite beads), Y (crystals), TP (test points), BT
  (batteries). Annotate without gaps; on large designs number by sheet (R101
  on sheet 1, R201 on sheet 2).
- **Values on every passive, one format across the design** (`100n` or
  `0.1u`, `4k7` or `4.7k`; pick one). Values must exist in the E-series you
  buy from: E24 for 5 %, E96 for 1 %. There is no 5k resistor and no 5 uF
  capacitor.
- Show a short part number next to every IC, transistor, diode and regulator
  (`AP2112K-3.3`, `1N4148W`); the full ordering code goes in the MPN field for
  the BOM ([../parts/selection.md](../parts/selection.md)).
- Show what matters for the BOM next to the value when it is not default:
  capacitor voltage and dielectric (C0G for crystal and timing caps), resistor
  power, LED color, crystal frequency and load capacitance, TVS working
  voltage, switch poles.
- Connectors: family and pitch (`JST PH 2.0 mm`), purpose (`BATTERY`), and pin
  functions, in a boxed connector symbol. Give every off-board signal group a
  ground pin.

## Notes on the sheet

- Title block: board name, revision, date, sheet n of m. Change revision and
  date on every release; never send two different designs with the same
  revision.
- Write the reasons beside the circuit: the feedback divider calculation with
  Vref, the I2C address set by straps, the strap level each boot pin needs and
  why, the load capacitance a crystal needs, currents and voltages at each
  connector, and any part that must not be substituted and why. These notes
  are what rev B and bring-up run on.
- Mark unfitted parts with the Do Not Populate attribute (or a KiCad 10
  variant), never by deleting them. Unfitted footprints are cheap insurance
  ([../bring-up/design-for-bring-up.md](../bring-up/design-for-bring-up.md)).

## Rules for layout start here

- Assign net classes in the schematic: high current, power, USB and other
  differential pairs, RF. Layout rules then follow the nets
  ([../routing/](../routing/)).
- Two boards that meet (a base and a plug-on, a socketed and a chips-on-board
  version of one design) share one source for the connector pinout, the outline
  and the hole positions, and a script proves both sides equal before either is
  ordered.
- Put mechanical parts in the schematic too (mounting holes, fiducials, test
  points, heatsinks) so they reach the board and the BOM.

## Export for review

```bash
"$KICAD_CLI" sch export pdf --black-and-white --output out/schematic.pdf board.kicad_sch
```

Read every page of the PDF, not the editor view: it is what a reviewer and the
next session see. Pages must read upright, with no grid, no dark background,
and nothing overlapping.

Sources: [structure and ERC notes](../../../sources/schematic/structure-and-erc.md);
our own boards, 2026 (shared pinouts)

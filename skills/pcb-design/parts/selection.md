# Choosing parts that can be bought

Availability, lifecycle, ordering codes, second sources, JLCPCB part classes
and BOM fields. Read when adding any part to the schematic, and again before
ordering.

## When to check

Check stock and lifecycle when a part goes into the schematic, again before
layout (a replacement may need a different footprint), and again on the day
you order. Assembly-house stock moves within days: in one week of 2026 one
part went from about 130 pieces to 9, and another fell to 3 two days after it
was checked. Have the order script look every part number up, and warn
when stock is under about 50 boards' worth, not only at zero.

## JLCPCB assembly part classes (as of 2026)

- **Basic**: kept loaded on the machines; no feeder fee. Common passives,
  LEDs, diodes, transistors, some regulators.
- **Preferred extended**: no loading fee on Economic assembly.
- **Extended**: about 3 USD per unique part type for the operator to load a
  feeder. Ten extended parts add 30 USD to every order regardless of quantity.
- On **Standard** assembly every SMD part type pays for loading, Basic ones too, about half as much each (fee page of
  2026-10-22, and seen on our orders).
- Stock in the JLCPCB assembly library is what counts; stock in the LCSC
  shop is related but not the same list. Re-check at order time; parts can be
  reserved by buying them into your own parts library ahead of the order.
- Practitioners' failure stories concentrate in special-order and consigned
  parts (lost, late, wrong variant). Prefer basic and preferred parts; for one
  exotic part on a small run, have the rest assembled and solder that one
  yourself.
- PCBWay sources from distributors (turnkey) or takes consigned parts; its
  BOM needs manufacturer and MPN columns.
- **Move generic parts to Basic when the circuit allows it, and recompute.**
  A 30k Basic resistor in place of a 31.6k Extended one only shifts a buck's
  switching frequency a few percent; a 1N4148WS (Basic) does a BAS316's job in
  a signal clamp. Never swap a feedback divider or a sense resistor this way
  without redoing its calculation.
- **Prefer a part whose EasyEDA footprint and symbol exist and name their
  pins** (K/A, +/-, G/D/S). The placement preview draws polarity from them; a
  polarized part without them cannot be checked before it is soldered. If there
  is no equivalent, order placement confirmation and state the polarity in the
  remarks.

## Swapping a part that ran out

1. Keep the family, package, ratings and cathode pin; read the new part's own
   datasheet. For an IC compare every pin.
2. Change value, MPN, assembler number and datasheet link on the schematic and
   the board in one step, or parity will report half of the swap.
3. Measure the new part's rotation and polarity against the assembler's
   footprint as if it were a new part. Reversed diodes entered one of our
   boards through a routine swap from a Schottky to a silicon diode in the same
   package ([../fabrication/assembly.md](../fabrication/assembly.md)).
4. Prove that only that part moved: Gerbers and netlist identical apart from
   dates, one BOM line changed, no other position-file row different.

## Fields on every symbol

- `MPN` (full ordering code), `Manufacturer`, and the assembler's part number
  (for JLCPCB the LCSC `Cxxxxx` number in a field such as `LCSC`). Plugins and
  BOM scripts read these; the value field alone is not orderable.
- For generic passives the value, package, tolerance, voltage and dielectric
  in the BOM comment are enough for most assemblers; specify an MPN when the
  part's characteristics matter (DC-bias curve, ESR, pulse rating).

## The full ordering code

- **Decode every suffix.** Suffixes select fixed versus adjustable output,
  output voltage, package, temperature grade and reel size. LT1766 (adjustable)
  and LT1766-5 (fixed 5 V) take different feedback wiring; a TPS560430X3F is a
  fixed 3.3 V part whose FB connects straight to the output; AP2112K-3.3 and
  AP2112K-1.8 share a footprint. A BOM line that says only the base number
  lets the buyer guess.
- Note the marking code from the datasheet so the part on the board can be
  checked against what was ordered.

## Lifecycle

- Read the status at a distributor or aggregator: Active, NRND (not
  recommended for new designs), Last Time Buy, Obsolete. Do not start a new
  board on NRND parts.

## More than one maker, more than one shop

Choose so that one empty shelf does not stop the board.

- **Prefer parts that several manufacturers make pin-compatibly**: generic passives, common logic (74HC, 74LVC),
  standard regulators, op amps and transistors in standard packages, 2.54 mm headers. Pin-compatible is a claim to
  verify: SOT-23-5 LDOs from different makers put EN and NC on different pins.
- **For each line write how many makers and how many shops have it.** Look in the assembler's list and in at least one
  distributor outside it. One maker and one shop on a part the board cannot work without is a risk to raise with the
  person, not a detail.
- For a single-source critical part, record an alternate in the BOM, check it
  fits the same footprint, and consider a dual footprint (SOIC/TSSOP,
  SMD/THT) when shortages are likely.
- Name the function and limits in the schematic, not only the number (`LDO 3.3 V, 600 mA, SOT-23-5, EN high = on`), so
  whoever swaps it knows what must stay true.
- **If the best part is not at your assembler, compare assemblers before giving up the part**
  ([../fabrication/houses.md](../fabrication/houses.md)). It can also be bought elsewhere and sent in, or soldered by hand
  afterward.

For tool-suggested alternatives, inspect which parameters were compared,
missing or unparseable. A `compatibility_verified` flag can still admit
unknown specifications. Reconcile every requirement-critical rating, behavior
and exact package/pin mapping against original datasheets before approving
the substitution; search confidence is not drop-in qualification.

## Genuine parts

- Buy ICs from authorized distributors or the assembler's own stock.
  Marketplace parts at a tenth of the price are often remarked or fake: a
  reported "AD8630" op amp was a hex inverter.
- Chinese second-source parts (CH340, AMS1117 from many makers, GD32 and
  APM32 alongside STM32) are different chips, often good, with their own
  datasheets and errata. Read the datasheet of the maker you actually buy.
- Some cheap parts change behavior or even pinout without a new part number
  (reported for addressable LED drivers). Test with parts from the same reel
  you will build with.

## Package choice follows the assembly route

- Assembled by JLCPCB Economic: 0402 and up, IC pitch down to 0.4 mm. 0201
  needs Standard assembly.
- Hand-assembled prototypes: 0603 or 0805 passives, SOIC/TSSOP/SOT; QFN only
  with hot air or a hot plate; avoid BGA and WLCSP (hidden joints need X-ray).
- Odd-pin packages (SOT-23-3, SOT-23-5) cannot be placed rotated 180 degrees
  by mistake; symmetric ones (SOT-23-6, two-pin diodes and LEDs) can. Prefer
  the asymmetric package when there is a choice.

## Keep the BOM short

- Fewer unique part numbers means fewer extended fees, fewer feeders and
  fewer chances for a wrong reel. Use one value where several would do (one
  pull-up value, one decoupling value), raise voltage ratings to share a part,
  use 1 % resistors everywhere.
- Exclude test points, fiducials, mounting holes and logos from the BOM and
  position file with their footprint attributes.
- Check by script that no assembler number appears on two different values. A
  copied symbol keeps its old number, and a 10k with the 1k's number is built
  as 1k, with no tool complaining.

Sources: [sourcing and datasheet notes](../../../sources/parts/sourcing-and-datasheets.md),
[inspected alternatives-tool contract](../../../sources/tools/agent-pcb-tools.md);
our own boards, 2026 (stock moves, swaps, Basic substitutions).

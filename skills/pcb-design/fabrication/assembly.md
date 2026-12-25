# Assembly

Designing for machine and hand assembly: JLCPCB service limits, rotation and
centroid corrections, polarity marks, spacing, panels, fiducials and rails.
Read when deciding who assembles the board (do it before placement), and
again when uploading BOM and position files.

## Choose the route first

- **Fab assembles one side, everything else by hand**: the usual low-cost
  route. Put every SMD part on the top side; through-hole parts are
  hand-soldered at extra labor cost, so use them only where strength matters.
- Count through-hole component placement sides when selecting the service.
  At JLCPCB, bottom-side THT can make an otherwise top-side SMT order
  double-sided. Verify library assembly eligibility and the quoted process.
  An opposite-side solder fillet alone is not bottom-side component placement. [X08]
- **All by hand**: 0603/0805 passives, SOIC/TSSOP/SOT, QFN only with paste,
  stencil and hot air or a hot plate. `_HandSolder` footprints, room for an
  iron tip, no bottom-side parts.
- Least to most labor (contract manufacturer guide): all parts on one side;
  SMD on both sides with only passives on the bottom; both sides reflowed with
  hand-soldered through-hole; active parts and through-hole on both sides.
  Heavy parts on the bottom can fall off in the second reflow.

## JLCPCB Economic versus Standard assembly (as of 2026)

| | Economic | Standard |
|---|---|---|
| Single board size | 10 x 10 to 470 x 500 mm | 70 x 70 to 460 x 500 mm |
| Thickness | 0.8 to 1.6 mm | any |
| Layers | 2, 4, 6 | 1 to 32 |
| Smallest package | 0402 | 01005 |
| IC pitch | 0.4 mm | 0.35 mm |
| BGA pitch | 0.5 mm | 0.3 mm |
| Quantity | 2 to 50 | 2 and up |
| Rails and fiducials | added by JLCPCB; panels with mouse bites | required (5 mm rails) |

Reconfirm current order eligibility and the
[thermal/coating process](../testing/assembly-process.md). The minimum Standard
package above was checked against the live table on 2026-10-21.

Costs are a setup fee, a stencil, a per-joint charge, about 3 USD per
extended part type ([../parts/selection.md](../parts/selection.md)) and labor
for hand-soldered through-hole parts.

- **Mask color can decide the service on 4 layers.** Read off the order form in
  2026: black mask moved a 4-layer board from Economic to Standard, while ENIG
  and 1 oz inner copper did not; a 2-layer board stayed Economic in black.
  Standard costs more setup, stencil and feeder money per order and takes
  longer. Use green for small bring-up runs unless the look matters, and try the
  options on the form before fixing them.
- **Count the assembly rails in the board's size.** With assembly on, JLCPCB
  adds a 5 mm rail to two opposite edges: a 100 x 96 mm board is made as 100 x
  106 mm and leaves the 100 x 100 mm price tier. Keep one side at 90 mm or less
  to stay in it.
- **Small boards on Standard:** each side must be at least 70 mm, so a narrow
  board is made in a frame of rails, and arrives in it unless you order
  depaneling. Rails carry tooling holes, fiducials and sometimes a data-matrix
  code; they snap off by hand along the groove. Hold the board, not the parts,
  and keep MLCCs away from that edge.
- **One part on the other side changes the service.** Both-side assembly is
  Standard, with a second setup and stencil and often a fixture. For a few
  boards, moving the part or hand-soldering one or two through-hole sockets is
  far cheaper.
- **Feeder fees are per order:** about 3 USD for each Extended SMD part number,
  whatever the quantity. Through-hole parts are charged as hand labor instead.
  Splitting a design into two boards pays for each shared Extended part twice.
  Move passives and common diodes to Basic parts where the circuit allows it.

## Secondary assembly instructions

For parts marked Mechanical assembly components, enable JLCPCB's PCBA remark
and specify the processing method, critical parameters and finished result.
Include a drawing or SOP for complex work. Define relevant orientation, cable
lengths and pin mapping, hardware/insulation stack and part-specific torque.
Confirm the supplier accepts the operation and agree first-article evidence
where needed; BOM/CPL matching alone does not specify or prove this work.
Those examples are engineering checks, not a mandatory list for every order.
See [heatsink mounting](../testing/manufacturing.md#verify-mechanical-fit-without-power). [X15]

## Rotation and position corrections

- **KiCad's zero rotation is not the assembler's.** KiCad footprints put pin 1
  top-left (IPC-7351); JLCPCB's zero and origin are those of its own footprint
  for that part number (EasyEDA's), which vary part by part.
- **Typical corrections**, to be checked, not copied: chip passives, SMA/SMB
  and SOD diodes 0; SOT-23 180; SOT-23-5 180 or 270; SOT-23-6 and wide SOIC-8
  270; QFN 0 or 270, part by part; vertical pin headers and sockets 270, with
  the origin moved to the middle of the row.
- **Through-hole and asymmetric parts:** KiCad anchors through-hole
  footprints at pin 1, but the CPL wants the assembler's origin, usually the
  middle of the pins. Uncorrected, headers and JST-style connectors land
  shifted by about half their length. Center on the pins only: a script that
  centers on all pads counts unplated pegs too, and a JST XA landed about 1 mm
  off.
- **Bottom side:** JLCPCB reads bottom parts as seen from the top with the
  rotation mirrored: 180 minus KiCad's angle, plus the part's own correction.
  An exporter that skips this puts the whole side 180 degrees off.

### Measure the correction, do not guess it

Fetch the assembler's footprint and symbol for the exact part number
(`easyeda2kicad --lcsc_id Cxxxx --symbol --footprint`) and lay it on yours:

1. **Pair the pads by pin name when both sides have names** (K/A, +/-, G/D/S,
   B/C/E), by number otherwise.
2. For each quarter turn, move the middle of the paired pads onto the middle of
   yours and take the worst pad miss.
3. Accept a turn only if every one of its pad centers lands on your pad's copper
   and the next best turn is clearly worse (typically under 0.3 mm against more
   than 1 mm). Two symmetric pads allow two answers: only the names, or the
   preview, settle those. Check locating pegs and keying holes too.
4. Record angle, origin shift and what was checked per part number, in a file in
   the repository. Mark what could not be settled `UNVERIFIED` and look at it in
   the preview. Make the export stop when a part has no row.
5. Compare the finished CPL with KiCad's own position file: same positions
   except the recorded shifts, same angles except the recorded turns. Then lay
   the assembler's pads on the board from the CPL rows alone and require each on
   its copper.

[jlc_measure.py](../scripts/boardgen/jlc_measure.py) does steps 1 to 4 and
[fab.py](../scripts/boardgen/fab.py) step 5. The kicad-jlcpcb-tools plugin's
rotation database and KiBot's filters are the other common ways; their guesses
need the same check. EasyEDA refuses requests for several minutes after a burst
of about 40: space them, cache the answers, and count a refused part as not
checked, never as passed.

### Polarity: names and marks, never pin numbers

- **Matching pin numbers do not prove polarity.** JLCPCB's footprint for a
  BAS316 (C109218) numbers its pads where KiCad's `D_SOD-323` does, but puts the
  cathode on pad 2; KiCad's cathode is pad 1. A pin-by-pin check passed four
  clamp diodes that the placement viewer then drew backwards; each would have
  shorted the supply the moment its port switched. An SS34 beside them was right
  with the same rotation. Two common 0603 LEDs (C2286, C2290) number the anode 1
  and still place correctly at 0.
- EasyEDA names diode pins `K`/`A`, `C`/`A` or `-`/`+`. When a symbol's pins are
  unnamed, read its drawing: the triangle points at the cathode, a plus sign
  stands beside the positive pin. KiCad's polarized capacitor symbols leave
  pins unnamed too: pin 1 is positive.
- Name and drawing can contradict each other: one TVS (C1973095) had its pin
  names swapped and its drawing right. The preview's `+`/`-` marks decide.
- EasyEDA's silkscreen bar and 3D model angle are no guide; both misread parts
  that place correctly.
- Fix a reversed part with a 180 degree correction in the design files, export
  and upload again, and look again.

### Keep the corrections where they survive

- **Corrections kept on the board's footprints disappear quietly.** Fields
  such as the Fabrication Toolkit's `FT Rotation Offset` or `JLCPCB Rotation
  Offset` exist only on the PCB. Updating the PCB from the schematic or
  replacing footprints from the library removes them with no warning, while DRC
  and parity stay clean. One revision dropped all 37 offsets of a board and
  would have put 33 parts at the wrong angle. The same update cleared "exclude
  from position files" on the test points, so the CPL listed bare pads the BOM
  did not have.
- After any revision, above all one someone else made, compare each part's CPL
  rotation minus its footprint rotation with the last package the assembler
  placed correctly; every part whose footprint did not change keeps its offset.
  Diff every footprint's attributes too, not only its fields.

## Read the placement preview

- **Check every polarized part in the assembler's placement preview** before
  paying: ICs (pin-1 dot), diodes and LEDs (`+`/`-` marks and the body band),
  tantalum and electrolytic capacitors, transistors, connectors (direction and
  overhang), crystals with four pads. Zoom to each one beside your own render of
  the same place; a view of the whole board hides a reversed diode.
- For plain headers, check that every pin is in its hole: a row turned 90
  degrees can still cross one. A part the assembler has no footprint for cannot
  show its polarity in the preview at all.
- Be suspicious when the first upload looks perfect. Users report
  that manual fixes made in JLCPCB's preview are lost when the BOM is edited
  or re-uploaded; put corrections in the design files and redo the check
  after any change.
- Buy the manual placement check where offered (JLCPCB charges a small fee;
  PCBWay engineers email photos and questions), and answer it the same day: as
  of 2026 JLCPCB confirms an unanswered placement by itself after 72 hours and
  production files after 48. A reported JLCPCB order had an MCU rotated 90
  degrees from a mis-loaded reel; checks catch some of that.

## Marks that make assembly checkable

- Pin-1 and polarity marks in silkscreen outside the part body, visible after
  placement and after a connector is mated (KiCad convention F5.1). Mark
  multi-pin LEDs, crystals, buttons and modules too, which are often missed.
- Reference designators readable and not under parts. If density forbids
  them, put an assembly drawing (fab layer PDF) in the archive.
- Orient polarized parts the same way where possible, and keep rotations to
  multiples of 90 degrees, so a reversed part stands out.
- Board name, revision and date in silkscreen, and a blank box for a serial
  number or test mark.

## Spacing and solderability

- No overlapping courtyards. Increase spacing where reflow or rework needs it:
  a designer found 0201 parts packed against 0402 capacitors bridged in reflow
  and drew extra current; around QFNs and connectors leave hot-air and iron
  access (about 1 mm or more).
- Keep parts out of the zone conveyor rails grip (5 mm on two opposite edges)
  unless the panel has rails, and keep MLCCs away from V-scores and break-off
  tabs.
- **Thermal balance on small two-pad parts:** a pad tied straight into a
  large pour heats more slowly and the part tombstones. Use thermal-relief
  spokes on pads that join pours and match the copper on both pads. Large
  connectors and inductors joined to pours by solid copper are hard to rework.
- **No open vias in pads.** An unfilled via in a pad wicks solder through the
  board. Move vias clear of solderable pads or specify filled and copper-capped
  via-in-pad; tenting alone is not equivalent. Exposed-pad vias follow
  [../parts/footprints.md](../parts/footprints.md) and the accepted package/process
  instructions. Confirm the selected [via treatment](../testing/assembly-process.md#specify-solder-pad-via-treatment).
- Footprints with locating pegs need their holes; connectors that overhang the
  board edge need the edge and panel gap their drawing shows.

## Panels, rails, fiducials, tooling holes

- Panelize when boards are small for the assembly line, have no two parallel
  edges, carry parts close to the edge, or have connectors that overhang the
  edge. Let the fab panelize, or do it with KiKit so the panel is reproducible.
- **Mouse bites** (rows of small drilled holes in breakaway tabs) work for any
  outline; JLCPCB Economic assembly requires them. **V-cuts** are straight
  lines across the whole panel only; JLCPCB needs panels of at least 70 x
  70 mm and copper 0.4 mm or more from the cut.
- **Rails:** 5 mm on two opposite edges (JLCPCB), with tooling holes of 2 mm
  and fiducials.
- **Fiducials:** solid 1 mm copper dot with no mask over it and a clear,
  mask-free area at least the dot's diameter around it (JLCPCB asks for a
  2 mm opening and 3.35 mm from the edge). Three, placed asymmetrically so a
  rotated board is detectable; local fiducials near parts finer than 0.5 mm
  pitch.

## After the order is placed

- As long as an order is in review it can usually be changed or canceled for a
  full refund. Use that time for one more look at the production files.
- Editing options in the cart can add a second line and leave the old one.
  Remove stale lines and read back every line's file name, revision, quantity and
  options before paying. Name every upload with board and revision, and keep a
  hash of each file.
- Judge the price at checkout, landed: shipping, duty and tax can be a third of
  a small order.

## First run

- Order a few assembled boards first, and again whenever the assembler or
  the BOM changes. A reported batch of 100 boards came back with a low-value
  resistor where a high value belonged because of one BOM line.
- **Parts left off the assembly need a list of their own:** every footprint that
  is on the board and not in the BOM, with the reason and which way it goes in.
  Hand-fitted sockets and modules are where a complete order turns out not to be.
- On arrival inspect for rotated, missing and bridged parts before powering
  anything ([../bring-up/first-power-on.md](../bring-up/first-power-on.md)).

Sources: [assembly notes](../../../sources/fabrication/assembly.md); our own boards, 2026
(measured corrections, polarity cases, order form behavior);
[X05/X06/X08/X15 current via and assembly services](../../../sources/fabrication/jlcpcb-process-notes.md).

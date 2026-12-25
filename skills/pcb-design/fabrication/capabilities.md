# Fab capabilities and options

The JLCPCB and PCBWay limits that matter, what the default process allows
versus what costs extra, surface finishes, and order options worth setting.
Read before setting up DRC rules, and before choosing order options.

## Design to the standard process, not the limit

- Set the board's design rules from the fab's capability page before
  routing, with margin. The minimum is "what we can make at an acceptable
  reject rate"; staying above it costs nothing and raises yield.
- Numbers change. Re-read the capability page for the exact process you
  order; the values below are from JLCPCB's page as read on 2026-10-04 and
  PCBWay's page on the same day.

## JLCPCB rigid FR-4, standard process (1 oz outer copper)

| Feature | Limit | Comfortable default |
|---|---|---|
| Track / space, 1-2 layers | 0.10 / 0.10 mm | 0.15 / 0.15 mm signals |
| Track / space, multilayer | 0.09 / 0.09 mm | 0.127 / 0.127 mm when dense |
| Track / space, 2 oz outer | 0.16 mm (2-layer), 0.15 mm (multilayer) | |
| Drill, 2+ layers | 0.15 to 6.3 mm | |
| Via hole / pad | 0.15 / 0.25 mm minimum | 0.3 / 0.6 mm; 0.2 / 0.45 mm when dense |
| PTH annular ring | 0.18 mm minimum | 0.25 mm |
| NPTH minimum | 0.5 mm | |
| Pad to track | 0.10 mm | |
| Via hole to track | 0.20 mm | |
| SMD pad to pad, different nets | 0.15 mm | |
| Solder mask web between pads | 0.10 mm (green, red, yellow, blue, purple); 0.13 mm (black, white); 0.20 mm with 2 oz | |
| Silkscreen | line 0.15 mm, text height 1.0 mm, 0.15 mm from pads | text 1.0 mm or larger |
| Copper to routed edge | 0.20 mm | 0.3 mm or more; keep traces further |
| Copper to V-cut | 0.40 mm | |
| Outline tolerance | +/-0.2 mm (+/-0.1 mm high precision) | do not rely on edge accuracy for fit |
| Thickness tolerance | +/-10 % at 1 mm and above | |
| Castellated holes | 0.5 mm minimum, board at least 10 x 10 mm, ENIG | |

- Smaller-than-standard holes and tighter features can add cost; read the
  quote before committing a whole layout to them.
- If the mask web between fine-pitch pads is below the fab's minimum, the fab
  opens the whole row (gang relief) without asking. Reported result: solder
  bridges on every LGA and WLCSP part. Check pad spacing against the web rule
  for the mask color you order.
- Inner layers default to 0.5 oz at JLCPCB; outer 1 oz. Choose 1 oz inner on the
  order form when an inner pour carries amps; the board file does not order it.
- Logos and fine artwork: gaps under 0.15 mm fill with ink or mask. KiCad's
  library silkscreen is 0.12 mm wide; it prints, but thinner than the fab's
  stated minimum.
- Specify filled and copper-capped via-in-pad and confirm the selected order’s
  eligibility and production instructions. A generic 6+ layer offer does not
  prove the required treatment was applied. Plain vias in pads can wick
  solder away; see [via treatment](../testing/assembly-process.md#specify-solder-pad-via-treatment). [X05/X09]
- Small boards: most Chinese fabs price boards with both sides at or under
  100 mm as a single tier; 102 x 100 mm costs more, and so does a 100 x 96 mm
  board once assembly rails are added ([assembly.md](assembly.md)).

## PCBWay standard (for comparison)

Minimum track and space 0.1 mm, annular ring 0.15 mm, holes 0.15 to 6.0 mm,
silkscreen 0.15 mm line and 0.8 mm text, routed edge clearance 0.25 mm.
Finishes at no extra charge include HASL, ENIG, OSP, hard gold, immersion
silver and tin, and ENEPIG; gold fingers with 20 to 60 degree bevels; flying
probe and AOI included.

## Surface finish

- **HASL** (leaded or lead-free): cheapest, solders and reworks easily, but
  the surface is uneven. Avoid it for 0.5 mm pitch and finer QFN, LGA and BGA.
- **ENIG**: flat, good for fine pitch, BGA, QFN and castellated or plated
  edges (JLCPCB requires it for those and for 0.2 mm BGA pads), long shelf
  life. Its thin immersion-gold layer is not interchangeable with hard-gold
  contact plating; qualify mating use against the actual connector and required
  durability. Include the nickel layer when evaluating RF conductor loss. [X16]
- **OSP**: flat and economical. Confirm the actual finish’s sealed/open
  storage window, flux compatibility and allowed assembly/rework thermal
  history. Handle by edges with clean gloves; protect pads from contamination.
  Verify reliable probe contact on the chosen test-pad finish. JLCPCB excludes
  OSP for mating gold fingers and warns against delayed secondary soldering of
  castellated modules. Do not copy life/cycle limits across OSP chemistries. [X13]
- **Hard gold:** a wear-resistant electroplated contact finish, distinct from
  ENIG. Specify finger geometry, nickel/gold system and thickness against the
  exact mating connector's requirements. Qualify contact resistance and wear
  over the required cycles/environment; thickness alone cannot predict life.
  JLCPCB's current guidance describes ENIG fingers and says electroplated hard
  gold is unavailable. Verify the actual supplier option before ordering.
  Keep mask, paste and vias off contact areas and copper out of the specified
  bevel. A gold-colored render is not a plating spec. [X16]

## Order options worth setting

- **Electrical test** against your netlist (flying probe). Send the
  IPC-D-356 netlist ([outputs.md](outputs.md)) so the test checks your
  design, not the fab's interpretation. A fab once built a 6-layer board with
  no inner-layer copper and assembled it; netlist testing catches that before
  parts are spent.
- **Confirm production files** (JLCPCB): download the fab's CAM output and
  compare it with yours before it is built
  ([outputs.md](outputs.md#compare-the-fabs-production-files)).
- **Layer ladder** on 4 or more layers: a small numbered block on each copper
  layer, stepped across a cleared area, so a missing or misordered layer
  shows when the board is held against light.
- **Order number**: JLCPCB no longer charges to omit it; choose omit or a
  marked location instead of letting it land anywhere on the silkscreen.
- **IPC class**: class 2 is the default and right for most products. Class 3
  costs more and narrows the list of fabs.
- **Stackup**: pick one of the fab's listed stackups when impedance or
  thickness matters ([../layout/stackup.md](../layout/stackup.md)).
- Order a small first run. Build quantities only after a prototype works and,
  with a new assembler, after a small run from that assembler.

Sources: [fab and output notes](../../../sources/fabrication/fab-and-outputs.md); our own orders, 2026;
[X05/X09/X13/X16 current finish/via checks](../../../sources/fabrication/jlcpcb-process-notes.md).

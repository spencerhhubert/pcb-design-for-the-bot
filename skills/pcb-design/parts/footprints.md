# Footprints and pin mapping

Getting land patterns, pad numbering, exposed pads, anchors and 3D models
right, and the symbol-to-footprint mapping errors that kill boards. Read when
assigning or creating any footprint, and in every pre-order review.

## The rule

Verify every footprint against the datasheet of the exact part you will
buy, before ordering, even footprints from the KiCad library or a previous
board. One professional reviewer traces 90 % of the errors he runs into to
footprint and pin-mapping mistakes; designers with twenty years of boards
report still getting bitten.

## Where land patterns come from

1. The manufacturer's recommended land pattern in the datasheet. Where it
   conflicts with library conventions, the datasheet wins (KiCad library
   convention F4.1).
2. IPC-7351 patterns. The KiCad library generates most standard packages to
   IPC-7351 (density level nominal unless the name says otherwise); `_HandSolder`
   variants have longer pads for iron work.
   A library pattern fits the package name, not your part: KiCad's 3 x 3 mm
   WSON-12 has an exposed pad 1.5 mm wide where TI's DRR0012G drawing asks for
   1.3 x 2.5 mm, and its TSOT-23-8 pads (0.5 mm) leave only 0.15 mm between
   them where 0.4 mm pads were allowed.
3. Third-party downloads (SnapEDA, Ultra Librarian, the EasyEDA/LCSC library).
   Useful starting points with a record of errors: wrong pitch, mirrored
   views, missing exposed pads, missing locating holes. Check them like your
   own.
4. CERN's KiCad libraries (https://gitlab.com/ohwr/cern-kicad-libs,
   CERN-OHL-P-2.0, so usable in closed designs): symbols and footprints for
   the exact parts CERN's design office buys, converted nightly from its
   Altium libraries, strong on brand-name connectors (3M, Amphenol, Harting,
   Harwin, ERNI and others, SMD and THD). No 3D models or datasheets. It is a
   database library (`CERN.kicad_dbl` over `CERN.sqlite`, needs an SQLite
   ODBC driver); headless, take one part's footprint straight from its
   `PcbLib/*.pretty` and its symbol from `SchLib/*.kicad_sym` into the
   project library rather than installing the whole table. Generated on
   KiCad 9 (opens in 10). An auto-converted footprint is a starting point:
   check it like a third-party one.

## What to compare

- Pad count, including the exposed pad and shield or mounting tabs.
- Pitch and row spacing, pad length and width against the terminal size.
- Pin 1 position and numbering direction against the package drawing, noting
  whether the drawing is a top or bottom view.
- Body outline (F.Fab) and courtyard against the package dimensions; KiCad
  convention courtyard clearance is 0.25 mm (0.15 mm for tiny parts, 0.5 mm
  for connectors, crystals and canned capacitors, 1 mm for BGA).
- Package name ambiguity: imperial versus metric chip sizes (metric 0603 is
  imperial 0201; KiCad names carry both, `R_0603_1608Metric`), SOIC-8 narrow
  (3.9 mm body) versus wide or EIAJ SOP-8 (5.3 mm), QFN exposed-pad sizes
  that differ between vendors of the "same" package.
- Check package-specific underside/end-seal copper keepouts and vent clearance.
  Nichicon electrolytic guidance excludes traces beneath the end seal because
  leaked electrolyte conducts. Do not generalize this to every capacitor:
  Murata’s NFM land guidance includes under-body ground vias. Match the exact
  package, recommended land/mask and circuit return path. [X12]
  Panasonic says it for its SMD electrolytics too (FT catalog, 2025): no
  wiring pattern directly under the part on a double-sided board; its
  technical guide lets an unavoidable one stay under resist. A ground pour
  is a pattern: keep it out with a front-copper rule area over the body,
  notched round the ground pad so its thermal spokes survive.
- For a new or unusual footprint, print the copper layer at 1:1 and lay the
  real part on it. It catches pitch, mirror and size errors no tool flags.

## Symbol pins to footprint pads

- KiCad maps symbol pin numbers straight to pad numbers (KiCad 10 has no
  separate mapping table). The symbol's pin numbers must therefore match the
  datasheet's numbering for that package.
- **Three-pin parts are where this fails.** Transistors, MOSFETs and
  regulators in SOT-23, SOT-323, SOT-223 and TO-92 assign base/emitter/
  collector or gate/source/drain to pad numbers differently between
  manufacturers. Use KiCad's ordered generic symbols (`Q_NPN_BEC`,
  `Q_NMOS_GSD` and so on) whose letters match the datasheet's pin 1-2-3, or a
  part-specific symbol. Reported failures include a 2N3904S with base and
  emitter swapped on every board and 26 three-pin footprints wrong on one
  prototype.
- SOT-23-5 regulators from different vendors put EN, NC and bypass on
  different pins; check each MPN, including alternates.
- **An assembled board has a second footprint: the assembler's own.** The
  machine places its part by that land pattern, whose pin numbers, zero angle
  and origin can differ from yours. Compare the two by pin name, above all on
  diodes, LEDs and polarized capacitors
  ([../fabrication/assembly.md](../fabrication/assembly.md)).
- A generic symbol with the right pin names but a different pin order from
  the actual device passes ERC and DRC and is wrong. Prefer device-specific
  symbols, or check every pin.

## Exposed and thermal pads

- The footprint's exposed pad is the package pad's nominal size, with at
  least 0.2 mm to the signal pads (KiCad convention F6.3, TI SLUA271).
- Solder paste on large exposed pads: segmented apertures covering 50 to
  80 % of the pad (65 % is a good default). One full-size aperture floats the
  part and bridges pins.
- Thermal vias 0.2 to 0.3 mm; no paste over vias of 0.3 mm or larger, or
  have them plugged, or solder wicks away (KiCad convention F4.4).
  Split paste leaves a bare cross or strip between its windows: put the vias
  there, and check their positions against the paste layer.
- Connect the exposed pad to the net the datasheet names, which is not
  always ground, and keep vias and traces out from under a QFN's pin-1
  corner (some packages have exposed metal there).
- It must be soldered: the thermal and often the electrical ratings depend
  on it.

## Pads, attributes and anchors

- SMD pads carry copper, mask and paste on one side. Through-hole pin 1 is
  rectangular or rounded-rectangle, other pins round (KiCad convention F7.3).
- Footprint type must be set: SMD footprints are included in position files,
  through-hole ones are not unless asked. Set "exclude from position files"
  and "exclude from BOM" on test points, fiducials, mounting holes and logos.
- Draw a mounting hole's courtyard at the size of the screw head, washer or
  standoff that lands on it. DRC then keeps parts out for you; copper still
  needs its rule area ([../layout/placement.md](../layout/placement.md)).
- KiCad anchors SMD footprints at the body center and through-hole footprints
  at pin 1, and orients pin 1 top-left at zero rotation (IPC-7351). Assemblers
  use the body center and the tape orientation, so position files need
  corrections ([../fabrication/assembly.md](../fabrication/assembly.md)).

## Plug-in modules

- **Measure the module you will buy, not the one the footprint is named
  after.** Clones keep the outline and change the pins: some stepper driver
  modules leave out the diagnostic pin, small OLED boards from two sellers swap
  VCC and GND, and debug pads move between variants of one MCU board (plain,
  with headers, with wireless). Give an input a module may not drive a pull
  resistor, and write the module's make and version on the schematic.
- Give the module's socket a symbol with all its pins, so ERC and the pin
  audit cover them.
- A socketed module or board overhangs its socket. Check what sits under it,
  its height, and that its USB plug and cable still have room when fitted.

## Mechanical features and 3D

- Copy every mechanical feature from the drawing: locating pegs (NPTH holes
  of the right size), notches and front lips that need a board cutout or an
  edge position, shield tabs, keepouts. An assembled audio jack sat proud and
  half-soldered because the footprint lacked a cutout for a notch on its
  underside.
- Attach the manufacturer's STEP model with zero offset and rotation once
  aligned (KiCad convention F9.3), check it against the pads in the 3D view,
  and use it for height, enclosure and mating checks. A missing model hides
  collisions.
- Keep custom and corrected footprints in the project library
  ([../kicad/setup.md](../kicad/setup.md)); name part-specific ones after the MPN.

Sources: [footprint and connector notes](../../../sources/parts/footprints-and-connectors.md) (Panasonic on pattern under SMD electrolytics);
our own boards, 2026 (library pads against maker drawings, paste and vias, module variants);
[X12 package-specific capacitor guidance](../../../sources/fabrication/jlcpcb-process-notes.md#x12-capacitor-underside-and-package-keepouts).

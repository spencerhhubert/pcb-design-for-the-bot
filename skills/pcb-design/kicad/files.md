# Writing KiCad files

Generating native KiCad 10 boards and schematics as text: where connectivity
comes from, the board format, layers, nets, and custom pads. Read before
writing or generating a `.kicad_pcb` or `.kicad_sch`. Track, via, zone and
rule syntax for routing is in
[../routing/headless-kicad.md](../routing/headless-kicad.md).

## Generators

Choose a schematic as the source of connectivity for normal circuits. For
geometry driven interconnects, a small deterministic generator can produce
both board and schematic from one pin-to-net mapping. Give objects stable
UUIDs, keep dimensions at the top of the generator, and regenerate after
changes. Do not hand-edit a generated file and leave the generator stale.

## Board format

KiCad 10 writes board version `20260206`. Items name their net,
`(net "GND")`; there is no numbered net table (KiCad 10 still reads the old
`(net 1 "GND")` form and saves the new one). Its numeric layer IDs are the
ones introduced in KiCad 9, not those of older versions: copy the layer table
from a board KiCad 10 saved, not an old internet example. Common entries are:

```scheme
(layers
  (0 "F.Cu" signal) (2 "B.Cu" signal)
  (1 "F.Mask" user) (3 "B.Mask" user)
  (5 "F.SilkS" user) (7 "B.SilkS" user)
  (25 "Edge.Cuts" user))
```

Dimensions are millimeters. Board Y points down; STEP flips it. Use two
closed circles on `Edge.Cuts` for an annular PCB. Keep the `.kicad_pro`
beside the `.kicad_pcb`: net classes and rule settings live there, and a
board copied without it silently loses them.

## Connectivity

Copper graphics do not establish net connectivity. Use tracks, pads, or
filled zones. Zones are not filled because their outlines exist: fill them
with `pcb drc --refill-zones --save-board` ([checks.md](checks.md)).

## Traps in KiCad's own Python (`pcbnew`)

The SWIG module still ships in 10. A generator that writes text does not need
it; a script that edits an existing board may. Known on 10.0.x:

- `FOOTPRINT(other)` copies the UUIDs too, so two parts share them. Use
  `other.Duplicate(False)`.
- `ZONE.SetOutline()` keeps a pointer to a polygon Python then frees, and the
  save crashes. Add the corners with `AppendCorner`.
- Net objects never compare equal, even for one net: compare `GetNetname()`.
- A script that copies nets from a netlist to pads leaves the pads' pin names
  (`pinfunction`) empty, and the name checks for polarity have nothing to read.
- A footprint flipped by script, or whose drawings were removed, no longer
  matches its library and DRC says `lib_footprint_mismatch`. Save the changed
  footprint in the project library under its own name instead of muting the
  rule.
- Saving a board loaded from another folder overwrites the `.kicad_pro` beside
  the destination
  ([../routing/headless-kicad.md](../routing/headless-kicad.md#net-classes-and-rules)).
- To restore a few items lost in an edit, splice their text back from git, then
  prove it three ways: the list of items added and removed, an unchanged
  netlist, and DRC.

Other surprises: a sheet that holds only a PWR_FLAG on a power symbol reports it
as unconnected (put the flag where the net has a real pin); a decorative
zone with no net disappears on refill unless its `island_removal_mode` is 1
(keep islands); two `kicad-cli` processes on one host collide, so take a lock
(`flock` on Linux) around every call.

## Custom pads

For an exposed circular contact, a custom pad can carry the net and a
continuous ring without a dangling-track warning. Anchor the pad on its
ring, not at the central hole. This 15 mm radius, 2 mm wide ring belongs
inside a footprint at the board center (loads and passes DRC in 10.0.6):

```scheme
(pad "1" smd custom (at 15 0) (size 0.1 0.1)
  (layers "F.Cu" "F.Mask") (net "CONTACT")
  (solder_mask_margin 0.1)
  (options (clearance outline) (anchor circle))
  (primitives
    (gr_circle (center -15 0) (end 0 0) (width 2) (fill no))))
```

For sliding contacts: omit paste; keep vias, solder joints and mask edges
outside the swept contact path; specify the finish, gold thickness, nickel
underplate and wear duty with the fabricator
([../fabrication/capabilities.md](../fabrication/capabilities.md)). A
gold-colored render is not a plating specification or a life test.

Sources: [KiCad 10 headless notes](../../../sources/routing/kicad-10-headless.md);
our own boards, 2026 (`pcbnew` and file traps).

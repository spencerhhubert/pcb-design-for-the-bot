# Routing power

How to turn current requirements into net classes, tracks, pours and vias in
KiCad, and how to connect pads to zones. Read when setting up power net
classes and before routing any net above about 0.5 A. Widths for a given
current, voltage drop and via ratings are in
[layout/power-distribution.md](../layout/power-distribution.md); regulator
loops in [layout/switching-regulators.md](../layout/switching-regulators.md).

## Net classes

- Give each supply rail and high-current net a class (or a pattern into a
  shared Power class) with `track_width` from the current table for the
  rail's worst case (fault or current limit, not the nominal load), and a
  via size that carries it. Check voltage drop on long runs: on low-voltage
  rails drop, not heat, usually sets the width.
- A class width is the minimum the router uses. Above about 3 A draw a pour
  (a zone on the rail's net) instead of a track, or order 2 oz copper (it
  raises the fab's minimum track and space).
- If a rail needs both a narrow escape at a fine-pitch pin and full width
  elsewhere, keep the narrow part a few mm at most and widen as soon as the
  pins allow.

## Tracks and pours

- Route each rail as a tree from its source, widest near the source, or as a
  pour. Do not daisy-chain several loads on one thin track.
- Run power at full width into the pad. A track narrowed where it meets a
  pad, a via or a pin row carries only what the narrow part carries, and the
  fault current fuses it there first. Freerouting's fanout stage necks tracks
  down without reporting it ([headless-kicad](headless-kicad.md)); look for
  necks in any router output.
- Keep the switching regulator's hot loop on one layer with no vias, and
  nothing routed under or beside its switch node
  ([layout/switching-regulators.md](../layout/switching-regulators.md)).

## Vias

- At least one via per amp where current changes layer
  ([layout/power-distribution.md](../layout/power-distribution.md)), and never
  fewer than two on a power or ground connection, for redundancy.
- Place them where current enters or leaves the pour, spread across the
  width of the copper, not in a line one behind the other, and not lined up
  into a slot across another signal's return path.

## Pad connections to zones

- `(connect_pads (clearance X))` on a zone gives thermal reliefs;
  `(connect_pads yes ...)` gives solid connections; a pad overrides its zone
  with `(zone_connect 2)` (solid), `1` (relief) or `0` (none).
- Solid: high-current pads, exposed thermal pads and their thermal vias
  ([layout/thermal.md](../layout/thermal.md)).
- Relief: through-hole pins in large pours (hand or wave soldering will not
  wet them otherwise) and 0402-and-smaller passives with one pad in a big
  pour and the other on a track (uneven heating can tombstone them), unless
  the assembler says otherwise.
- KiCad's default spoke is 0.5 mm wide, usually four per pad, and DRC wants
  at least two connected (`min_resolved_spokes`). One 1 oz, 0.5 mm spoke
  carries about 1.4 A at 10 °C rise by IPC-2221, somewhat more because it is
  short. For a multi-amp pad on relief, count spokes against the current
  table or go solid; spokes fuse first under inrush.

Sources: [layout power notes](../../../sources/layout/power-distribution.md),
[routing technique notes](../../../sources/routing/technique.md) (thermal
relief thread, spoke calculation),
[KiCad 10 headless notes](../../../sources/routing/kicad-10-headless.md).

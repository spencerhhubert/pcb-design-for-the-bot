# Routing over planes, and pours as zones

How to route so every signal keeps its return path: which layer, how far from
plane edges, where the ground via goes at a layer change, and how to draw
planes, pours and stitching as KiCad zones. Read before routing any fast or
sensitive net and before drawing a pour. The reasons are in
[layout/grounding.md](../layout/grounding.md) and
[layout/stackup.md](../layout/stackup.md).

## Staying on the reference

- Before routing, write down each signal layer's reference plane (from the
  stackup) and route every fast or sensitive net on a layer next to ground.
- Keep fast traces at least 5h (h = height over their plane), preferably 2 to
  3 mm, from the edge of their reference plane, the board edge, cutouts,
  slots, and power-island boundaries on the reference layer.
- Never route a track on the plane layer under a fast trace's path. On 2
  layers, cross-unders on the plane side are a few mm long, cross the top
  tracks at right angles, and avoid fast traces and crystals. Catch them with
  a `disallow track` rule on the plane layer
  ([headless-kicad](headless-kicad.md)) and justify each one that stays.
- Plane webs between vias and through-hole pins: a zone keeps copper between
  two holes only if the gap is at least twice the zone clearance plus the
  zone's minimum width. On KiCad 10 with the default 0.5 mm zone clearance, a
  2.54 mm header (1.7 mm pads) left no copper between its pins, a slot right
  where signals cross; at 0.25 mm the web stayed. Give plane zones the board
  clearance (0.2 to 0.3 mm), not 0.5 mm, and check rows of vias the same way
  (stagger a bus's vias in two rows,
  [gotchas](gotchas.md#the-lynchpins)).
- When the layer a signal references is split into supply pours, cross each gap
  square and in about 1 mm, never along it, and give a bundle a 100 nF
  capacitor from supply to ground within about 5 mm of the crossing.

## Layer changes

- Put a ground via within 1 to 2 mm of every fast or sensitive signal via
  whose layers both reference ground. For a pair, one or two ground vias
  placed symmetrically beside the pair's vias; for RF or a sensitive analog
  net, up to four around it.
- Avoid moving a fast signal from a ground reference to a power reference. If
  it must, put a decoupling capacitor from that power plane to ground right
  beside the via.
- Change layers on a fast net only when the route needs it, never to tidy.

## Pours and planes as zones

- One zone per net per layer. Where zones overlap, the higher `(priority N)`
  fills first; give the main ground plane the lowest priority and islands of
  other nets higher.
- Zone clearance: the board clearance (0.2 to 0.3 mm) for planes, so webs
  survive. Keep pours back from impedance-controlled traces by the gap the
  impedance calculator assumed: a custom rule does it, and the zone filler
  honors it (checked on 10.0.6):

```scheme
(rule "pour gap to USB pair"
  (condition "A.inDiffPair('USB') && B.Type == 'Zone'")
  (constraint clearance (min 0.6mm)))
```

- Stitch pours to the ground plane with vias every 5 to 15 mm (vary the
  spacing), at every corner and finger end, and tighter near RF: λ/20, about
  3 mm at 2.4 GHz in FR-4. Two ground planes: a grid no coarser than 10 mm.
  A stitching via is a plain via on the GND net inside the zones; after
  refill it must not show as `via_dangling`.
- Keep `(island_removal_mode 0)` so islands are removed. After filling, look
  at the plot for thin fingers: add a via at the tip or cut the outline back.
- Fill with `kicad-cli pcb drc --refill-zones --save-board` and look at each
  plane layer as a picture: every fast trace over unbroken copper for its
  whole length, no narrow neck carrying the return of a group of signals.

Sources: [layout grounding notes](../../../sources/layout/grounding.md),
[routing technique notes](../../../sources/routing/technique.md) (calculations),
[KiCad 10 headless notes](../../../sources/routing/kicad-10-headless.md).

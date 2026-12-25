# Fanout, escape routing and vias

How to get tracks out of fine-pitch parts, which via sizes to use, via-in-pad,
stubs, and when teardrops matter.
Read before routing any QFN, BGA or fine-pitch QFP, and when setting via sizes.

## Via sizes and fab limits

- Check depth-to-diameter feasibility for the actual drilled span and via
  technology. Record the selected fab's aspect-ratio convention and whether
  its diameter means production tool or finished plated hole; pad diameter
  is different. Minimum drill alone does not prove the chosen stackup can be
  plated. Confirm blind, buried and laser-via restrictions separately.
  [Drill and via limits](../../../sources/testing/primary-sources.md#drilled-holes-vias-and-hole-classification).
- Example starting through-via geometry: 0.3 mm drill / 0.6 mm copper pad.
  Qualify it against the selected service, drilled span, annular ring and
  current/thermal requirements. Choose dense-escape dimensions from the actual
  land pattern and clearances below; pitch alone does not determine the via.
  See [via current and drop](../layout/power-distribution.md#vias).
- Design at least one step above the fab's minimum; the minimum is where
  yield and price start to go. Published minimums seen on 2026-10-04 (confirm
  on the live page before relying on them):

| Fab | Track/space (1 oz) | Min drill | Annular ring |
|---|---|---|---|
| JLCPCB 1 to 2 layers | 0.10/0.10 mm | 0.3 mm via | 0.13 mm |
| JLCPCB 4 layers and up | 0.09/0.09 mm | 0.15 to 0.2 mm | 0.10 mm |
| PCBWay (standard) | 0.127/0.152 mm | 0.2 mm | 0.15 mm |
| OSH Park 2 layers | 0.152/0.152 mm | 0.254 mm | 0.127 mm |
| OSH Park 4 layers | 0.127/0.127 mm | 0.254 mm | 0.10 mm |

- A comfortable default for a board with no fine pitch: 0.2 mm track, 0.2 mm
  clearance, 0.3/0.6 mm vias. Go finer only where a footprint forces it, with
  a net class or area rule for that region.

## Escaping fine-pitch parts

Check actual land and via geometry against the selected fabrication rules
before placement. For circular lands of diameter `d` on square pitch `p`, a
track of width `w` needs `w + 2c <= p - d`, where `c` is copper clearance.
A via centered between four lands needs `D_via + 2c <= sqrt(2)*p - d`,
where `D_via` is its copper capture-pad diameter on the examined layer.
Check annular rings, drill/hole spacing, mask and inner-layer antipads
separately. These local necessary checks do not prove complete escape or a
layer count. Keep the approved land pattern; do not shrink it to make routing
finish. [Geometry and its limits](../../../sources/testing/primary-sources.md#bga-escape-geometry).

- For rectangular lead pads, leave along the long axis at the outer end; keep
  the track no wider than the pad (0.2 to 0.25 mm on 0.5 mm pitch). Spread
  out only after clearing the package outline.
- Compute the available channel from actual land width and required
  clearance; pitch alone does not establish what fits. When a row blocks the
  required track, use an admissible escape around it or onto another layer.
- BGA, full array (TI SPRACA4; the 1.0 mm row from AMD UG583 and common
  practice; illustrative examples subject to actual package and fab rules):

| Pitch | Via (pad / hole) | Track and space | Method |
|---|---|---|---|
| 1.0 mm | 0.5 to 0.6 / 0.25 to 0.3 mm | 0.15 mm for one track between pads, 0.1 mm for two (UG583) | dog-bone through vias |
| 0.8 mm | 0.45 / 0.2 to 0.25 mm | 0.1 to 0.125 mm | dog-bone through vias |
| 0.65 mm | 0.4 / 0.2 mm | 0.1 mm, a track only between every other via | dog-bone, else microvias |
| 0.5 mm and less | 0.25 / 0.125 mm | 0.075 mm | microvias, via-in-pad (HDI) |

  Treat roughly two rows per routing layer as a starting heuristic only
  where the ball map and permitted geometry support it. Depopulated via
  channels can reduce the layer demand. Verify the completed escape; neither
  this heuristic nor the table establishes a required layer count.
- After the escape, return to the class width (impedance width for
  controlled nets) within a few mm.

## Via-in-pad

- A plain via in a pad wicks solder away and starves the joint, and on a
  small passive can tombstone it. Use a dog-bone (short track to a via
  outside the pad) unless the pitch forces via-in-pad.
- Via-in-pad must be filled and plated over (resin fill, capped). It costs
  extra at most fabs below 6 layers (JLCPCB fills holes up to 0.5 mm). Say it
  in the fab notes; KiCad's Gerbers do not carry it.
- Keep plain vias near pads tented and far enough from the pad that mask
  separates them (JLCPCB will not ink-plug a via within 0.35 mm of a pad).

## Decoupling capacitors and thermal pads

- Mount decoupling capacitors as
  [layout/power-distribution.md](../layout/power-distribution.md) says (a via
  at each pad, own vias, the face nearest ground). Place those capacitors and
  their vias before routing anything else near the IC, so no track pushes
  them away.
- Exposed-pad thermal vias: pattern, drill and plugging in
  [layout/thermal.md](../layout/thermal.md); connect them solid
  ([power-routing](power-routing.md)).

## Via stubs and via count

- A through via used from L1 to L2 or L3 leaves a stub to the bottom. It
  matters only above several Gb/s (TI: keep stubs under 0.38 mm (15 mil) or
  back-drill). On 4 layers route fast pairs L1 to L4 when they must change
  layers, or keep them on L1.
- Every via on a fast net is a small discontinuity and, unless a ground via
  sits beside it, a return-path break. Count them on critical nets.

## Annular ring and teardrops

- Design annular ring 0.15 to 0.18 mm (6 to 7 mil) where there is room; that
  survives drill wander. IPC Class 2 accepts a drill breaking out of the ring
  at the track junction only when a teardrop or fillet is there.
- Teardrops matter on flex, under vibration, on thin tracks into vias and
  pads, and where the ring is at the fab minimum. On an ordinary rigid board
  with rings above minimum they are optional.
- KiCad 10 makes teardrops in the GUI only (the PCB editor's teardrop tool;
  there is no CLI or SWIG call). For a board that needs them, add them in a
  GUI session before release and refill zones.

Sources: [routing technique notes](../../../sources/routing/technique.md) (TI
SPRACA4 and SLLA414, AMD UG583, Summit Interconnect and PCBWay on annular
rings, JLCPCB, PCBWay and OSH Park capability pages),
[KiCad 10 headless notes](../../../sources/routing/kicad-10-headless.md).

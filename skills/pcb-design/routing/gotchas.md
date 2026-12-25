# Routing gotchas

The mistakes made while routing and checking a board in KiCad, the myths of
routing practice, and what to check after each kind of routing work. Read
before calling a board routed, and when reviewing routing you did not write.
Layout traps (stackup, grounding, regulators, decoupling, RF, high voltage)
are in [layout/gotchas.md](../layout/gotchas.md).

## The lynchpins

1. **A track on the plane layer.** A cross-under or an autorouted track on the
   ground layer slots the return path of everything that crosses it, and DRC
   says nothing unless a `disallow track` rule covers that layer
   ([planes-and-pours](planes-and-pours.md)).
2. **Keeping autorouter output.** Power on thin tracks, ground routed as
   tracks, the 2-layer ground plane slotted by long signal tracks, needless
   vias, tangled buses. Route every net deliberately by script; a router is
   only a throwaway routability probe
   ([scripted-routing](scripted-routing.md), [autorouting](autorouting.md)).
3. **Trusting the router's own report.** On a test board Freerouting reported
   0 violations while KiCad DRC found 7 tracks necked below the minimum width
   and a dangling stub. Only KiCad DRC on the imported, refilled board counts.
4. **Unrouted connections left behind** after an import, a session import, a
   footprint update or a "small" edit. `unconnected_items` must be 0 every
   time, and zero unconnected is not zero violations.
5. **Zones not filled, or filled before the last edit,** and islands or thin
   unstitched fingers left in them. An outline with no `filled_polygon` is no
   copper. Refill (`--refill-zones --save-board`) before DRC and every export,
   then look at the plane plots.
6. **Plane webs lost between pins.** At KiCad's default 0.5 mm zone clearance
   a 2.54 mm header row leaves no copper between its pins: a slot exactly
   where signals cross. Give plane zones the board clearance.
7. **Net classes silently lost.** A `.kicad_pcb` opened without its
   `.kicad_pro` routes and checks with the default class: power at signal
   width, wrong clearances, no error.
8. **Power necked down.** A full-width power track narrowed at a pad, a via
   or by an autorouter, or a high-current pad on relief spokes, carries only
   what the narrowest part carries ([power-routing](power-routing.md)).
9. **A fast signal changes layers with no ground via within 1 to 2 mm**, or
   moves from a ground reference to a power reference with no capacitor
   beside the via.
10. **Differential pair asymmetry**: the gap changing along the run, vias or
    parts on one member only, a pair split around a via, test points or stubs
    on the pair ([differential-pairs](differential-pairs.md)).
11. **Copper too close to edges and holes.** Fast traces within 5h of a plane
    edge radiate; copper near the routed edge or a mounting hole fails fab
    clearance. Freerouting is told neither the copper-to-edge nor the
    copper-to-hole clearance by KiCad.
12. **The Specctra round trip rewrote the board**: every unlocked track and
    via replaced, arcs turned into straight chords, custom rules ignored.
    Keep the pre-route file and lock hand routes
    ([headless-kicad](headless-kicad.md)).
13. **A custom rule that never fires.** A condition with a typo (an unquoted
    net name, say) matches nothing and DRC stays silent. Make every new rule
    fire once, by tightening it until it reports, before trusting a clean
    DRC.

14. **A row of vias becomes a slot.** 18 bus vias in one row at 0.8 mm pitch cut
    14 mm out of both inner planes. Stagger them in two rows, about 1.15 mm or
    more between neighbors for a 0.6 mm via, and check that copper remains
    between them on every plane.
15. **Back-layer signals over a split supply layer.** On signal, ground, supply,
    signal, the bottom layer returns through the supply pours. Never run along
    a gap between two pours; cross it square; put 100 nF from supply to ground
    near where a bundle crosses.
16. **Copper under screws on inner layers.** The screw goes through the board: a
    supply pour 0.25 mm from the hole's wall is one worn hole away from a
    short to the chassis. Keep-outs per hole cover every layer.
17. **The last small edit.** One track and via added beside a finished block
    walled a ground pin off its pour. Refill, DRC, and compare all other nets'
    copper with the version before.

## Myths of routing practice

- **90° corners hurt signals.** Not below tens of GHz at normal widths. Use
  45° anyway because it is free and shorter; mind corner skew inside pairs.
- **Acid traps at every right angle.** Modern etching makes plain 90° corners
  safe; fabs still flag acute inner angles and narrow enclosed slivers, so
  avoid those.
- **Differential pairs must be tightly coupled.** Constant gap and symmetry
  matter; tight coupling only buys density.
- **Match every pair to a few mils.** Compute the budget from the edge rate
  or the vendor guide; tighter wastes space and adds meanders.
- **Teardrops everywhere.** Needed on flex, under vibration and at minimum
  annular ring; optional on ordinary rigid boards.

The physics myths (guard traces, the 3W rule, split grounds, capacitor value
ladders, the 20H rule, half-current internal traces) are answered in
[layout/signal-integrity.md](../layout/signal-integrity.md),
[layout/grounding.md](../layout/grounding.md),
[layout/power-distribution.md](../layout/power-distribution.md) and
[layout/stackup.md](../layout/stackup.md).

## Check after each kind of routing work

- **After a session import or a Freerouting probe copy**: DRC with refill; `export stats`
  minimum width and clearance against the fab; every plane layer plot for
  slots; via count; power and ground connections; footprints did not move;
  locked routes intact; no tiny segments or stubs.
- **2-layer board**: the plane side nearly solid; cross-unders short and at
  right angles; a ground via beside every ground pad; no islands.
- **Differential pairs**: impedance class from the fab stackup; nets named
  `_P`/`_N`; gap, skew and uncoupled-length rules present, proven to fire, and
  passing; ground under the whole run; vias in pairs with ground vias.
- **Currents above about 2 A**: class width or pour from the current table;
  vias counted; no necks; solid zone connection on the high-current pads.
- **Fine-pitch parts and BGAs**: tracks no wider than pads; escape vias
  outside pads unless filled via-in-pad is ordered; via and track sizes
  within the fab's limits; class width restored after the escape.
- **Before export**: refill, DRC with `--schematic-parity` when a schematic
  exists, exit code checked, plots read layer by layer.

Sources: our own boards, 2026 (items 14 to 17);
[routing technique notes](../../../sources/routing/technique.md),
[autorouting notes](../../../sources/routing/autorouting.md),
[KiCad 10 headless notes](../../../sources/routing/kicad-10-headless.md).

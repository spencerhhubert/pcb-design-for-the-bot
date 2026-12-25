# Routing methods and autorouters

What each way of routing is good for, where it fails, and the one job an
autorouter still has here. Read when choosing how to route, or before running
Freerouting or a cloud router. Scripted routing is the default
([scripted-routing](scripted-routing.md)); commands are in
[headless-kicad](headless-kicad.md).

## The verdict

- **Do not autoroute a board you will build.** Route it deliberately, net by
  net, by computing the segments and writing them into the file (or into a
  live KiCad, [../kicad/live-api.md](../kicad/live-api.md)). That is the
  default for every board, including simple ones. One practitioner running an
  LLM on KiCad reports the same rule: no Freerouting, place in small groups,
  route as buses; it costs hours to tens of hours on a board of 100 or more
  nets and can give excellent results (unmeasured, one report).
- The best boards are routed by hand under constraints, after careful
  placement. In 2026 no autorouter, classic or AI, produces a board an expert
  ships without review and cleanup. The flagship AI demo (Quilter's 8-layer
  i.MX 8M board) reached 98.4 and 98.7 % completion with human placement of
  the module, human BGA escape and 38.5 hours of cleanup.
- Completion is the wrong measure. A fully routed, DRC-clean board can still
  have broken return paths, wrong impedance, coupling and assembly problems.
  DRC checks geometry, not whether the board works.
- The work is placement and constraints. Practitioners and vendors agree that
  routers fail on configuration more than on routing: a router only honors
  what was written down, and most of what matters (return paths, loop area,
  what is noisy and what is sensitive) is never written down.

## The methods

| Method | Good at | Fails at |
|---|---|---|
| Hand routing with push and shove (KiCad, Altium, Allegro GUIs) | Everything, given skill and time | Speed; the GUI router is not reachable headlessly in KiCad 10 |
| Guided routing (Altium ActiveRoute, Xpedition sketch routing) | Buses along a topology you draw | Not in KiCad; places no vias, no power strategy |
| Classic batch routers (Freerouting, Allegro PCB Router (ex-Specctra), PADS) | Fast completion on simple low-speed boards; feasibility checks | Diff pairs, length matching, return paths, power, plane integrity, via count; results vary between runs |
| Topological routers (TopoR, Altium Situs) | Fewer vias, any-angle routes, odd outlines | Heavy setup; evidence is mostly vendor claims (one independent 2017 TopoR trial on a small board) |
| AI and cloud routers (Quilter, DeepPCB, Flux Auto-Layout, Allegro X AI) | High completion on dense digital boards when constraints are complete | Opaque, cloud upload, cost, slow loop, constraint support narrower than it sounds; independent evidence thin |

Specifics that change the choice:

- **Freerouting**: open source, Specctra DSN in, SES out, runs offline. No
  differential pairs (the DSN pair syntax is ignored), no length or skew
  tuning, gets no copper-to-edge or copper-to-hole clearance from KiCad, can
  leave artifacts under hand-routed pairs, and treats existing tracks as
  fixed obstacles. 2.4.1 routed some boards worse than 2.2.4 (issue 872); if
  a simple board will not complete, try 2.2.4 before blaming placement.
- **Quilter**: places and routes from KiCad 10 projects. Diff pairs only at
  100 or 85 ohm, microstrip only, no multi-receiver pairs, no bus routing.
  Users report ignored net classes and a returned `.kicad_pro` that lost
  data: take only the routed `.kicad_pcb` back. Free tier designs may train
  their model.
- **DeepPCB**: KiCad plugin, public tier up to 8 layers and 1,200 airwires,
  no DDR byte-lane length matching yet. Its statistics are completion rates
  measured by the vendor.
- **TopoR**: DSN in, SES out, so it fits the same round trip as Freerouting;
  USD 2,000 to 10,000; Russian vendor (check purchase restrictions).
- Cloud routers send the board to a third party. Use one only when the design's
  owner agrees to that and to the cost, and verify its output exactly as you would
  Freerouting's.

## What an autorouter is still for

- **A throwaway routability probe.** Run Freerouting on a copy to learn
  whether a placement and layer count can complete at all, how many vias a
  net set needs, and roughly where congestion sits. If it cannot complete,
  placement or layer count is probably wrong: fix that, then route properly.
  Discard the routed copy; no track from a probe goes into the board. The
  round trip is in [headless-kicad](headless-kicad.md).
- **Nothing else.** Not for leftovers, not for slow GPIO, not on simple
  boards: routing the leftovers deliberately is what keeps buses parallel, the
  detours short and the plane layer free.

## Why not, in particular

- Power and ground: planes, pours and short wide tracks with the decoupling
  path designed ([power-routing](power-routing.md),
  [layout/power-distribution.md](../layout/power-distribution.md)).
- Switching regulator power stages, crystals, analog front ends, RF, anything
  near a mains or creepage boundary.
- Differential pairs, DDR, any net with a length or skew budget.
- A 2-layer board whose bottom is the ground plane: routers slot it with long
  tracks and put plane nets on traces.
- Routers return tangled, circuitous, mixed-pitch copper that a person or
  script then has to rip up; the cleanup costs more than routing it right.

## The probe workflow

1. Final placement; net classes, clearances and via sizes set to the fab's
   limits; planes and pours defined. Work on a copy of the board.
2. Export, run Freerouting (a few settings if useful; `--router.result_json`
   reports vias and length), import into the copy.
3. Read the result as a feasibility answer: completion, via count, which
   regions needed which layers. Run KiCad DRC on the refilled copy, not the
   router's own count, if the numbers will be quoted.
4. Delete the copy. Route the board deliberately
   ([scripted-routing](scripted-routing.md)).

Sources: [LLM-driven layout notes](../../../sources/routing/llm-driven-layout.md),
[autorouting notes](../../../sources/routing/autorouting.md),
[KiCad 10 headless notes](../../../sources/routing/kicad-10-headless.md).

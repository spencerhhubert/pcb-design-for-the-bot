# Scripted routing: how the copper should look

How an agent lays out tracks it computes itself, which is the default way to
route here: the shape of the copper, the planning before it, and the checks
that keep a long run honest. Read before drawing the first track of a board.
The order of nets is in [workflow](workflow.md), the syntax in
[headless-kicad](headless-kicad.md), live-session mechanics in
[../kicad/live-api.md](../kicad/live-api.md).

The basis is one practitioner's report of LLM-driven KiCad layout (2026-10-14),
unmeasured; the rules below are ordinary practice that it agrees with. Its
extra topics have homes elsewhere: pairs in
[differential-pairs](differential-pairs.md), return currents and plane
continuity in [../layout/grounding.md](../layout/grounding.md). The parts on
blocks, crossings and leftovers are first-hand, from several 4-layer boards laid
out and checked this way in 2026; bench results are not part of that.

## Plan before drawing

- **Place first, in small steps.** Place one part, or one small functional
  group (an IC with its decoupling, a connector with its TVS), then check it
  before the next ([../layout/placement.md](../layout/placement.md)). Routing
  quality is set by the ratsnest it starts from.
- **Write the fanout plan for every dense part before routing any net.** For
  each IC, per pin: escape direction, escape layer, via position, the channel
  the track then joins. Pins on the same bus leave in the same direction on
  the same layer, in pin order, so the tracks do not cross
  ([fanout-and-vias](fanout-and-vias.md)).
- **Assign a corridor per bus and a layer per direction.** Decide which
  layers carry horizontal and which vertical runs; a corridor is a lane with a
  width, not a gap to be found later.
- **Let the MCU's pin order set the order of the channels.** With several equal
  channels (motor drivers, ports, plugs), place them along the board in the order
  their control pins leave the MCU, and number them in firmware and on the
  silkscreen. Their lines then run as one band with no crossing. Where the plugs
  must be in another order, cross once, at the far end, at right angles on the
  other layer.
- **Give the board the room the copper needs.** When a corridor does not fit,
  making the board 5 mm larger costs less than squeezed supplies and another
  round of rerouting; check the price tier first
  ([../fabrication/capabilities.md](../fabrication/capabilities.md)).
- **Fix widths, clearances and via sizes per net class first**
  ([power-routing](power-routing.md)): the script reads them from the
  project's classes, not from constants.

## The shape of the copper

- **Octolinear only:** every segment at 0, 45 or 90 degrees. Turns are two
  45 degree bends, not one 90 degree corner; no acute angles; no
  hand-tuned angles. A segment off the 45 degree grid is a bug in the script,
  except where a pair or an antenna feed has its own rule.
- **Buses are bundles of parallel tracks at one pitch.** All the tracks of a
  bus (a data byte, an address bus, SDIO, a display interface) share a
  layer, run in one corridor at equal center-to-center spacing, turn at the
  same place with the bend offset so spacing stays equal, and arrive in pin
  order. Pitch is the track width plus the spacing the signal needs: at
  least the fab's rule, and 3 widths center to center (2 widths edge to
  edge) on fast edges over a solid plane
  ([../layout/signal-integrity.md](../layout/signal-integrity.md)).
- **Minimize detours, above all on signal nets.** A signal track runs close
  to its Manhattan length. Have a check script report each net's routed length
  against its Manhattan length and look at the worst ones (a working heuristic
  of this skill, not a sourced limit: start by reading anything past about
  1.5 times). The fix for a long net is moving a part or changing its layer,
  not accepting the track. On a slow net a via beats a long detour; on a fast
  net count vias instead ([fanout-and-vias](fanout-and-vias.md)).
- **No stubs, no dead ends, no zero-length segments;** each track ends at a
  pad center or a via.
- **Size to the current.** Width for each power net comes from its worst-case
  current (fault or limit), and anything above about 3 A is a pour
  ([power-routing](power-routing.md),
  [../layout/power-distribution.md](../layout/power-distribution.md)). Do not
  neck a power track at a pad or via.
- **Keep the plane layer clear** of tracks and keep return paths whole
  ([planes-and-pours](planes-and-pours.md)).

## Proven blocks

- **Lay out each circuit block once, alone, and prove it.** A regulator, a motor
  driver channel, a supervisor or an MCU with its flash and crystal goes on a
  small test board of its own (a "coupon"), with the planes the real board will
  have, through DRC and a look at every layer.
- Write the block in its own coordinates (origin, turned in 90 degree steps)
  and set it down unchanged on the real board
  ([frame.py](../scripts/boardgen/frame.py) does this for boardgen). Prove it at
  two angles on the coupon.
- A block declares its extent, its ports (where each net that leaves it can be
  picked up: position and layer), and what it needs from the board: which pour
  under which part of it, how many amps, what must not run over or under it.
- Draw everything that matters inside a block by explicit tracks: hot loops,
  sense lines, crystal, fine-pitch escapes. Leave a search only plain signals.
- A clean DRC on the coupon is not a good layout. Look at the plots for short hot
  loops, nothing under the switch node, no neck in a power path.
- Repeated channels are the same block at a fixed pitch, never similar ones.

## What a search leaves behind

If a script finishes the last nets with a grid search, treat its copper as a
draft. The nets it gets are the ones the plan missed, and it can bring a net
home by any detour: one MCU's core supply pin was fed through 34 mm of thin
track and 5 vias, with DRC clean.

- Draw supplies, clocks, resets and sense lines before any search runs.
- Have the script print each net it searched, with length, vias and the direct
  distance. For the finished board that list should be short, slow and read
  line by line; the goal is an empty one.
- A hop of two short legs and two vias on a slow net is fine. Tens of
  millimeters around the board is a placement problem.

## Moving parts after routing

Adjusting placement after routing is allowed and often right: a part that
forces a detour, a bus that cannot keep its order, a connector that does not
line up. Move the part, delete only the tracks of the nets it touches (find
them by net, not by area), reroute those nets, refill zones, run DRC. Recheck
the critical clusters it sits in (regulator loop, crystal, antenna). A move
that worsens a locked critical route is not made without redoing that route.

## Check scripts

Write the checks once as reusable programs, run them after every group of
nets, and fix what they report before going on; the agent checks its own
work the same way every time. The list of checks is in
[../kicad/checks.md](../kicad/checks.md).

## Time

Expect hours, and up to tens of hours, for a board of about 100 nets or more
routed this way, against minutes for an autorouter run
([autorouting](autorouting.md)). The cost is the point: plan the work in
stages (parts, fanouts, one bus at a time), commit the board after each
stage, and tell the person waiting how long to expect before starting. For a
board of a few dozen nets, scripted routing takes much less.

Sources: [LLM-driven layout notes](../../../sources/routing/llm-driven-layout.md),
[routing technique notes](../../../sources/routing/technique.md);
our own boards, 2026 (blocks, channel order, search leftovers).

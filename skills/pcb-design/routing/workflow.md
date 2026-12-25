# Routing a board, start to finish

The order of work for routing a placed KiCad board as an agent, and the
checks between steps. Read this first when a board needs copper; it points to
the other routing files. Every net is routed deliberately, by computing and
writing the segments ([scripted-routing](scripted-routing.md)); autorouters
are not part of the order of work ([autorouting](autorouting.md)).

## Before the first track

- Routing quality is set by placement. If the ratsnest is a tangle, or a
  critical net has to cross the board, move parts before routing anything:
  connectors at edges, each circuit's parts together, decoupling capacitors at
  their pins, crystals at their IC, switching loops tight, noisy and sensitive
  circuits apart ([placement](../layout/placement.md)).
- Choose the stackup before routing, not when routing fails
  ([layout/stackup.md](../layout/stackup.md)), and write down each signal
  layer's reference plane ([planes-and-pours](planes-and-pours.md)).
- Get the fab's limits (track and space, via drill and pad, annular ring,
  copper to edge) and build net classes from them: Default for signals, a
  power class sized for current ([power-routing](power-routing.md)), one
  class per impedance target with width and gap from the fab's stackup.
- Write routing intent the classes cannot hold as `.kicad_dru` rules (plane
  layer bans, length and skew budgets, pair geometry) so DRC enforces it
  ([headless-kicad](headless-kicad.md)).
- Classify every net: which are critical (and why), which carry current,
  which are noisy, which are sensitive, which are ordinary signals.
- Place in small steps, one part or small functional group at a time
  ([placement](../layout/placement.md)); write the fanout plan for every
  dense part and the corridor of every bus before the first track
  ([scripted-routing](scripted-routing.md)).
- Write the check scripts now, or reuse the project's
  ([checks](../kicad/checks.md)).

## Route order

Route in this order; the first nets get the short, clean paths and the later
ones detour around them.

1. Differential pairs and impedance-controlled nets (USB, Ethernet, HDMI,
   LVDS, RF), each over an unbroken reference plane
   ([differential-pairs](differential-pairs.md)). Escape fine-pitch parts
   first where these nets start ([fanout and vias](fanout-and-vias.md)).
2. Clocks, crystals and fast single-ended signals (fast SPI, SDIO, RMII,
   parallel buses), with their series resistors at the driver
   ([layout/signal-integrity.md](../layout/signal-integrity.md)).
3. Sensitive analog: ADC inputs, references, feedback dividers, current
   sense. Short, away from switching nodes and clocks.
4. Switching regulator power stages and other high-current paths: short,
   wide, mostly pours
   ([layout/switching-regulators.md](../layout/switching-regulators.md),
   [power-routing](power-routing.md)).
5. Power distribution: planes and pours, the decoupling capacitor
   connections, vias to planes
   ([layout/power-distribution.md](../layout/power-distribution.md)).
6. Ground: a via to the plane at every ground pad, beside the pad.
7. Everything else: ordinary signals as parallel buses in their corridors,
   octolinear and with short detours
   ([scripted-routing](scripted-routing.md)).
8. Pours and stitching vias, then refill zones
   ([planes-and-pours](planes-and-pours.md)).

Lock each finished critical route before going on. If routing shows a part
is in the wrong place, move it, reroute only the nets it touches and recheck
its cluster; changing placement after routing is fine
([scripted-routing](scripted-routing.md)).

## Per net or group

1. Compute pad positions from the footprints and plan the path: layer,
   corridor, where it changes layer, what reference plane it sits over.
2. Write the segments and vias ([headless-kicad](headless-kicad.md)).
3. Run DRC with `--refill-zones`. Fix every new violation before the next
   group; errors compound and a later fix moves earlier copper.
4. Run the check scripts and plot the layer and look at it.

## Done means

- DRC `unconnected_items` is 0 and `violations` is empty or each one is
  written down with its reason.
- Every copper layer was looked at as a picture with the checks in
  [gotchas](gotchas.md).
- Zones are filled in the saved file; `export stats` shows no track or gap
  below the fab's limit.
- Critical routes are locked; the generator or the routed board is committed.
- The check scripts pass on the saved, refilled board.

Time: scripted routing of a board of about 100 nets or more takes hours to
tens of hours; plan it in stages and commit after each
([scripted-routing](scripted-routing.md)).

Sources: [routing technique notes](../../../sources/routing/technique.md),
[autorouting notes](../../../sources/routing/autorouting.md),
[LLM-driven layout notes](../../../sources/routing/llm-driven-layout.md); the reasons behind
the order are sourced in `sources/layout/`.

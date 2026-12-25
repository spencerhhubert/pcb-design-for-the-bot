# Placement

How to floorplan a board and place its parts before routing. Read at the start
of every layout: placement decides most of what the other layout files care
about, and a bad floorplan cannot be rescued by routing.

## Order of work

1. **Mechanical first.** Board outline, mounting holes, and every part whose
   position the enclosure or the user fixes: connectors, switches, buttons,
   LEDs, displays, antennas, heatsinks, sensors that must see the outside.
   Check them in 3D against the enclosure and the cable bend room, then lock
   them.
2. **Stackup next** ([stackup.md](stackup.md)): know which layer is the
   unbroken ground plane before placing anything else.
3. **Floorplan by function.** Draw areas for power entry and protection,
   switching regulators, motor/servo/LED power, MCU and digital, radio,
   analog and sensors, and I/O. Arrange them so signals flow one way
   (connector, conditioning, processing, output) and no fast or high-current
   path has to cross an area it does not belong to.
4. **Critical clusters**, each tight around its IC: switching regulator power
   stage ([switching-regulators.md](switching-regulators.md)), crystal, radio
   module or RF chain ([rf.md](rf.md)), interface protection and filters
   ([emc-esd.md](emc-esd.md)), current-sense shunts.
5. **Decoupling caps** at the pins they serve
   ([power-distribution.md](power-distribution.md)).
6. **Everything else**, then route. When routing forces a move, recheck the
   critical clusters.

## Placing as an agent

- **One part, or one small functional group, at a time** (an IC with its
  decoupling and crystal, a connector with its TVS and filter, one
  regulator cell). Place it, check overlap, courtyards, distances and pin
  order against the ratsnest, then go on. Placing everything in one pass
  hides the mistakes that show up only when the next part has nowhere to go.
- **Placement is not final until routing is.** Moving a part after routing is
  acceptable when it shortens nets, straightens a bus or frees a channel;
  the procedure (reroute only the nets it touches, recheck its cluster, refill
  zones, DRC) is in
  [../routing/scripted-routing.md](../routing/scripted-routing.md).
- **Plan the escape while placing:** leave each dense part's fanout channels
  and the corridor of every bus it feeds
  ([../routing/fanout-and-vias.md](../routing/fanout-and-vias.md)).

## Floorplan rules

- **All external connectors on one edge or one corner** when the board has
  fast logic and no metal enclosure. A voltage between two cable attachment
  points drives the cables as an antenna; about 1 mV at radiated-emissions
  frequencies can fail a test. If connectors must sit on opposite edges, keep
  fast circuits out of the space between them.
- **Interface strip.** Put each connector's TVS, filters, ferrites and chokes
  in a strip along that edge, subject to its
  [protection topology](../schematic/protection.md#esd-on-connectors), with no
  unrelated ICs in the strip. Put the device that
  drives or receives a connector's signals within about 2 cm of it. Keep
  unrelated parts and traces about 2 cm away from I/O connectors and their
  traces, and never route an unrelated trace between a connector and its
  device.
- **Power entry with the heavy loads.** Input connector, fuse, reverse
  protection, TVS, bulk capacitor and the first regulator together, near the
  edge and near the high-current loads (motor drivers, servo headers, LED
  outputs). At DC and low frequency, return current spreads through the
  plane along the path of least resistance; placement is how you keep amps of
  motor current from flowing under the ADC, crystal or radio.
- **Separate noisy from quiet by distance, never by cutting the ground
  plane.** Noisy: switching regulators, motor drivers, high-current
  switching, fast buses. Quiet: crystal, ADC inputs, references, sensors,
  antenna. Put the noisiest parts in the middle of their own area, away from
  board edges and connectors.
- **Mixed-signal.** The ADC (or any part linking analog and digital) sits on
  the boundary; analog traces stay in the analog area on every layer, digital
  traces in the digital area ([grounding.md](grounding.md)).
- **Radio** at a board edge with its antenna area overhanging or at the edge,
  far from switching inductors, USB, crystals, displays, batteries and metal
  screws ([rf.md](rf.md)).
- **Heat.** Spread hot parts out; keep electrolytics, crystals, temperature
  and humidity sensors, voltage references and batteries away from them
  ([thermal.md](thermal.md)).
- **Small loops by placement.** Every cap beside the pin it serves; every
  IC supply and ground pin with a via to its plane at the pad; input cap,
  switch and output cap of a converter in one compact cell.
- **Leave routing room.** Keep escape channels around dense ICs. Do not line
  up vias or through-hole pins so their plane clearances merge into a slot
  under signals (a header row, a QFN breakout via ring).

## Assembly and mechanics

- **One side if possible.** Single-sided placement is cheaper and reflows
  once. If both sides are needed, keep the bottom to small passives.
- **Rotate in 90 degree steps.** Align same-type parts in rows; give polarized
  parts (diodes, LEDs, electrolytics, ICs) a common orientation where it costs
  nothing, with polarity marks in silk visible outside the body.
- **Edges and flex.** Keep parts at least 3 mm from board edges and 5 mm from
  V-score or break-tab lines. Orient MLCCs with their long axis parallel to
  break lines, and keep them away from mounting holes and from connectors
  that get pushed: board flex cracks them, and a cracked MLCC can short.
- **Courtyards** must not overlap. Leave iron and rework access around
  fine-pitch parts and connectors; do not hide fine-pitch joints behind tall
  parts.
- **Mounting holes.** Keep copper and parts outside the screw head or washer
  footprint plus margin (an M3 washer is 7 mm across: keep out at least 4 mm
  radius from the hole center; an M2.5 washer is 6 mm and a 5 mm hex standoff
  2.9 mm to a corner: at least 3.25 mm; check the actual hardware). That
  includes pours, on both sides: solder mask under a tightened metal standoff
  is not insulation. Use a copper rule area per hole on every layer, inner
  ones included (the screw passes through them), because without one DRC passes
  a pour that runs under the hardware or up to the hole. Whether the
  hole is plated and grounded is an EMC decision ([grounding.md](grounding.md)).
- **Support beside every push.** Each plug, button and module socket pressed by
  hand needs a standoff nearby, or the board bends at every use and MLCCs near
  it crack ([../parts/connectors.md](../parts/connectors.md#a-board-stacked-on-another-board)).
- **Look at the board in use:** the USB plug of a fitted module, the bend of
  each cable, a hand on the reset button. Keep parts and other cables out of
  those paths.
- **Connectors that take cable force** are through-hole or have mechanical
  anchor tabs, sit at an edge, and have the mating direction clear of other
  parts and of the enclosure.
- **Debug access.** Programming/debug pads or header (SWD, JTAG, UART), boot
  and reset buttons, and a test point on every rail and key signal, all
  reachable after assembly. On fast or RF lines, put test pads in line, not
  on stubs.
- **Silkscreen.** Readable reference designators, pin 1 marks, and connector
  function and polarity labels.

Sources: our own boards, 2026 (supports, inner layers under screws);
[research notes](../../../sources/layout/placement.md),
[LLM-driven layout notes](../../../sources/routing/llm-driven-layout.md)
(small-step placement, moving parts after routing)

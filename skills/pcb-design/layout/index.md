# Board layout

The physics of placing and connecting parts on a board: what to decide, in
what order, and what to check. Read this page first, then the files the board
needs, in this order.

1. [placement.md](placement.md): floorplanning by function and signal flow,
   connectors and mechanics first, what goes near what, assembly.
2. [stackup.md](stackup.md): 2, 4 or 6 layers, layer assignment, the reference
   plane every signal needs, controlled impedance.
3. [grounding.md](grounding.md): where return current flows, one solid plane,
   mixed-signal partitioning, layer changes, stitching, pours, shields.
4. [power-distribution.md](power-distribution.md): decoupling, bulk, pours,
   trace and via current, voltage drop, hot-plug spikes, motors and LEDs.
5. [switching-regulators.md](switching-regulators.md): hot loops, input caps,
   switch nodes, feedback routing, LDO heat.
6. [signal-integrity.md](signal-integrity.md): rise time, critical length,
   termination, crosstalk, crystals, clocks, analog inputs.
7. [emc-esd.md](emc-esd.md): why boards fail EMC, connectors and filtering,
   TVS placement, what compliance a board can claim.
8. [rf.md](rf.md): module antennas, chip antennas, 50 ohm feeds, matching,
   coexistence, module certification.
9. [thermal.md](thermal.md): copper and vias as heatsink, hot-part placement.
10. [high-voltage.md](high-voltage.md): mains, creepage and clearance, slots,
    input protection, safety claims.
11. [gotchas.md](gotchas.md): the checks to run before calling a layout done.

The act of routing (order of work, scripted routing, fanout, pairs, KiCad commands,
the autorouting verdict) is in [routing/workflow.md](../routing/workflow.md); the files
here give the reasons it follows.

Sources for all of these are in `sources/layout/` at the repository root;
agents designing boards do not need to read them.

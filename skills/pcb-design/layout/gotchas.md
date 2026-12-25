# Layout gotchas

The mistakes that catch people, and what to check, by circumstance. Read
before calling a layout done; each line points to the file with the reasoning.
Routing checks (zone fills, DRC, layer-change vias, autorouter output) are in
[routing/gotchas.md](../routing/gotchas.md).

## Always check

- **Return paths.** Export each plane layer as an image and overlay the fast
  nets. No fast trace crosses a slot, split, island boundary, or merged
  via-clearance gap ([grounding.md](grounding.md)).
- **Fast nets live next to ground.** Clocks, USB, RF, SDIO and fast SPI run on
  the layer adjacent to the ground plane, not on a layer that references a
  power pour ([stackup.md](stackup.md)).
- **Decoupling caps** sit at their pins with a via at each pad, not at the end
  of a trace ([power-distribution.md](power-distribution.md)).
- **The stackup in the board file matches the fab's named stackup**, and
  impedance widths were computed from it.

## When the board has...

**A switching regulator**
- Input cap (boost: output cap) on the same layer, at the pins, no vias in
  the hot loop; layout matches the datasheet example
  ([switching-regulators.md](switching-regulators.md)).
- SW copper minimal; no sensitive trace under or beside SW or the inductor on
  any layer.
- FB divider at the FB pin; sense trace from the output cap, away from SW.
- Filtered and unfiltered copper do not overlap on any layer.

**A cable-fed power input**
- Electrolytic or polymer bulk at the input connector, not ceramics only, and
  a TVS. Plugging a ceramic-only input into a supply can spike it to 2 to 3
  times the supply voltage and kill the regulator.

**Motors, servos, LED strings or other amps**
- Trace and pour widths sized for current and for voltage drop; vias at least
  one per amp; inner copper may be only 0.5 oz.
- The heavy current's path from connector to load does not pass under the
  MCU, ADC, crystal or radio.
- Bulk capacitance at the loads.

**A radio module or antenna**
- Antenna at the edge or overhanging; keep-out on **all** copper layers,
  inner ones included; nothing metal within about 15 mm
  ([rf.md](rf.md)).
- Buck inductors, USB, crystals and displays kept away from the antenna.
- Pi matching pads on any custom antenna feed.

**A crystal**
- Next to its pins, no vias, nothing routed under it on any layer, away from
  switching parts and the board edge
  ([signal-integrity.md](signal-integrity.md)).

**External connectors**
- All on one edge if possible; TVS at the connector, routed connector to TVS
  to IC with no stub, ground via at the TVS pin
  ([emc-esd.md](emc-esd.md)).
- Shells and shields bonded to ground at the connector, never floating.
- No unrelated traces between a connector and its interface IC.

**An ADC or sensitive analog**
- One ground plane; analog area and digital area kept apart by placement and
  routing discipline; ADC AGND and DGND both to the plane at the ADC
  ([grounding.md](grounding.md)).

**Hot parts**
- Thermal vias under exposed pads, connected solid (no spokes), and copper
  that is not sliced by traces ([thermal.md](thermal.md)).
- Electrolytics, crystals and sensors away from heat.

**Mains or high voltage**
- Creepage and clearance measured on every layer, around slots, vias and part
  bodies; slots at least 1 mm wide; mask not counted as insulation
  ([high-voltage.md](high-voltage.md)).
- Fuse first, in the line conductor; barrier parts rated for reinforced
  insulation where a user can touch the low-voltage side.
- Nobody calls the board certified.

## Traps that look fine on screen

- A power island on L3 creates a slot under the L4 traces that reference it.
- Clearances around a dense via field or a header row merge into a slot in the
  ground plane exactly where signals cross.
- An antenna keep-out drawn only on the top layer, with a ground pour under
  it on an inner layer.
- A ground pour finger connected at one end only: an antenna, not a ground.
- Switching fab or stackup without recomputing impedance widths.
- Separate AGND/DGND planes copied from an old app note, with signals routed
  across the gap.
- Thermal-relief spokes on an exposed pad, thermal vias or a power pad.
- A test point on a stub of an RF or fast line.
- MLCCs perpendicular to a V-score or beside a screw hole: they crack.
- A connector placed on the bottom side with its pinout mirrored.

Sources: [research notes](../../../sources/layout/gotchas.md)

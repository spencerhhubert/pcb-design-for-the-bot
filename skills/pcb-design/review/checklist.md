# Pre-order checklist

The release gate: what to tick before ordering a board, from schematic to
order, then what applies to a revision and to a cable. Run it at every review
gate ([process.md](process.md)); each section links to the docs that explain
its items.

**Every box needs a file, a number or a picture behind it,** never memory. A box
that cannot be ticked goes in the release note with its reason. A box that does
not apply is struck out, not ticked.

## Schematic: general ([../schematic/structure.md](../schematic/structure.md), [../schematic/erc.md](../schematic/erc.md))

- [ ] Datasheet of every IC, module and power part on file from its maker, with its quirk list
      ticked off against the schematic ([../parts/datasheets.md](../parts/datasheets.md)).
- [ ] ERC clean at all severities; every exclusion reviewed, with a written
      reason.
- [ ] Every IC pin checked against its datasheet pin table, for the package
      being bought.
- [ ] Every symbol matches the chosen package; every symbol has the right
      footprint; parity clean.
- [ ] Compared item by item with the vendor's reference or dev-kit schematic,
      each missing part explained; errata read.
- [ ] No hidden power pins; every IC supply pin on the intended rail.
- [ ] Net names checked for near-duplicates and single-pin nets.
- [ ] Every value has a datasheet, a calculation or a reference design behind
      it.
- [ ] Title block with name, revision, date; notes for calculations, straps,
      addresses, do-not-substitute parts. No note, description or datasheet link
      left from an earlier version.

## Schematic: power ([../schematic/protection.md](../schematic/protection.md))

- [ ] Input voltage range, transients and the wrong adapters that fit the plug
      written down; every part on the input rated above the TVS clamping voltage
      and hot-plug overshoot.
- [ ] Fuse or current limit at the input, compared with what the supply can
      deliver into a short; reverse polarity handled.
- [ ] Inrush within what the source tolerates and the slew limits of the parts;
      if the board must not be plugged in live, it says so.
- [ ] Trip and re-arm windows of every cutoff clear of the normal range, with
      tolerances.
- [ ] Power tree done, per rail: source, worst-case load against rating with
      peaks (radio transmit, motor stall), dropout at lowest input, dissipation.
- [ ] Every regulator: correct fixed or adjustable variant, feedback divider
      computed with the datasheet's Vref, enable driven, output capacitor type
      and ESR as the datasheet requires, inductor saturation above peak current.
- [ ] Capacitor voltage ratings (above the clamp where a TVS protects them) and
      effective capacitance after DC bias
      ([../parts/passives.md](../parts/passives.md)).
- [ ] No two supplies tied directly; a power mux or ideal diode joins each
      second source; no back-feed into USB VBUS.
- [ ] Motors and servos: where their returned energy goes.
- [ ] Hot plug, and every comparator that switches a load: simulated at its
      corners and checked by hand
      ([../simulation/index.md](../simulation/index.md)), or the reason not to.
- [ ] Power outputs leaving the board current-limited.

## Schematic: MCU and signals ([../schematic/mcu-support.md](../schematic/mcu-support.md), [../schematic/signals.md](../schematic/signals.md))

- [ ] Decoupling on every supply pin per datasheet; VDDA, VBAT, VCAP and
      similar pins handled.
- [ ] Every reset, enable and strap pin at a defined level at reset, through a
      fitted resistor, with nothing attached that can pull it the wrong way;
      ESP32 GPIO12 and ESP32-S3 GPIO45 not pulled high on 3.3 V-flash modules.
- [ ] No actuator on a strap pin or a pin that toggles at boot; outputs that must
      stay off during reset held off by resistors (MOSFET gates, driver enables,
      chip selects).
- [ ] Crystal load capacitors computed from CL and stray capacitance, C0G.
- [ ] TX to RX, SWDIO/SWCLK, SPI directions, active-high/low enables checked
      pin by pin on both datasheets.
- [ ] Pull-ups on every open-drain line; I2C pull-up value suits speed and
      bus; I2C addresses unique.
- [ ] Level table: for every link between chips, modules or boards, worst-case
      high and low at the receiver with every pull and series resistor counted,
      against its limits. Host header pins traced on the host's own schematic.
- [ ] MOSFET gates: voltage at the gate against highest threshold when on and
      lowest when off.
- [ ] Unused pins handled per datasheet; no floating CMOS inputs.
- [ ] Flyback diodes on inductive loads, oriented correctly.

## Schematic: connectors and USB ([../schematic/usb.md](../schematic/usb.md), [../parts/connectors.md](../parts/connectors.md))

- [ ] USB-C: separate 5.1 kohm on CC1 and CC2; VBUS capacitance 10 uF or
      less; D+/D- not swapped, both receptacle pairs joined; series resistors
      per MCU.
- [ ] ESD protection at every touchable connector, pinout of each array
      checked; leakage counted on high-impedance lines.
- [ ] Every board-to-board or cable connection checked pin 1 to pin 1,
      straight or mirrored on purpose, bought cables included.
- [ ] No plug fits a wrong socket on this board; power connectors rated for the
      current at your wire gauge and pin count.
- [ ] Each off-board signal group has a ground pin.
- [ ] Every connector is keyed, or harmless when reversed; `+`, `-`, voltage, pin 1 and each pin's
      function printed beside it.
- [ ] Every cable can be bought finished, or as pre-crimped wire
      ([../parts/easy-wires.md](../parts/easy-wires.md)), or its harness is drawn.

## Parts and BOM ([../parts/selection.md](../parts/selection.md), [../parts/footprints.md](../parts/footprints.md))

- [ ] Every part in stock where it will be bought, with margin, checked the day
      of the order; Active lifecycle; ICs from authorized sources; full MPN with
      the correct suffix; assembler part numbers in symbol fields.
- [ ] No assembler number on two different values.
- [ ] Extended-part count known and accepted.
- [ ] Every footprint verified against the exact part's datasheet: pad count,
      pitch, pin 1, view direction; three-pin part pin order matches the symbol.
- [ ] Exposed pads: net, paste segmentation, vias clear of the paste.
- [ ] Polarity conventions (tantalum band, LED marks) match footprints.
- [ ] Resistor power and voltage, capacitor voltage and dielectric, inductor
      saturation current within limits with margin.
- [ ] Alternates noted for single-source parts; every swap since the last review
      rechecked as a new part.

## Layout ([../layout/gotchas.md](../layout/gotchas.md))

- [ ] The fab's rules set in DRC before routing
      ([../fabrication/capabilities.md](../fabrication/capabilities.md)); the
      board's stackup is the fab's named stackup
      ([../layout/stackup.md](../layout/stackup.md)).
- [ ] Connectors on one edge or a reason; mounting holes and their keepouts
      placed right after the outline.
- [ ] Each plane layer exported and looked at: no fast trace over a gap, slot or
      row of merged clearances ([../layout/grounding.md](../layout/grounding.md)).
- [ ] Decoupling at the pins with a via at each pad
      ([../layout/power-distribution.md](../layout/power-distribution.md));
      switching regulators match the datasheet layout, feedback taken from the
      output capacitor
      ([../layout/switching-regulators.md](../layout/switching-regulators.md)).
- [ ] Heavy current does not pass under the MCU, ADC, crystal or radio.
- [ ] TVS placement matches the interface's
      [protection topology](../schematic/protection.md#esd-on-connectors), with
      a ground via at its pin.
- [ ] Antenna keepout on every copper layer; crystal clear of vias and foreign
      tracks ([../layout/placement.md](../layout/placement.md)).
- [ ] Mains or high voltage: creepage and clearance from the product standard,
      measured on every layer
      ([../layout/high-voltage.md](../layout/high-voltage.md)).

## Routing ([../routing/gotchas.md](../routing/gotchas.md))

- [ ] Every net routed deliberately, critical nets first and locked; every net a
      search finished has been read.
- [ ] Zones refilled and the board saved, then DRC from the command line on that
      file, with its `.kicad_pro` beside it: no violations, 0 unconnected,
      parity clean ([../kicad/checks.md](../kicad/checks.md)).
- [ ] No track on a plane layer; crossings of split supply pours short, square
      and bridged.
- [ ] Power widths from the current table; one via per amp; no necks at pads.
- [ ] A ground via within 1 to 2 mm of every fast signal's layer change.
- [ ] Pairs: impedance class from the fab's stackup, gap and skew; every custom
      rule has been made to fire once.
- [ ] Thermal reliefs on pads joining pours, solid on power and thermal pads; no
      open vias in solder pads; no unintended islands.
- [ ] The project's check scripts pass on the saved board: angles, detours,
      widths, stubs, copper near mounting holes, domain gaps.

## Silkscreen

- [ ] Text at least 1.0 mm high with 0.15 mm lines, off pads, holes and the
      outline; designators readable, not under parts.
- [ ] Pin 1 and polarity marks outside part bodies, visible after assembly.
- [ ] Connector functions, power input voltage and polarity labeled; warnings
      where they are read (`POWER OFF TO PLUG`).
- [ ] Hand-fitted parts that share a footprint but not a function (two
      regulator modules of different voltages) say on the silkscreen which
      goes where, inside the outline where it is read while fitting; a
      plug-in module's orientation is marked by more than a pin-1 dot.
- [ ] Board name, revision and date; serial/notes box.

## Mechanical ([../kicad/mechanical.md](../kicad/mechanical.md))

- [ ] Outline dimensions and corner radii as drawn; price tier considered.
- [ ] Mounting holes sized for the screw, with keepouts for heads, washers and
      standoffs on both sides and every inner layer, measured on the filled
      board.
- [ ] A support near every socket, plug and button pressed by hand.
- [ ] Connectors at the enclosure openings; heights and mating clearance checked
      in 3D against the enclosure or host, with plug, latch and cable in place.
- [ ] Stacked boards: socket height, standoff and pin insertion add up at both
      ends of their tolerance.
- [ ] MLCCs and fragile parts clear of V-cuts, tabs, rails and screws.

## Bring-up insurance, rev A ([../bring-up/design-for-bring-up.md](../bring-up/design-for-bring-up.md))

- [ ] Test points on every rail, every isolated ground and key signals,
      labeled; ground points for probes.
- [ ] UART console, programming or debug connector, RESET and BOOT buttons.
- [ ] Links to isolate rails and sections; power LED; heartbeat LED.
- [ ] Unfitted footprints where a value or connection is uncertain; a jumper where someone must
      choose between two circuits, with its default and its no-cap state printed.
- [ ] First order of a design: every GPIO and control pin reaches a header, pad or part a wire can be
      soldered to; what could not is written down.
- [ ] Every question the simulation could not settle has a place to measure it and a safe default.
- [ ] First-power plan written: current-limited supply, limits from this
      circuit, each supply path tested alone.

## Fabrication outputs ([../fabrication/outputs.md](../fabrication/outputs.md))

- [ ] Outputs generated in one pass from the final, committed board, zones
      refilled; a rebuild gives the same files.
- [ ] Gerbers viewed one layer at a time in an independent viewer; outline,
      drills, mask openings, mask webs, silkscreen and planes checked.
- [ ] Layer count, paste layers, drill and map files present; one known
      dimension measured against the drawing.
- [ ] Finish in the job file, fab notes for every non-default option and the
      order form all agree; IPC-D-356 netlist included.

## Assembly ([../fabrication/assembly.md](../fabrication/assembly.md))

- [ ] Position file in mm with JLCPCB column names; every part's rotation and
      origin measured against the assembler's footprint, none unverified; bottom
      side checked.
- [ ] Polarity compared by pin name, not number.
- [ ] BOM grouped by part number, designators listed individually, DNP
      excluded; BOM, position file and fitted parts are the same set.
- [ ] Every polarized part and connector looked at in the assembler's placement
      preview, zoomed in.
- [ ] List of parts fitted by hand, with orientation.
- [ ] Rails, fiducials and tooling holes as the service requires; rails counted
      in the size tier; panel gaps for overhanging connectors.

## Order

- [ ] Quantity small for a first run, a changed BOM or a new assembler.
- [ ] Thickness, outer and inner copper, finish, colors, impedance and via
      filling as intended; layer count matches the files.
- [ ] Electrical test on; production-file and placement confirmation on, with
      someone there to answer within their time limit; order-number placement
      chosen.
- [ ] Every cart line read back: file name, revision, quantity, options; no
      stale line.
- [ ] Revision label new if any copper changed since the last order.
- [ ] After upload: production files compared with yours.

## Changing a board someone else answers for ([revising.md](revising.md))

- [ ] Their stated plans for these changes read and followed; their open
      branches checked; the method asked about when not settled.
- [ ] New copper matches the board's conventions: power feeds at least as
      wide as the path they join, short direct tracks, no loops or detours.
- [ ] Straps set through fitted resistors; no rails on neighboring
      hand-soldered or socket pins.
- [ ] Removed options deleted, not left as DNP alternatives.
- [ ] Only what was meant to change changed: netlist, other nets' copper,
      footprint attributes, position file.
- [ ] Renders show a body for every fitted part.
- [ ] They reviewed the diff before the order, and know what was ordered.

## Cables

Any cable you have made for the board goes through the gate at the end of
[../parts/wire-harnesses.md](../parts/wire-harnesses.md#before-you-send-it).

Sources: [review notes](../../../sources/review/checklists-and-threads.md);
our own boards, 2026.

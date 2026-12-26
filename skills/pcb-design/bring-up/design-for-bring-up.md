# Designing for bring-up

What to put on a first-revision board so it can be powered in stages,
measured, programmed and fixed without a respin. Read while drawing the
schematic of any new board, and again before freezing the layout.

## Assume revision A has mistakes

Budget for diagnosis and a possible revision. Make early-board faults easy
to isolate and practical to correct. Retain access needed for production
acceptance, recovery and service when removing prototype-only features.

## Nothing out of reach on the first order

The first order of a design is there to be measured and, if it has a mistake, saved with
a wire. A pin that ends under a chip cannot be saved.

- **Every MCU pin reaches something you can solder to.** Bring unused GPIO to a 2.54 mm
  header, at least to labeled pads, with 3.3 V and ground beside them. A wrong or missing
  signal can then move to a spare pin with a wire and a firmware change. Leave out only
  the pins the datasheet reserves (flash, crystal).
- **The same for every other chip's control pins:** enable, sleep, mode, fault, address,
  chip select, sense. A pin tied straight to a rail under a QFN is fixed for good; tied
  through a resistor or 0 ohm link, it can be changed.
- Route each such net through a pad, via or resistor on the outer copper at least once,
  where a soldering iron fits.
- Give spare channels the same: the unused gate of a buffer, the second half of an op amp
  or driver (its inputs still tied as the datasheet says).
- When there is no room for all of it, order the list by what is least certain, and say on
  the schematic what was left unreachable.
- Take it off again in a later revision, once the design is proven, where space, cost, noise or
  tampering matter.

## Power in stages

- Provide deliberate isolation/current-measurement access for major power
  sections where useful. Size links for actual current and dissipation;
  preserve regulator feedback, output capacitance and stability when opened.
  Decide which side remains powered and how to prevent backfeeding.
- Provide injection access only with an isolation plan and documented
  voltage/current limits for every connected device, including inactive
  rails. An input after protection bypasses that protection; it is not an
  interchangeable normal-power connection. See
  [power-test preparation](../testing/power-and-interfaces.md) and
  [fault-localization limits](../testing/fault-localization.md).
- **A test point on every rail**, labeled with net name and voltage in
  silkscreen, and a power LED on the main rail (on a removable link for
  low-power boards, since it draws current). Every isolated ground gets a pad
  too, or nothing on its side can be measured.
- A 5 mohm 2512 shunt as the link in a supply path isolates the section when
  removed and measures its current when fitted.

## Ground for probes

- Several ground points spread over the board: corners, next to switching
  regulators, next to analog test points. A scope probe's ground lead must be
  short to measure ripple or edges.
- Give ground test points a different shape from signal ones (for example
  angled loops for ground, straight for signals; square pads for reset and
  enable, round for the rest) so they are recognizable without the schematic.

## Signals you will need to see

- **Replacing plug-in modules by chips on the board removes the test points the
  modules' pins were.** Add named pads for what they exposed: UART, enable,
  step, sense, reference.
- Put a pad on the plug side of a series resistor, where the level that leaves
  the board can be measured; lifting the resistor then isolates the plug.
- Name every pad, LED, button and header pin on the silkscreen by its function,
  on the side you will probe from. A light nobody can name helps nobody.
- Test points or header pins on reset, enable, power-good, boot and strap
  pins, clocks, interrupt lines and every bus (I2C, SPI, UART), so a logic
  analyzer can be clipped on.
- Set exposed pad size, pitch, copper/mask clearance and component access
  from the chosen probe/fixture's tolerances, force and travel. Include board
  support and accessible approach direction; plated holes do not guarantee
  access through the finished assembly. See
  [test-access review](../testing/manufacturing.md#make-test-access-reviewable).
- **Always a UART console and a debug or programming connector**, plus RESET
  and BOOT buttons on prototypes ([../schematic/mcu-support.md](../schematic/mcu-support.md)).
- A GPIO driving an LED (heartbeat), and a spare GPIO on a pad as a scope
  trigger.
- Spare MCU pins brought to pads or a header, for features and bodges.

## Cheap ways to change your mind

- 0 ohm links in series on any bus whose wiring you are unsure of; for UART,
  a footprint pattern that can be fitted straight or crossed.
- Unfitted footprints for pull-ups, pull-downs, filter capacitors and series
  terminations; strap and address pins through resistors with the opposite
  footprint unfitted (not on files other people order from,
  [../review/revising.md](../review/revising.md)).
- Rev A packages one size larger where space allows (0603 over 0402) and
  hand-solderable footprints for parts you may swap.
- Traces you might need to cut on outer layers, with room for a scalpel.
- A hole in the board for running a bodge wire between sides, and a
  silkscreen box for writing rework notes and a serial number.
- In prototypes, untented vias away from parts serve as probe points; never
  leave open vias in or beside pads.

## Two ways on one board: a jumper

A jumper is the small plastic cap that bridges two pins of a 2.54 mm header. It lets someone with no
soldering iron choose between two circuits. Use one:

- **For a choice you could not settle on paper**: two filters, two sense resistors, a clamp in or out,
  the chip's own regulator or an outside one. Build both, choose on the bench, drop the loser next revision.
- **For versions of what plugs in**: a motor, fan or lamp that comes in 12 V and 24 V, a 3.3 V or 5 V
  sensor, bus termination on the last board only, a boot or address setting.

How to do it safely:

- **Three pins, one cap.** Put the common net in the middle and the options at the ends. Both options can
  then never be on together, which two separate two-pin jumpers allow.
- **Decide what no cap means,** and make it the safe state: off, or the lower voltage. Caps fall off.
- Print the choice at the pins (`MOTOR V: 12 | 24`), mark the default, and list the setting in the assembly
  notes. A voltage choice also gets a light or test point showing which is on.
- Check the current. Common 2.54 mm caps are listed at 3 A (LCSC C5305, about a cent); read the datasheet of the header
  too. Above that use a
  0 ohm 2512 link, a solder bridge, a screw terminal or a proper switch.
- Never in a signal that is fast or analog and quiet without counting the stub; there, use two 0 ohm positions
  that share a pad.
- What is chosen once at the factory and never by the user is a 0 ohm resistor or a solder bridge.
- Change it with the power off, and print that if the wrong moment does damage.

## Prove risky parts before the whole board

- Build an unfamiliar regulator, analog front end or radio on a small
  breakout board, or prototype on a vendor dev kit, before integrating it.
- Start firmware on the vendor's dev kit with the same chip so bring-up
  tests your board, not your clock setup.
- **Plug-in modules first, chips second.** Build rev A with the MCU board and
  driver modules in sockets, and lay out the chips-on-board version with the
  same outline, plugs and pin map. A fault in the second is then in the chips'
  circuits, and a dead module is replaced in a minute.

Sources: our own boards, 2026 (pads lost with modules, shunts as links);
[bring-up notes](../../../sources/bring-up/bring-up.md),
[manufacturing/test-access evidence](../../../sources/testing/manufacturing.md)
and [power/injection evidence](../../../sources/testing/power-and-interfaces.md).

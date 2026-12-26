# Coverage

## Covered

Schematic, parts, layout, routing, KiCad files and checks, fabrication and assembly (JLCPCB in most detail), review,
circuit simulation of single blocks, bring-up, test planning, photoreal rendering, connectors and the cables sold for them, and wire harnesses as far as drawing them.
Pricing at JLCPCB without an upload, with other houses for comparison.

## How far it has been proven

- **boardgen** has made boards from script to a complete JLCPCB package on KiCad 10.0.6 on Linux, the example among
  them. No board made with it has been manufactured yet.
- **The advice** comes from its sources and from boards made with KiCad before boardgen, some of which were built.
- **The rendering scripts** run on Blender 5.2.1 with an NVIDIA GPU.
- **The live KiCad session** ([live-api](../skills/pcb-design/kicad/live-api.md)) is written from KiCad's
  documentation and has not been run.
- **The price script** came within 2 % of two real orders of five boards, and 7 % and 12 % under two quotes for small ones. Larger quantities and the
  other houses' prices have not been compared with an order.
- **The simulation examples** run on ngspice 36 and agree with hand calculations. Nothing they predict has been measured.
- **The testing folder** is method taken from its sources, not results we measured.
- Nothing here has been run on Windows.

## Not covered yet

Roughly in order of use:

- Motor drives in depth: H-bridges, gate drivers, current sensing, RS-485 and CAN.
- Planning a microcontroller's pins: peripherals, strap pins, ADC channels and timers, and a firmware pin map made from
  the schematic.
- Batteries and low power: charging, protection, power path, fuel gauges, sleep current.
- Impedance worked out without KiCad's GUI, and simulation of signal integrity, power planes and heat.
- Matched pairs and inner-layer routing in boardgen's router.
- A production tester, and self-test firmware for one.
- Analog front ends in depth, isolated DC/DC, flex and rigid-flex.
- Compliance (FCC, CE, RoHS) beyond layout habits that help.

# Sources

The documents behind [the PCB design skill](../skills/pcb-design/SKILL.md): who wrote each one, where it is, what we took
from it and how far it can be trusted. You do not need this folder to design a board. Use it to check a rule or read further.

## How to read it

- Each file backs the skill files named at its top. Sources were read in October 2026 unless a file says otherwise.
- "Primary" means the maker of the part, tool or standard is speaking. "Vendor" or "fab blog" means the author sells what they describe.
- **"Known to us from a summary"** means we did not read the document itself. Read it before relying on that point.
- Forum threads show that something went wrong for someone, not how often it happens.
- "Our arithmetic", "our estimate" and "our own test" are ours, not the source's.
- Numbers belong to the named part, fab or instrument. Prices, limits and service terms change, so check the live page.
- Everything is paraphrased. Documents belong to their authors; links go to the publisher where we found one, and copies hosted elsewhere are marked.

## Files

| Folder | File | About |
|---|---|---|
| Schematic | [structure-and-erc](schematic/structure-and-erc.md) | Readable schematics, KiCad ERC |
| | [mcu-and-signals](schematic/mcu-and-signals.md) | Boot straps, crystals, I2C, level shifting |
| | [protection-and-usb](schematic/protection-and-usb.md) | Reverse polarity, TVS, fuses, USB |
| Parts | [passives](parts/passives.md) | Capacitor bias loss, derating |
| | [sourcing-and-datasheets](parts/sourcing-and-datasheets.md) | Assembler part terms, absolute maximums |
| | [footprints-and-connectors](parts/footprints-and-connectors.md) | Land patterns, pin numbering, connectors |
| | [ready-made-cables](parts/ready-made-cables.md) | Finished cables, pigtails, pre-crimped wires |
| Layout | [grounding](layout/grounding.md) | Return paths, planes, splits, and the authors cited most |
| | [stackup](layout/stackup.md) | Layer orders, dimensions, impedance |
| | [placement](layout/placement.md) | Partitioning, connectors, cracked capacitors |
| | [power-distribution](layout/power-distribution.md) | Decoupling, target impedance, trace and via current |
| | [switching-regulators](layout/switching-regulators.md) | Converter layout |
| | [signal-integrity](layout/signal-integrity.md) | Termination, crosstalk, crystals |
| | [rf](layout/rf.md) | Antennas and radio modules |
| | [emc-esd](layout/emc-esd.md) | Emissions, ESD layout |
| | [thermal](layout/thermal.md) | Copper area, thermal vias |
| | [high-voltage](layout/high-voltage.md) | Creepage and clearance |
| | [gotchas](layout/gotchas.md) | Which notes back each layout gotcha |
| Routing | [technique](routing/technique.md) | Corners, pairs, fanout, fab limits, reliefs |
| | [autorouting](routing/autorouting.md) | Freerouting, KiCad's exporter, AI routers |
| | [kicad-10-headless](routing/kicad-10-headless.md) | KiCad from the command line, with our tests |
| | [llm-driven-layout](routing/llm-driven-layout.md) | Driving KiCad through its API |
| Fabrication | [fab-and-outputs](fabrication/fab-and-outputs.md) | Fab limits, finishes, Gerber review |
| | [assembly](fabrication/assembly.md) | Placement files, rotation, reflow limits |
| | [jlcpcb-process-notes](fabrication/jlcpcb-process-notes.md) | Service, finish and process details |
| | [pricing-and-houses](fabrication/pricing-and-houses.md) | Fees, live prices, other assembly houses |
| Review | [checklists-and-threads](review/checklists-and-threads.md) | Checklists and reported failures |
| | [revision-lessons](review/revision-lessons.md) | What one revision taught us |
| Bring-up | [bring-up](bring-up/bring-up.md) | First power, designing for debugging |
| Rendering | [photoreal](rendering/photoreal.md) | KiCad to Blender |
| Testing | [primary-sources](testing/primary-sources.md) | Documents used by several topics |
| | [desk-review](testing/desk-review.md) | Netlist audits, worst case, simulation |
| | [measurement-and-method](testing/measurement-and-method.md) | Probing, meters, uncertainty |
| | [instrument-errors](testing/instrument-errors.md) | How instruments mislead |
| | [power-and-interfaces](testing/power-and-interfaces.md) | Supplies, protection, logic levels |
| | [power-components](testing/power-components.md) | Inductors, capacitors, gate drivers |
| | [analog-channels](testing/analog-channels.md) | ADC and sensor channels |
| | [isolation](testing/isolation.md) | Isolators, optocouplers |
| | [interconnects](testing/interconnects.md) | Buses, cables, crimps |
| | [peripherals](testing/peripherals.md) | Switches, fans, encoders, LEDs |
| | [actuators](testing/actuators.md) | Steppers, servos, motors |
| | [firmware-robustness](testing/firmware-robustness.md) | Protocols, flash, updates |
| | [firmware-and-recovery](testing/firmware-and-recovery.md) | Watchdogs, programming tools |
| | [fault-localization](testing/fault-localization.md) | Finding a short |
| | [assembly-diagnosis](testing/assembly-diagnosis.md) | X-ray, contamination, cracks |
| | [environment-and-intermittents](testing/environment-and-intermittents.md) | ESD, EMI, temperature, rare faults |
| | [manufacturing](testing/manufacturing.md) | What assemblers and fabs check |
| | [practitioner-failures](testing/practitioner-failures.md) | Test fixtures and field stories |
| | [test-system](testing/test-system.md) | Trusting your tester |
| | [qualification](testing/qualification.md) | Sampling, acceleration, change control |
| Everything | [our-boards](our-boards.md) | What "our own boards" means, and how sure we are |
| Tools | [agent-pcb-tools](tools/agent-pcb-tools.md) | Open tools for agents, compared |

# Our own boards, 2026

What the skill means when it cites "our own boards". The lessons come from designing, reviewing and ordering
several two- and four-layer KiCad boards: microcontrollers, plug-in stepper drivers, 24 V supplies, lamps
and cables to other boards. It is one small group's experience, not a study. Where a published source says otherwise, prefer it.

## How sure we are

| Kind | What it covers |
|---|---|
| **Seen on hardware** | Lamps on a motor supply flickering at each motor start. A board whose own supply path was open, hidden because it had only been run from USB |
| **Checked on files** | Clearances measured on Gerbers, copper under mounting hardware, silkscreen gaps, duplicate part numbers, production files compared with ours, diodes that passed a pad-number check and showed reversed in the assembler's preview, what KiCad's tools write and miss |
| **From datasheets or arithmetic** | TVS clamping against part ratings, cutoff and re-arm windows, leakage on high-impedance pins, gate levels at boot, resistor power, shunt track error, connector ratings, capacitor ripple |
| **From simulation** | Supply slew rate and surge current when a live 24 V lead is plugged in. A brake clamp without hysteresis that chattered at hundreds of kilohertz, changed before the board was ordered |
| **Practice we adopted** | Modules in sockets first, blind reviewers, one shared source for two boards' pinout, standoffs beside sockets, a new label for every order |

**Not tested on a bench:** everything from simulation, the 24 V surge, clamp, cutoff and hot-plug figures, and the current and thermal
figures. Measure them on your own board before relying on them. Boards made with the skill's scripts had not been built when this was written.

## First-hand lessons, by topic

- **Supplies.** Test each supply path alone. A protection part has to sit below the rating of everything
  behind it, with tolerances counted at both ends. Two diodes' leakage can press a button.
- **Lamps and motors.** A shared cable, plug and adapter turn motor current into flicker. Regulate the lamp current or give lamps their own feed.
- **Levels.** Work out every signal's worst case at both ends, including before the firmware runs.
- **Modules.** Measure the module you will buy. Clones keep the outline and change pins.
- **Footprints and placement files.** The assembler's land pattern has its own pin numbers, angle and origin. Compare by pin name and measure the correction.
- **Mechanics.** DRC does not see a screw head, washer or standoff. Give each hole a rule area on every layer, and support the board beside each plug.
- **Cables.** Measure a bought cable before first power; numbering can start from the other end.
- **Parts.** A swap on order day is a new part: redo its rating, pins, rotation and polarity.
- **Files.** Read the netlist back from the Gerbers, rebuild the package from a clean copy, and compare the fab's production files.
- **Scripted routing.** Read every net a search finished: that is where detours and cut planes hide.
- **Review.** Give reviewers the files and datasheets, not your conclusions. One revision's findings are in [revision-lessons](review/revision-lessons.md).

The measurements we can describe in detail are in [KiCad without the GUI](routing/kicad-10-headless.md),
[assembly](fabrication/assembly.md#diode-pin-numbers-differ-between-libraries),
[fab and outputs](fabrication/fab-and-outputs.md#our-own-check-crowded-silkscreen) and [photoreal rendering](rendering/photoreal.md).

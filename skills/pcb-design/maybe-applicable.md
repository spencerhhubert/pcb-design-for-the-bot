# Maybe applicable

Tips from outside sources, kept for when they fit the board or product at
hand. They are not rules of this skill: where one matches a rule already
here, the linked file is the one that holds. Read the section when the
product it is about (wall power, batteries, a radio, firmware, molded
plastic) is in scope.

## Predictable Designs: 21 hardware design rules

Source: https://predictabledesigns.com/hardware-design-rules-never-break/.

### Board and circuit

- **Gate pull on every MOSFET.** MCU pins float at power-up and reset, for
  milliseconds or more; a floating gate can half turn on a motor, heater or
  pump before firmware runs. About 10k: pull-down for a low-side N-FET,
  pull-up to source for a high-side P-FET, same on a gate driver input.
  Check the exact pin's boot state: some pins enable pull-ups or drive
  signals at boot, which the gate resistor cannot override. (Rule 9 in
  SKILL.md.)
- **Never break the ground plane under a signal.** Return current runs under
  its trace; slots, cutouts and rows of vias with merged clearances force a
  detour that radiates. No analog/digital split. A ground via beside every
  signal layer change. Two-layer 1.6 mm boards make big return loops and
  every bottom trace slots the plane: prefer 4 layers. Check by viewing the
  ground layer alone for gaps, slots and merged vias. (Rule 3,
  [layout/grounding.md](layout/grounding.md).)
- **No copper under the antenna**, on any layer, per the module's keepout;
  keep metal screws and standoffs away. A pre-certified module is only
  certified when laid out as its datasheet says. Copy the dev board's
  clearance. (Rule 8, [layout/rf.md](layout/rf.md).)
- **Input protection.** Wrong adapters (12 V and 5 V share barrel plugs),
  reversed batteries, hot plugging. Reverse polarity: series Schottky if a
  few tenths of a volt drop is fine, P-FET reverse protection if not.
  Overvoltage chip for wrong adapters, TVS for spikes, fuse or PTC sized to
  protect traces so a short gives a dead product, not a burnt one.
  ([schematic/protection.md](schematic/protection.md).)
- **ESD on every external connection.** On-chip ESD only covers factory
  handling; CE labs zap thousands of volts. ESD diode where any connector or
  exposed metal meets the board, low capacitance on USB and other fast
  lines. Power inputs get a TVS that stays off at normal voltage and clamps
  below the regulator's maximum (adapter plug-in overshoots to nearly 2x).
  (Rule 8 and 10.)
- **Don't trust a ceramic cap's printed value.** X5R/X7R lose capacitance
  under DC bias: a 10 uF 6.3 V part can be about 3 uF at 5 V. Below a
  regulator's minimum output capacitance an LDO can oscillate or a switcher
  ripple more. Check Murata/TDK bias curves at the real voltage; go up a
  package or add a second cap. (Rule 10,
  [parts/passives.md](parts/passives.md).)
- **No star ground on a mixed-signal board.** Long star traces force
  high-frequency returns into big radiating loops. Star connections are fine
  locally (around a switching regulator). Fast signals: one solid plane,
  noise handled by placement and short loops. (Rule 3.)
- **Stitching vias, generously**: along board edges, around high-speed
  routing, RF circuits and antenna feedlines. Without them returns cannot
  take the short path and gaps between planes radiate as slots. The author
  credits adding them with better odds of passing FCC first try.
- **Quiescent current on battery products.** An AMS1117 draws about 5 mA,
  draining 1000 mAh in about 8 days; low-power regulators are under 1 uA.
  Battery dividers and always-on LEDs drain too. Measure sleep current on
  the prototype with a meter that reads microamps; layout parasitics can
  add current no simulation shows.
- **Test points on every rail, every bus, and programming/debug signals**,
  sized for pogo pins so a production fixture can test the board; adding
  them later is a respin. Most useful with QFN and BGA. (Rule 14,
  [bring-up/design-for-bring-up.md](bring-up/design-for-bring-up.md).)
- **Connectors on one edge.** Millivolts of noise across the plane drive
  cables on opposite edges like rabbit-ear antennas. Keep regulators and
  clocks out from between connectors; if they must be on opposite edges,
  watch ground and shield connections and filter. Connector positions get
  locked in during enclosure design, so decide them there. (Rule 8.)

### Product level

- **Don't design your own AC-DC supply.** Wall-powered circuits need UL or
  IEC 62368-1 spacing, insulation and fault behavior; certification is
  $10,000+ and months. Use a certified external adapter (meeting each
  country's efficiency rules) or a pre-certified AC-DC module, and still get
  a safety review of wiring, spacing and enclosure. (Rule 12,
  [layout/high-voltage.md](layout/high-voltage.md).)
- **Lithium charging only through a charger IC plus protection.** CC then
  CV at 4.2 V until current tapers; never resistors, diodes or firmware
  switching. Thermistor on the cell so charging stops when too hot or cold
  (below freezing damages the cell). Protection against overcharge,
  over-discharge and shorts; pre-certified packs usually include it.
- **Pre-certified radio module for a first product**, not a bare chip
  (ESP32 bare needs crystal, flash and antenna circuit; full FCC testing is
  often $10,000+; a failed RF layout is a respin). Espressif MINI modules if
  size is the problem.
- **Unique password per unit.** UK bans universal defaults (since April
  2024), California since 2020, EU radio rules from August 2025 block CE
  self-certification with a shared default. Print a factory-unique password
  on each label, or force one at first power-up.
- **Secure, recoverable firmware updates.** Sign every image and verify
  before running. Two images in flash: run the old one until the new one
  verifies, then switch; budget the flash when choosing the MCU. Set up the
  bootloader before the first unit ships.
- **Readout protection on the debug port** as the last production
  programming step: STM32 RDP, Nordic APPROTECT, ESP32 debug-disable fuse
  plus flash encryption. STM32's top RDP level is permanent; pick a level
  that blocks readout but still allows full erase for warranty repair.
- **Watchdog on in shipped firmware.** Pet it from the main loop after
  checking critical tasks, never from a timer interrupt (which keeps firing
  when the loop is stuck). Hangs come from things like an I2C sensor holding
  SDA low.

### Enclosure (outside PCB design)

- **Fewest plastic pieces.** Each needs a mold (thousands to tens of
  thousands of dollars; the article's author reports over $100,000 for one product's
  set). Combine parts, use stock parts, ask about
  family molds.
- **Avoid undercuts.** Snap fits, side holes and outside grooves lock a part
  in a one-direction mold; side actions add cost, wear and failure. Redesign
  first; otherwise put a hole in the wall directly below the undercut so the
  mold forms it without a side action.
- **Don't tune snap fits on a 3D printer.** Molded ABS or PC differ in
  stiffness, friction and shrink; printed snaps break on layer lines and get
  over-stiffened. Use screws, or test snaps in the real plastic (CNC
  machined ABS/PC) and leave room to adjust after first shots.

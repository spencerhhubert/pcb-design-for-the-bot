# USB on small boards

USB-C power and USB 2.0 device wiring: CC resistors, VBUS limits, data lines,
protection, and bridge versus native USB. Read whenever a board has a USB
connector, even for power only. Differential routing is in
[../routing/](../routing/).

## USB-C as a power sink (the board takes power)

- **Each CC pin gets its own 5.1 kohm resistor to ground (Rd).** Never tie
  CC1 and CC2 together to one resistor: with an e-marked cable the cable's
  own pull-down on the unused CC lands in parallel, the source sees about
  840 ohm instead of 5.1 kohm, and it never turns VBUS on.
- No Rd at all means a C-to-C charger supplies nothing; the board works only
  with an A-to-C cable. Test with a C-to-C cable and a C charger, not just a
  laptop's A port.
- 5.1 kohm Rd only requests default USB power: 500 mA at 5 V from a USB 2.0
  host unless the source advertises 1.5 A or 3 A on CC. Do not draw 3 A
  because the connector says USB-C. For more than 5 V, use a PD sink
  controller (CH224, TPS25730, AP33772 classes, or a PHY with firmware).
- Power-only receptacles (6 pins: VBUS, GND, CC1, CC2) exist and are easier
  to route and assemble than full ones.

## USB 2.0 data

- A 16-pin USB 2.0 receptacle has D+ and D- twice (A6/B6, A7/B7). Connect
  both pairs (A6 to B6, A7 to B7) so the plug works either way up.
- Do not swap D+ and D-; check the MCU or bridge datasheet pin names against
  the connector's, pin by pin.
- Series resistors per the MCU: RP2040 needs 27 ohm in each line at the chip;
  Espressif suggests 22 to 33 ohm footprints for ESP32-S3/C3; many STM32 parts
  need none. The 1.5 kohm D+ pull-up for full speed is internal on most MCUs:
  do not add another.
- Native USB or a bridge: ESP32-S3 and C3 have USB Serial/JTAG on fixed pins
  and need no bridge to flash; RP2040 has a USB bootloader in ROM. A bridge
  (CP2102N, CH340) adds parts, its own decoupling, sometimes a crystal (CH340G
  needs 12 MHz; the C and K versions do not), and the auto-program circuit
  ([mcu-support.md](mcu-support.md)). Either way, keep UART pads for logs.

## SuperSpeed coupling

USB-C does not imply AC-coupled D+/D−: USB 2.0 remains DC-coupled. For
SuperSpeed, trace each transmitter-to-receiver path through the PHY,
mux/redriver, receptacle and any module. Apply the exact devices’ coupling
and bias requirements, checking existing capacitors and effective series
capacitance before adding another pair. Placement follows that topology and
vendor guidance; neither “always near the connector” nor “never on RX” is
universal. [X11]

## VBUS

- **Total capacitance on VBUS at plug-in: 10 uF maximum** (USB 2.0
  specification, section 7.2.4.1). More causes inrush that can make the host
  shut the port. A real first board with 1000 uF on VBUS had to lose it. If
  the circuit needs more bulk, put it behind a soft-start load switch.
- Put a TVS on VBUS and a low-capacitance ESD array on D+ and D- at the
  connector ([protection.md](protection.md), check the array's pinout).
- Never feed another supply back into VBUS. A self-powered device that must
  know whether USB is present reads VBUS through a divider into a GPIO.
- A USB host or OTG port that supplies VBUS needs a current-limited switch.

## Shell

- Connect the receptacle shell to ground (directly, or through a parallel
  RC such as 1 Mohm and a few nF, which some designers prefer for chassis
  products; practice varies). Do not leave it floating.
- Use a receptacle with through-hole shell tabs. SMD-only USB connectors are
  the parts reviewers most often report ripped off boards.

Sources: [protection and USB notes](../../../sources/schematic/protection-and-usb.md);
[X11 coupling originals](../../../sources/fabrication/jlcpcb-process-notes.md#x11-usb-coupling-and-complete-topology).

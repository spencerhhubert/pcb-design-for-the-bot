# MCU support circuits

Reset, boot and strapping pins, crystals, programming and debug connections
for microcontrollers and modules (ESP32 family, STM32, RP2040, nRF52). Read
when placing any MCU or module, before wiring a single GPIO.

## Start from the vendor, not from memory

- Use the vendor's hardware design guide and the schematic of its own
  development kit as the template: Espressif "Hardware Design Guidelines" and
  DevKitC schematics, ST "Getting started with hardware development" for the
  family, Raspberry Pi "Hardware design with RP2040", Nordic DK schematics.
  The datasheet's "typical application" is a sketch; the dev kit is a board
  that works. Then diff your schematic against it pin by pin.
- Read the errata sheet for the exact silicon revision. Errata decide pins you
  must not use (STM32: JTRST as GPIO) and clocks that do not work.
- Every supply pin gets the decoupling the datasheet lists, at that pin. Pins
  that look optional usually are not: STM32 VDDA must be powered even with the
  ADC unused, VBAT tied to VDD when there is no battery, and F4/F7/H7 VCAP pins
  need their specified low-ESR capacitors or the core never starts.

## Reset and enable

- A reset or enable pin must never float. ESP32 CHIP_PU/EN: 10 kohm pull-up to
  3.3 V and 1 uF to ground (Espressif's values), trace short. The RC holds
  the chip in reset until the supply is stable; Espressif asks for at least
  50 us of stable supply before EN rises.
- If the supply ramps slowly or browns out (battery, long cable, weak
  regulator), use a voltage supervisor on EN instead of the RC (threshold
  near 3.0 V for ESP32).
- STM32 NRST has an internal pull-up; add 100 nF to ground at the pin and
  route NRST to the debug connector. A reset button goes from the reset pin to
  ground; keep the capacitor.
- Do not "fix" a boot problem by stiffening EN (a 330 ohm pull-up). Intermittent
  boot is usually a floating strap pin, below.

## Strapping and boot pins

Strap pins are sampled at reset (for a few ms after EN rises), then become
ordinary GPIO. Anything attached that pulls them the wrong way at reset (an
LED to ground, a sensor output, a peripheral's pull-up, a large capacitor, a
button held by a cable) changes the boot mode or the flash voltage.

| Chip | Strap pins (internal default) | Normal boot needs | Traps |
|---|---|---|---|
| ESP32 | GPIO0 (pull-up), GPIO2 (pull-down), GPIO12/MTDI (pull-down), GPIO15/MTDO (pull-up), GPIO5 (pull-up) | GPIO0 high | GPIO12 high at reset selects 1.8 V flash; a module with 3.3 V flash then fails to boot or browns out. Keep pull-ups and loads off GPIO12 (SD card lines, sensor pull-ups). GPIO6 to 11 go to the module's flash: never use. GPIO34 to 39 are input-only with no internal pulls. ADC2 is unusable while Wi-Fi runs; use ADC1. |
| ESP32-S3 | GPIO0 (pull-up), GPIO3 (floating), GPIO45 (pull-down), GPIO46 (pull-down) | GPIO0 high | GPIO45 high selects 1.8 V for flash and PSRAM, the same trap as ESP32 GPIO12. GPIO46 must be low to enter download mode. Modules with octal PSRAM use GPIO33 to 37. USB D- and D+ are GPIO19 and GPIO20. |
| ESP32-C3 | GPIO2 (floating), GPIO8 (floating), GPIO9 (weak pull-up) | GPIO2 and GPIO9 high | GPIO2 and GPIO8 float: give both pull-ups. GPIO9 low enters download mode. GPIO11 (VDD_SPI) and GPIO12 to 17 (SPI flash) belong to the flash on modules and in-package-flash variants. USB D- and D+ are GPIO18 and GPIO19. |
| STM32 | BOOT0 (and BOOT1 or option bytes) | BOOT0 low | Pull BOOT0 down with 10 kohm and bring it to a pad or button for the ROM bootloader. On families with nBOOT0 option bytes the pin can be disabled in firmware; read the reference manual. |
| RP2040 | QSPI_SS (BOOTSEL) | QSPI_SS high | Bootloader entry is QSPI_SS pulled low through 1 kohm while reset releases: give it a button. The chip needs external QSPI flash and a crystal. TESTEN goes to ground. The 1.1 V core output feeds both DVDD pins: short, wide, a capacitor at each. The ADC has known nonlinear steps (erratum E11). |

- Put an explicit 10 kohm pull-up on ESP32 GPIO0 even though one is internal.
  A board with GPIO0 left floating booted only after a quick power cycle and
  failed after sitting unplugged; residual charge was holding the pin high.
- Never put a capacitor larger than a few nF on GPIO0 or EN-style strap
  pins beyond the specified RC.
- Do not use strap pins, or pins that toggle during boot, for actuators
  (MOSFET gates, relay drivers, motor enables).
- Set every strap through a fitted resistor (typically 10 kohm), not a hard
  tie. That covers MCU boot pins, and also the address and mode pins of other
  chips and of plug-in modules, such as a stepper driver's MS1/MS2. A hard
  tie on a pin that reaches a socket or connector makes a misplugged module
  or a solder bridge a rail short, and a wrong guess a cut trace.
- An unfitted opposite footprint makes a wrong guess a resistor swap, but only
  on boards built from your own BOM. On hardware that others order from the
  files, BOM tools that ignore DNP place both resistors, which leaves the pin
  at mid-rail. Leave it out there ([../review/revising.md](../review/revising.md)).

## Crystals

- Load capacitors: `C1 = C2 = 2 x (CL - Cstray)`, with CL from the crystal
  datasheet and Cstray (pin plus board) usually 2 to 5 pF. Example from ST
  AN2867: CL 15 pF, Cstray 5 pF, so 20 pF each. Putting 22 pF on a 12.5 pF
  crystal out of habit pulls the frequency and can stop oscillation.
- Use C0G/NP0 capacitors for crystal loads. Never X7R.
- Check the oscillator margin when choosing a crystal: ST asks for a gain margin
  of at least 5 against the crystal's ESR. Low-drive 32.768 kHz oscillators
  want CL of 6 to 7 pF crystals, not 12.5 pF watch crystals.
- Add the series resistor the vendor shows (RP2040: 1 kohm on XOUT) so the
  crystal is not over-driven.
- Skip the crystal only when the MCU's internal oscillator meets every timing
  need (no USB on chips without clock recovery, no CAN, no high UART baud
  rate). ESP32 parts need their 40 MHz crystal (or the module has it).
- Crystal placement and guard ground are layout ([../layout/placement.md](../layout/placement.md)).

## Programming and debug

- **Always bring out a way to program and a way to see output**, even when a
  USB bootloader exists: firmware can disable USB, and boot and crash logs go
  to UART0.
- ESP32 with a USB-UART bridge (CP2102N, CH340): the auto-program circuit is
  two NPN transistors cross-coupled between DTR/RTS and EN/GPIO0 (copy it from
  an Espressif DevKitC schematic), plus the 1 to 10 uF capacitor on EN that
  esptool's documentation calls essential. ESP32-S3 and C3 have native USB
  Serial/JTAG on fixed pins: no bridge needed for flashing, but keep BOOT
  (GPIO0 or GPIO9) and RESET buttons and UART0 TX/RX pads.
- ARM MCUs: SWD needs SWDIO, SWCLK, GND and VTref (the probe's level
  reference); add NRST, and SWO if you want trace. The standard 10-pin 1.27 mm
  Cortex debug connector pinout: 1 VTref, 2 SWDIO, 3 GND, 4 SWCLK, 5 GND,
  6 SWO, 7 key (no pin), 8 NC/TDI, 9 GND/detect, 10 nRESET. For small boards,
  a Tag-Connect TC2030 footprint costs no parts (the no-legs version needs a
  retaining clip on the cable; the legged version needs its three holes).
- Never power-gate the debug interface in sleep, and never make SWD pins do
  double duty you cannot release.
- Swapped SWDIO and SWCLK is a classic dead-board report. Check the pin order
  against the probe's connector, not against another board.
- SWD over a long cable or through a host computer's GPIO: series resistors at
  the driver, a ground wire beside the clock, and start at about 100 kHz.

## Module power

- ESP32 modules need a 3.3 V supply good for at least 500 mA peaks (Wi-Fi
  transmit), 10 uF bulk plus 0.1 uF at the module. Brownout resets under Wi-Fi
  load mean the regulator or its input cannot follow the peaks.
- An LDO's dropout decides whether a battery can power it: an AMS1117-3.3
  needs about 4.4 V in and draws milliamps of quiescent current, so it cannot
  run a Li-ion cell down. See [protection.md](protection.md) for regulator
  traps.
- Antenna keepout and module placement at the board edge are layout
  ([../layout/placement.md](../layout/placement.md)).

Sources: [MCU and signal notes](../../../sources/schematic/mcu-and-signals.md);
our own boards, 2026 (RP2040, SWD over cables)

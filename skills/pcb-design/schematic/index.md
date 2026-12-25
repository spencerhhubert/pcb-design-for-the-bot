# Schematic

How to draw a schematic that is readable and correct before layout starts.
Read this page first, then the files the board needs.

1. [structure.md](structure.md): signal flow, sheets, net names, values,
   notes, net classes, exporting for review.
2. [erc.md](erc.md): running ERC, pin types, PWR_FLAG, no-connect flags, and
   the connectivity errors ERC misses.
3. [mcu-support.md](mcu-support.md): reset, strap and boot pins (ESP32,
   ESP32-S3, ESP32-C3, STM32, RP2040), crystals, programming and debug.
4. [signals.md](signals.md): pull-ups and default states, I2C, UART, SPI,
   logic levels, translators and a host computer's header, driving loads,
   unused pins.
5. [protection.md](protection.md): reverse polarity, fuses, TVS, hot plug,
   inrush, several supplies, connector ESD, regulator traps.
6. [usb.md](usb.md): USB-C CC resistors, VBUS limits, USB 2.0 data lines,
   bridge versus native USB.

Choosing and checking the parts themselves is in [../parts/index.md](../parts/index.md).
Sources are in `sources/schematic/` at the repository root; agents designing
boards do not need to read them.

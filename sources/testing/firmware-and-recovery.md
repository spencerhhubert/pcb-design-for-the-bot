# Firmware and recovery: sources

Behind [firmware and recovery](../../skills/pcb-design/testing/firmware-and-recovery.md), which cites these IDs. Read October 2026.
Limits and settings in a source belong to the device or instrument it names.
Startup and RP2040 reset behavior are in [power-and-interfaces.md](power-and-interfaces.md), P22 to P25.

- **FW02** Raspberry Pi, [hello_watchdog.c](https://raw.githubusercontent.com/raspberrypi/pico-examples/master/watchdog/hello_watchdog/hello_watchdog.c). Stop feeding and watch it reboot. It does not show that the application is healthy.
- **FW03** ST, [AN4989, STM32 debug toolbox](https://www.st.com/content/ccc/resource/technical/document/application_note/group0/3d/a5/0e/30/76/51/45/58/DM00354244/files/DM00354244.pdf/jcr%3Acontent/translations/en.DM00354244.pdf), Rev 4, 2026, §§4.3, 5.1. Debug freeze settings can survive a reset. STM32 only.
- **FW04** OpenOCD, [Flash programming](https://openocd.org/doc/html/Flash-Programming.html). Writing, verifying and running are separate options.
- **FW05** Raspberry Pi, [picotool](https://github.com/raspberrypi/picotool). Verify covers a range; rebooting is a separate choice.
- **FW06** SEGGER, [J-Flash user guide](https://kb.segger.com/UM08003_JFlash), UM08003. Which production steps are on by default in this tool.
- **FW07** ADI, [Using the high-speed micro's watchdog timer](https://www.analog.com/en/resources/design-notes/using-the-highspeed-micros-watchdog-timer.html). A program can be broken and still feed the watchdog.
- **FW08** NXP, [I2C-bus specification](https://cache.nxp.com/docs/en/user-guide/UM10204.pdf), UM10204 Rev 7, 2021, §3.1.16. How to free a stuck SDA or SCL.

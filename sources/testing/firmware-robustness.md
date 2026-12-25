# Firmware robustness: sources

Behind [firmware robustness](../../skills/pcb-design/testing/firmware-robustness.md), which cites these IDs. Read October 2026.
Limits and settings in a source belong to the device or instrument it names.

- **H01** MAVLink, [packet serialization](https://mavlink.io/en/guide/serialization.html), [deduplication](https://mavlink.io/en/guide/redundancy_deduplication.html) and [command protocol](https://mavlink.io/en/services/command.html). A good checksum, the packet sequence and a finished command are three different things.
- **H02** Zephyr, [async UART API](https://docs.zephyrproject.org/latest/doxygen/html/group__uart__async.html) and [UART guide](https://docs.zephyrproject.org/latest/hardware/peripherals/uart.html). Silence, a full buffer and a partial transmission arrive as separate events.
- **H03** littlefs, [README](https://github.com/littlefs-project/littlefs/blob/6cb4e86540eca0d9ba62500a298385c9d863c8be/README.md). Power-loss safety depends on the block device really flushing. Two files are not updated as one.
- **H04** Pololu, [Simple Motor Controller G2 guide](https://www.pololu.com/docs/0J77/all), §§3.3, 5.3, 6.4. Reading diagnostics can refresh the command timeout.
- **H05** ST, [AN4894, EEPROM emulation on STM32](https://www.st.com/resource/en/application_note/an4894-how-to-use-eeprom-emulation-on-stm32-mcus-stmicroelectronics.pdf), Rev 12, 2026, §§4.7–6.3. Interrupted flash writes, and the time code stalls during them.
- **H06** MCUboot, [bootloader design](https://github.com/mcu-tools/mcuboot/blob/e19ad039b4864a2a49883c8279e4a24abbbcfe84/docs/design.md). Test and permanent swaps recover differently. Restored firmware may meet newer settings.
- **H07** MCUboot, [issue 1966](https://github.com/mcu-tools/mcuboot/issues/1966) and [its fix](https://github.com/mcu-tools/mcuboot/pull/2100), 2024. Power loss inside one write escaped the tests. Fixed; the lesson is how finely to cut the power.
- **H08** Espressif, [Over the air updates](https://docs.espressif.com/projects/esp-idf/en/stable/esp32/api-reference/system/ota.html). Partitions, confirmation and anti-rollback limit what you can fall back to.
- **H09** SEGGER, [Semihosting](https://kb.segger.com/Semihosting). Code that prints through a debugger can halt without one.
- **H10** ST, [AN5543, SPI on STM32](https://www.st.com/resource/en/application_note/an5543-enhanced-methods-to-handle-spi-communication-on-stm32-devices-stmicroelectronics.pdf), Rev 5, 2025, §§3–4. DMA complete is not transfer complete, and an underrun can be silent.

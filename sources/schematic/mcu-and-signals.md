# MCU support and signals: sources

Behind [MCU support](../../skills/pcb-design/schematic/mcu-support.md) and [signals](../../skills/pcb-design/schematic/signals.md). Read October 2026.

## Microcontrollers

- **Espressif datasheets:** [ESP32](https://www.espressif.com/sites/default/files/documentation/esp32_datasheet_en.pdf),
  [ESP32-S3](https://www.espressif.com/sites/default/files/documentation/esp32-s3_datasheet_en.pdf),
  [ESP32-C3](https://www.espressif.com/sites/default/files/documentation/esp32-c3_datasheet_en.pdf). Primary. Strapping pins, their defaults and boot modes, and which pins the flash uses.
- **Espressif schematic checklists:** [ESP32](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32/schematic-checklist.html),
  [ESP32-S3](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/schematic-checklist.html),
  [ESP32-C3](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32c3/schematic-checklist.html). Primary. 500 mA supply, 10 kΩ and 1 µF on CHIP_PU,
  a pull-up and no large capacitor on GPIO0, ADC1 when Wi-Fi is on, 499 Ω on U0TXD, 40 MHz crystal loading. The guide says 3 ms strap hold, the ESP32 datasheet 1 ms.
- **Espressif, [esptool boot modes](https://docs.espressif.com/projects/esptool/en/latest/esp32/advanced-topics/boot-mode-selection.html)**. Primary. The two-transistor auto-reset circuit, and why EN needs 1 to 10 µF.
- **Raspberry Pi, [Hardware design with RP2040](https://datasheets.raspberrypi.com/rp2040/hardware-design-with-rp2040.pdf)**. Primary. 27 Ω in the USB lines, BOOTSEL through 1 kΩ, 12 MHz crystal with a 1 kΩ series resistor.
- **ST, [AN2867, Oscillator design guide](https://www.st.com/resource/en/application_note/an2867-oscillator-design-guide-for-stm8afals-stm32-mcus-and-mpus-stmicroelectronics.pdf)**. Primary. CL = CL1·CL2/(CL1+CL2) + Cs, gain margin above 5.
- **ST, [AN2586, STM32F10x hardware development](https://www.st.com/resource/en/application_note/an2586-getting-started-with-stm32f10xxx-hardware-development-stmicroelectronics.pdf)**. Not read. The skill's NRST, BOOT0 and VBAT advice is common STM32 practice and Zonenberg's checklist.
- **Arm, [Cortex-M debug connectors](https://documentation-service.arm.com/static/5fce6c49e167456a35b36af1)**, and [Tag-Connect for ARM](https://www.tag-connect.com/solutions-target-devices/arm). The 10-pin 1.27 mm pinout and the minimum SWD signals.

## Signals

- **TI, [SLVA689, I2C pull-up calculation](https://www.ti.com/lit/an/slva689/slva689.pdf)**, 2015. Primary. Rp(min) = (Vcc - Vol)/Iol, Rp(max) = tr/(0.8473·Cb).
- **TI, [SCEA043, TXB translators](https://www.ti.com/lit/an/scea043a/scea043a.pdf)** and **[SCEA044, TXS translators](https://www.ti.com/lit/an/scea044a/scea044a.pdf)**. Primary. TXB is for push-pull signals and needs pulls of 50 kΩ or more; TXS is for open drain.
- **NXP, [AN10441, Level shifting in I2C](https://web.archive.org/web/20210907180148/https://www.nxp.com/docs/en/application-note/AN10441.pdf)** (archived; gone from NXP). The two-pull-up MOSFET shifter. Not read; well-known content.
- **TI, [SCBA004, Slow or floating CMOS inputs](https://www.ti.com/lit/an/scba004e/scba004e.pdf)** and **[SBOA204, Unused op amps](https://www.ti.com/lit/an/sboa204a/sboa204a.pdf)**. Primary. Tie inputs; wire a spare op amp as a follower at mid-supply.
- **Adafruit, [Powering NeoPixels](https://learn.adafruit.com/adafruit-neopixel-uberguide/powering-neopixels)**. Data needs 70 % of the LED supply. Bulk capacitor at the strip.
- **Andrew Zonenberg, [schematic checklist](https://github.com/azonenberg/pcb-checklist)**. Defined states at boot, straps through resistors, a debug port on every programmable part, errata, TX/RX and enable polarity.

## Failures people reported

- [ESP32-S3 that would not cold boot](https://www.reddit.com/r/AskElectronics/comments/1t4brjt/first_custom_pcb_esp32s3_cold_boot_fails_but/). A floating GPIO0, solved with 10 kΩ. Also 1000 µF on VBUS, added on an AI's advice and far over the USB limit.
- [TX/RX swapped to a switch chip](https://www.reddit.com/r/embedded/comments/1wd30zr/my_first_ever_linux_based_board_rk3566_lessons/) on an RK3566 board. Interfaces name them differently, so copy the evaluation board.
- [SWDIO and SWCLK swapped](https://www.reddit.com/r/PrintedCircuitBoard/comments/1llnsaq/board_bringup/) on an nRF52810.
- [USB D+ and D- swapped](https://www.reddit.com/r/electronics/comments/7epump/made_a_mistake_in_my_pcb_design/), and resistors placed so a UART can be crossed later.
- [A four-pad UART swap pattern](https://x.com/i2cjak/status/2112564554479919601), a practitioner's drawing. Turning both 0 Ω resistors 90 degrees crosses the lines. The warning
  that machine assembly then depends on the rotation being right is ours.
- [I2C address collision, and an unpowered rail fed through an ESD array](https://www.reddit.com/r/PrintedCircuitBoard/comments/1ps12eu/mistakes_on_a_pcb_nothing_is_prefect/).
- [Outputs left on by a boot loop](https://www.reddit.com/r/PrintedCircuitBoard/comments/1rkewbw/pcb_review_second_go_at_the_esp32_2in1_relay/) that would have burned a relay coil.
- [22 Ω, not 1 kΩ, in series with clocks](https://www.reddit.com/r/AskElectronics/comments/1b53j6y/can_i_get_an_idiot_check_on_my_first_pcb_design/), and gate pull-downs.

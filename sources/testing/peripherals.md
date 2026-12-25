# Physical inputs and outputs: sources

Behind [peripheral tests](../../skills/pcb-design/testing/peripherals.md), which cites these IDs. Read October 2026.
Limits and settings in a source belong to the device or instrument it names.

- **B01** Jack Ganssle, [A guide to debouncing](https://www.ganssle.com/debouncing.pdf), 2014. Eighteen switches measured. Yours may be worse.
- **B02** Noctua, [PWM specifications](https://noctua.at/pub/media/wysiwyg/Noctua_PWM_specifications_white_paper.pdf). Control, open-collector tach, and what happens at low duty. A still tach can sit at either level.
- **B03** TI, [DRV5015](https://www.ti.com/lit/ds/symlink/drv5015.pdf), 2019. A latch needs alternating poles, and the pull-up shapes the edge.
- **B04** Microchip, [PIC16F17576 family datasheet](https://www.microchip.com/en-us/product/PIC16F17576), §16.3 LATx. The latch register is what you wrote; the port register is what the pin does.
- **B05** ST, [AN4776, general-purpose timers](https://www.st.com/resource/en/application_note/an4776-generalpurpose-timer-cookbook-for-stm32-microcontrollers-stmicroelectronics.pdf), Rev 4, 2026. Filters and prescalers change which pulses count.
- **B06** ST, [AN4013, introduction to timers](https://www.st.com/resource/en/application_note/an4013-introduction-to-timers-for-stm32-mcus-stmicroelectronics.pdf), Rev 14, 2026, §4.3.4. Encoder phase order, X2 or X4 counting, index.
- **B07** Keithley, [Testing high brightness LEDs](https://download.tek.com/document/LEDProdTestAppNote.pdf), 2010. Forward voltage does not measure light.
- **B08** TI, [DRV8825](https://www.ti.com/lit/ds/symlink/drv8825.pdf), 2014, §§7.6, 8.3–8.4. Setup, hold, enable and wake-up times for STEP and DIR.
- **B09** Vishay, [Application of optical sensors](https://www.vishay.com/docs/80108/80108.pdf), 2003. Dirt, light and load resistor eat the margin. Some printed formulas are inconsistent.
- **B10** TE Connectivity, [Coil suppression and relay life](https://www.te.com/en/products/relays-and-contactors/electromechanical-relays/intersection/coil-suppression-relay-life..html), 2020. Slow release shortens contact life, so test with the suppressor fitted.
- **B11** PJRC, [Encoder library](https://www.pjrc.com/teensy/td_libs_Encoder.html). Counts are lost when interrupts are blocked.
- **B12** ST community, [Timer in encoder mode won't increment](https://community.st.com/stm32-mcus-products-25/stm32f411ce-hardware-timer-in-encoder-mode-won-t-increment-12000), 2022. Good edges on the pin, and the pin was not routed to the timer.

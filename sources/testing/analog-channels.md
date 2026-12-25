# Analog channels: sources

Behind [analog channel tests](../../skills/pcb-design/testing/analog-channels.md), which cites these IDs. Read October 2026.
Limits and settings in a source belong to the device or instrument it names.

- **A01** TI, [ADC input circuit evaluation for C2000](https://www.ti.com/lit/spract6), SPRACT6A, 2023, §§1.1–1.2. Settling, and the memory of the previous channel.
- **A02** ADI, [On-chip calibration benefits](https://www.analog.com/en/resources/technical-articles/new-simultaneous-sar-adcs.html), Lluis Beltran Gil, 2022. What a converter's calibration leaves out: external resistors, reference and buffer errors. AD7606 family.
- **A03** ADI, [CN-0337, isolated RTD measurement](https://www.analog.com/media/en/reference-design-documentation/reference-designs/CN0337.pdf), pp. 2, 4–5. Precision resistors can stand in for the sensor to test the electronics; two-point calibration; keep analog headroom.
- **A04** TI, [SBOA513, redundant-source current measurement](https://www.ti.com/lit/pdf/sboa513), p. 2. Calibrate offset with a known current inside the linear range, and gain with two points.
- **A05** ST, [AN2834, ADC accuracy in STM32](https://www.st.com/resource/en/application_note/an2834-how-to-get-the-best-adc-accuracy-in-stm32-microcontrollers-stmicroelectronics.pdf), Rev 10, 2024, §§3.2, 4.2.2. Reference noise and loading go straight into the result.
- **A06** ADI, [RTD measurement system design essentials](https://www.analog.com/en/resources/technical-articles/rtd-measurement-system-design-essentials.html), 2016. Sharing the excitation cancels its drift, but not the reference resistor's error. A real sensor still needs its own test.

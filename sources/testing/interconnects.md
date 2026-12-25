# Interconnects and digital links: sources

Behind [interconnects](../../skills/pcb-design/testing/interconnects.md), which cites these IDs. Read October 2026.
Limits and settings in a source belong to the device or instrument it names.
Fast serial links are in [primary-sources.md](primary-sources.md#serial-link-error-testing-and-gmsl2).

- **W01** SEGGER, [Signal integrity](https://kb.segger.com/Signal_Integrity). A probe's loading hid double clocking on SWD.
- **W02** TI, [I2C stuck bus](https://www.ti.com/lit/an/scpa069/scpa069.pdf), SCPA069, 2024, §§1–3. Uneven filtering can put the two ends out of step. Recovering the bus destroys the evidence.
- **W03** ADI, [AN-1478, isolated SPI](https://www.analog.com/en/resources/app-notes/an-1478.html). MISO returns after a round trip, which limits the clock.
- **W04** ADI, [Clock accuracy for UART](https://www.analog.com/en/resources/technical-articles/determining-clock-accuracy-requirements-for-uart-communications.html), 2003. The error adds up to the stop bit.
- **W05** Tektronix, [USB 2.0 electrical testing](https://www.tek.com/vn/documents/application-note/understanding-and-performing-usb-20-physical-layer-testing). Where to probe depends on speed and direction.
- **W06** TI, [TCA9511A](https://www.ti.com/lit/ds/symlink/tca9511a.pdf), SCPS272C, 2021, §§3, 9. Hot-swap I2C buffers add offsets and glitches. Behavior depends on the part.
- **W07** Cirris, [Guidelines for testing components](https://cirris.com/guidelines-for-testing-components/), 2014. Continuity misses wrong pairing in a cable.
- **W08** r/embedded, [SPI works only with a wire on the clock](https://www.reddit.com/r/embedded/comments/wt37xs/peripheral_doesnt_work_until_i_connect_an_antenna/), 2022. The author traced it to a clock terminated before its end.
- **W09** Tektronix, [Troubleshooting USB 2.0](https://download.tek.com/document/Troubleshooting%20USB%202.0%20Problems%20with%20Your%20Oscilloscope_55W_61092_03.pdf), 2017, pp. 7–13. Retries can hide errors; trigger on them.
- **W10** ADI, [Understanding common-mode signals](https://www.analog.com/en/resources/technical-articles/understanding-commonmode-signals.html), 2003. Common mode has its own limit at the receiver.
- **W11** Tyler Ward, [Pi 4 not working with some chargers](https://www.scorpia.co.uk/2019/06/28/pi4-not-working-with-some-chargers-or-why-you-need-two-cc-resistors/), 2019. A shared CC resistor worked with plain cables and failed with e-marked ones. An early board; later ones may differ.
- **W12** TE Connectivity, [Crimp height](https://www.te.com/content/dam/te-com/documents/automotive/global/at-wp-crimp-height-meeting-contemporary-quality-standards.pdf), 2005, pp. 1–2. Pull force and crimp height each miss defects the other finds.
- **W13** Molex, [MX64 application specification](https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/applicationspecificationspdf/203/203511/2035110001-AS-000.pdf?inline=), 2018, §4.4. A probe that is too big or off axis damages the contact it tests.
- **W14** TE Connectivity, [Terminal position assurance](https://www.te.com/content/dam/te-com/documents/appliances/global/terminal-position-assurance-whitepaper.pdf), 2016, pp. 3–7. Tight wires can unseat a contact, so check with the harness routed.

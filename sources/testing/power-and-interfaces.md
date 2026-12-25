# Power and interfaces: sources

Behind [power and interface tests](../../skills/pcb-design/testing/power-and-interfaces.md), which cites these IDs. Read October 2026.
Limits and settings in a source belong to the device or instrument it names.

- **P01** Linear Technology, [AN88, ceramic input capacitors](https://www.analog.com/media/en/technical-documentation/application-notes/an88f.pdf), 2001, pp. 1–4. Ringing at hot plug, and damping it.
- **P02** Linear Technology, [AN104, load transient testing](https://www.analog.com/media/en/technical-documentation/application-notes/an104f.pdf), Jim Williams, 2006. The test fixture must be faster than what it tests.
- **P03** ADI, [AN-1144, output ripple and switching transients](https://www.analog.com/en/resources/app-notes/an-1144.html). A long probe ground inflates the spikes.
- **P04** ST, [SMBJ TVS series](https://www.st.com/resource/en/datasheet/smbj40ca.pdf), Rev 14, 2026, table 2. Standoff, breakdown and clamping are three numbers.
- **P05** Nexperia, [AN50006, MOSFETs in linear mode](https://assets.nexperia.com/documents/application-note/AN50006.pdf), 2022, §§3–5. A low RDS(on) does not mean it survives a slow start.
- **P06** TI, [SLVAE57B, basics of ideal diodes](https://www.ti.com/lit/an/slvae57b/slvae57b.pdf), 2021, §§4–5. Reverse polarity protection is not reverse current blocking.
- **P07** Murata, [Capacitance under DC voltage](https://www.murata.com/en-eu/support/faqs/capacitor/ceramiccapacitor/char/0005). Use the part's own curve.
- **P08** ADI Trinamic, [TMC2209 datasheet](https://www.analog.com/media/en/technical-documentation/data-sheets/TMC2209_datasheet_rev1.09.pdf), Rev 1.09, 2023. Supply, UART and braking conditions. A carrier board has its own limits.
- **P09** Raspberry Pi, [Pico datasheet](https://datasheets.raspberrypi.com/pico/pico-datasheet.pdf), 2026, §4.5. VSYS, VBUS and feeding both. Original Pico only.
- **P10** TI, [SZZA036C, understanding logic datasheets](https://www.ti.com/lit/an/szza036c/szza036c.pdf), 2016, §§3–5. Stress limits, Ioff and logic margins.
- **P11** TI, [Top design questions about digital isolators](https://www.ti.com/document-viewer/ja-jp/lit/html/SSZT546/GUID-84885CF5-5D8A-48E6-AA76-326DA5CC3E8E), 2020. Default output state depends on the variant.
- **P12** RECOM, [R-78B-1.5](https://recom-power.com/pdf/Innoline/R-78B-1.5.pdf), 2020, pp. 1–3. Input range per model, and damage from current fed into the output of an unpowered converter.
- **P13** FEETECH, [SCS15 specification](https://www.feetechrc.com/Data/feetechrc/upload/file/20200611/6372749240211259589126847.pdf). Idle, running and stall current. Confirm the exact model before using them.
- **P14** Tektronix, [Floating oscilloscope measurements](https://download.tek.com/document/51W_10640_1.pdf), 1998. The probe's ground clip is earth. Use a differential or isolated probe.
- **P15** Littelfuse, [Fuseology design guide](https://www.littelfuse.com/assetdocs/fuseology-selection-guide?assetguid=d812dff2-1c47-4dc3-bce7-07a4001ddc32), 2022, §§5–6, 11. Interrupt rating, pulse energy and aging, not only the current.
- **P16** Keysight, [E361xA manual](https://www.keysight.com/gq/en/assets/9018-01077/user-manuals/9018-01077.pdf), 2013, p. 1-15. The supply's output capacitor delivers a pulse before the limit acts.
- **P17** TI, [DRV8301](https://www.ti.com/lit/ds/slos719b/slos719b.pdf), 2016, §9.1. Bulk capacitance depends on wiring and braking; test the whole system.
- **P18** TI, [SBAA841, prebiased soft start](https://www.ti.com/document-viewer/lit/html/SBAA841/GUID-82CDBED3-B5A3-4EDE-8BA6-289A77CE85E6), 2026. A converter can sink current when it starts into a charged output.
- **P19** Unitrode/TI, [SLUP114, current sensing](https://e2e.ti.com/cfs-file/__key/communityserver-discussions-components-files/196/slup114.pdf), Bob Mammano, 1997. Foldback limiting can stop a load from ever starting.
- **P20** Eaton, [High speed fuse guide](https://www.eaton.com/content/dam/eaton/products/electrical-circuit-protection/bussmann-iec-high-speed-semi-conductors-fuses/eaton-bussmann-series-high-speed-fuses-application-guide-br132015en-en-us.pdf), 2016. Clearing energy and DC time constant. Industrial fuses, not board fuses.
- **P21** ADI, [Loop response measurement options](https://www.analog.com/en/resources/analog-dialogue/articles/loop-response-measurement-options.html). A step response hints at stability; a loop measurement shows it.
- **P22** Raspberry Pi, [Hardware design with RP2040](https://datasheets.raspberrypi.com/rp2040/hardware-design-with-rp2040.pdf), 2026, §§2.2, 3.5. Boot select and flash startup.
- **P23** Raspberry Pi, [Pico SDK hardware APIs](https://www.raspberrypi.com/documentation/pico-sdk/hardware.html). Do not set up a PIO state machine while it is running.
- **P24** TI, [SLVA274A, boost converter loop analysis](https://www.ti.com/lit/an/slva274a/slva274a.pdf), 2009, §2.5. Bode plots are small-signal; load steps are not.
- **P25** Raspberry Pi, [RP2040 datasheet](https://datasheets.raspberrypi.com/rp2040/rp2040-datasheet.pdf), 2025, §§2.12, 3.5.6. Reset causes, and what a reset does not clear.

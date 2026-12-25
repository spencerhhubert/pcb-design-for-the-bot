# Measurement method: sources

Behind [measurement](../../skills/pcb-design/testing/measurement.md) and [evidence and release](../../skills/pcb-design/testing/evidence-and-release.md), which cites these IDs. Read October 2026.
Limits and settings in a source belong to the device or instrument it names.

- **R01** TI, [Debugging power-supply startup issues](https://www.ti.com/lit/an/slyt638/slyt638.pdf), SLYT638, 2015. Tell a failed start from a protective shutdown.
- **R02** MIT, [PCB class, population and debugging](https://pcb.mit.edu/archive/IAP2023/lectures/lecture_05/), 2023. Check continuity from the part's leads, not only the pads.
- **R03** Tektronix, [Probing power supplies](https://www.tek.com/en/documents/application-note/probing-techniques-accurate-voltage-measurements-power-converters-oscillos). Short ground leads, the right coupling, differential where the reference is not ground.
- **R04** All About Circuits, [Kelvin resistance measurement](https://www.allaboutcircuits.com/textbook/direct-current/chpt-8/kelvin-resistance-measurement/). Separate force and sense wires.
- **R05** All About Circuits, [Voltmeter impact on the circuit](https://www.allaboutcircuits.com/textbook/direct-current/chpt-8/voltmeter-impact-measured-circuit/). The meter is a load in parallel.
- **R06** Tektronix, [How probes affect your measurement](https://www.tek.com/en/documents/application-note/how-oscilloscope-probes-affect-your-measurement), 2014. Probe capacitance slows edges.
- **R07** Keithley, [Low-resistance measurement errors](https://www.tek.com/en/documents/whitepaper/accurate-low-resistance-measurements-start-identifying-sources-error). Thermal voltages, contacts and self-heating.
- **R08** FLIR, [Using a thermal camera](https://docs.flir.com/T810603/en-US/latest/s07.html). Emissivity and spot size. A surface reading is not the die's temperature.
- **R09** Keysight, [Output load termination](https://helpfiles.keysight.com/Standalone_BenchVueSoftware_PW_HelpFiles/PWFGApp/Content/Configure%20Waveforms/Waveform%20Configuration/Output%20Load%20Termination.htm). A generator set for 50 Ω shows double into a high impedance.
- **R10** Tektronix, [Sample processing in an oscilloscope](https://www.tek.com/en/blog/sample-processing-digital-oscilloscope), Alan Wolke, 2013. Averaging and high resolution hide single events.
- **R11** Saleae, [Spikes in the digital capture](https://www.saleae.com/support/troubleshooting/capture-and-recording-issues/seeing-spikes-in-digital-capture). Slow edges near the threshold look like glitches.
- **R12** Saleae, [Device settings](https://www.saleae.com/support/logic-software/capturing-data/capture-settings). Sampling rate and threshold are choices that change the capture.
- **R13** TI, [Package thermal metrics](https://www.ti.com/lit/an/spra953d/spra953d.pdf), SPRA953D, 2024, §§1–3. Which metric converts a case temperature to a junction temperature.
- **R14** NIST, [TN 1297, reporting uncertainty](https://www.nist.gov/pml/nist-technical-note-1297/nist-tn-1297-7-reporting-uncertainty), 1994. The basic reference.
- **R15** NIST/SEMATECH, [Uncertainty budgets](https://www.itl.nist.gov/div898/handbook/mpc/section5/mpc56.htm). List each contribution and its sensitivity.
- **R16** Fluke, [Can you live with the burden?](https://www.fluke.com/en-us/learn/blog/electrical/can-you-live-with-the-burden), Chuck Newcombe. An ammeter drops voltage.
- **R17** Tektronix, [Current measurements on power supplies](https://www.tek.com/en/documents/application-note/making-accurate-current-measurements-power-supplies-oscilloscopes). Shunts, insertion loops, deskew.
- **R18** Huntron, [Analog signature analysis](https://huntron.com/sales-support/pdf/prob_a.pdf). Compare good and bad boards unpowered. Parts from different makers differ.
- **R19** Huntron, [Signature analysis in action](https://huntron.com/products/real-failure.htm). A vendor's case, confirmed by eye.
- **R20** ST, [AN2867, oscillator design](https://www.st.com/resource/en/application_note/an2867-oscillator-design-guide-for-stm8afals-stm32-mcus-and-mpus-stmicroelectronics.pdf), Rev 24, 2026, §§3.5–3.8. A probe can stop or start a crystal.
- **R21** Keysight, [Electronic load low-voltage limits](https://www.keysight.com/blogs/en/tech/bench/2026/04/02/eload-lv-limitations), 2026. A load cannot sink full current near 0 V.
- **R22** Keithley, [Programmable DC supply technical information](https://www.tek.com/en/documents/technical-brief/dc-power-supply-technical-information). Remote sense, stability and lead drop. What an open sense wire does depends on the model.

# Environment and intermittent faults: sources

Behind [environment and intermittents](../../skills/pcb-design/testing/environment-and-intermittents.md), which cites these IDs. Read October 2026.
Limits and settings in a source belong to the device or instrument it names.
None of these sets a test severity, duration or sample size for your product.

- **E01** IEC, [61000-4-2:2025](https://webstore.iec.ch/en/publication/68954), public abstract only. The system-level ESD test; product standards choose the levels.
- **E02** TI, [System-level ESD circuit protection](https://www.ti.com/lit/pdf/slyt492), Roger Liang, 2012, pp. 28–29. A component's ESD rating is not a system rating.
- **E03** TI, [MSP430 system-level ESD troubleshooting](https://www.ti.com/lit/an/slaa932/slaa932.pdf), SLAA932, 2019, §§2–3. Keep the failing setup and the reset cause. Its hardware fixes are for the MSP430.
- **E04** Tektronix, [EMI pre-compliance testing](https://download.tek.com/document/EMI%20Pre-Compliance%20Testing_App-Note_37W-61518-0_02.pdf), 2018, pp. 3–4, 11–24. Near-field probing compares changes; it does not give a compliance result.
- **E05** Rohde & Schwarz, [Precompliance EMI debug](https://cdn.rohde-schwarz.com/pws/campaigns/rsa/Rohde_Schwarz_Precompliance_EMI_Debug_AppNote_V1.pdf), 2020, §4. Line up a time event with its spectrum. A match is a lead, not proof.
- **E06** Tektronix, [FastFrame segmented memory](https://www.tek.com/fr/documents/application-note/using-fastframe-segmented-memory) ([PDF](https://download.tek.com/document/55W_12112_2.pdf)). Catches rare events, with a short gap between segments.
- **E07** NASA, [Thermal cycling](https://s3vi.ndc.nasa.gov/ssri-kb/topics/45/), 2021. Monitor during the transitions as well as the plateaus, and control condensation. Its profiles are for spacecraft.
- **E08** ESPEC, [TCC-151W chamber](https://espec.com/na/products/family/tcc_rapid-rate). The part's temperature lags the air's.
- **E09** ADI, [AN-772, lead frame chip scale package](https://www.analog.com/en/resources/app-notes/AN-772.html). Solder fatigue tracked by continuous daisy-chain resistance. Results are for that package.
- **E10** National Physical Laboratory, [Temperature and humidity effects on SIR](https://eprintspublications.npl.co.uk/984/1/CMMT119.pdf), Hunt and Zou, 1998. Test conditions change the residue being measured.
- **E11** IPC, [TM-650 2.6.3.7, surface insulation resistance](https://www.electronics.org/sites/default/files/test_methods_docs/2-6-3-7.pdf), 2007. Controls and checks for a valid measurement. Check the current edition.
- **E12** ESD Association, [Fundamentals of ESD, part 3](https://www.esda.org/assets/Documents/Fundamentals-of-ESD-Part-3-Basic-ESD-Control-Procedures-and-Materials.pdf), 2020. Handling and packaging. Not evidence of system immunity.
- **E13** Teledyne LeCroy, [Radiated immunity testing with oscilloscopes](https://www.teledynelecroy.com/doc/emi-radiated-immunity-testing-app-note), 2015. Watch the output during the test, over fiber.
- **E14** Samtec, [Nanosecond event detection under shock and vibration](https://blog.samtec.com/post/using-nanosecond-event-detection-to-identify-effects-of-mechanical-shock-and-random-vibration/), 2019, and [report 317173](https://suddendocs.samtec.com/testreports/317173_report_rev_2_qua.pdf), p. 13. Short contact breaks need a fast detector; resistance after the test misses them.

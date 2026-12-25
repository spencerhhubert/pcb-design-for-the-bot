# Instrument errors: sources

Behind [instrument errors](../../skills/pcb-design/testing/instrument-errors.md), which cites these IDs. Read October 2026.
Limits and settings in a source belong to the device or instrument it names.

- **N01** Tektronix, [ABCs of probes](https://www.tek.com/en/documents/whitepaper/abcs-probes-primer). Connect both differential inputs to one point: what is left is probe error.
- **N02** Keysight, [Aperture time and resolution](https://helpfiles.keysight.com/BenchVueSoftware_HDML5HelpFiles/DMMApp/English/Content/GUI/Instrument%20Settings/Measurement/Aperture%20Time%20and%20Resolution.htm) and [Increasing DMM throughput](https://www.keysight.com/blogs/en/tech/bench/2018/08/22/increasing-dmm-measurement-throughput), 2018. Integration time, autozero and ranging trade speed for accuracy.
- **N03** Keithley, [Low current and high resistance measurements](https://download.tek.com/document/LCHR_E-Handbook_071712.pdf), 2014, pp. 3–10. Leakage and settling of the fixture can look like the part's.
- **N04** Keysight, [E5061B fixture compensation](https://helpfiles.keysight.com/csg/e5061b/measurement_with_options/option_005_impedance_analysis/setting_up_measurement/eliminating_error_factor_of_fixture/open_short_compensation_and_port_extension.htm). Port extension corrects delay, not loss, and the order of corrections matters.
- **N05** Keysight, [True RMS measurements](https://www.keysight.com/at/content/lib/resources/training-materials/tip-1-understand-true-rms-measurements-458364.html) and [Better AC RMS measurements](https://www.keysight.com/fr/en/assets/7018-01113/application-notes/5988-6916.pdf). Coupling, waveform and crest factor change the reading.
- **N06** Max Planck Institute, [Spectrum and spectral density estimation by the DFT](https://dcc.ligo.org/public/0111/T1400010/001/FFTanalysis.pdf), Heinzel, Rüdiger and Schilling, 2002, §§3, 8–10. Window bandwidth and scaling.
- **N07** Keithley, [Built-in FFT on the 4200A-SCS](https://www.tek.com/en/documents/application-note/using-the-4200a-scs-parameter-analyzer-built-in-fft-functions). Measure the instrument's own noise with an open input first.
- **N08** Kikusui, [PXB basic operation](https://kikusui.co.jp/kiku/wp-content/manuals/P/PXB_USERS_R3_E1/HTML_PXB_USERS_R4_E1/2_basic_PXB_E/Basic_Operation.htm). "Output off" may leave the supply connected through high or low impedance.
- **N09** Tektronix, [CT1, CT2 and CT6 current probes](https://www.tek.com/en/datasheet/current-probe/ct1-ct2-ct6), 2023. A pulse can droop or exceed the ampere-second limit.
- **N10** B&K Precision, [8500B manual](https://bkpmedia.s3.us-west-1.amazonaws.com/downloads/manuals/en-us/8500B_Series_manual.pdf), §8.5. The load draws nothing below its turn-on voltage, and can latch.
- **N11** B&K Precision, [HVL manual](https://bkpmedia.s3.us-west-1.amazonaws.com/downloads/manuals/en-us/HVL_Series_manual.pdf), §§6.1, 7.2. Cable inductance and loop speed can make a load oscillate.
- **N12** Tektronix, [A6304XL instructions](https://download.tek.com/manual/070893903.pdf), pp. 3–4. An overloaded current probe stays magnetized: degauss it and check against a known current.
- **N13** ST, [AN4310, capacitor characteristics](https://www.st.com/content/st_com/en/technical-documents/an4310-how-to-choose-the-sampling-capacitor-for-touch-sensing-applications-on-stm32-mcus-stmicroelectronics_asset/chunk-001-topic-an4310-capacitor-characteristics.html), 2024. A discharged capacitor can regain voltage. That is not back-feeding.
- **N14** Fluke, [87 users manual](https://assets.fluke.com/manuals/87______umeng0800.pdf), 1997, pp. 21, 41. The ohms range can turn junctions on.
- **N15** HIOKI, [How to use an LCR meter](https://www.hioki.com/euro-en/learning/usage/lcr-meters_2.html). Series and parallel models give different values for one part.

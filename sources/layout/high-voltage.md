# High voltage and mains: sources

Behind [high voltage](../../skills/pcb-design/layout/high-voltage.md). Read October 2026. The IEC and IPC standards are paid documents. The skill's
figures come from the TI seminar below, which reprints subsets of their tables. For a product, buy the standard that applies and have a qualified person check the design.

- **TI, [Demystifying clearance and creepage distance](https://www.ti.com/lit/pdf/slup419)**, SLUP419, Wei Zhang and Thomas LaBella, 2024.
  The main source.
  - Creepage follows the steady working voltage, clearance follows transients. Creepage is never less than clearance, and altitude above 2000 m adds to it.
  - Material groups by CTI (most FR-4 is IIIa), pollution degrees, overvoltage categories, insulation types.
  - Table subsets from IEC 60664-1 and IEC 62368-1, with a worked example. Reinforced doubles the creepage.
  - A slot must be 1.0 mm wide to count at pollution degree 2, and does nothing for clearance.
- **IEC, [60664-1](https://webstore.iec.ch/en/publication/59671)**. The standard behind those tables. It has a separate, smaller column for printed
  wiring; not every product standard accepts it, so the skill uses the larger values.
- **IPC-2221B, Table 6-1.** Functional spacing only, not user safety. An [unofficial reproduction](http://www.magma.ca/~legg/TVS/IPC_2221_Table_6-1_track_spacing.pdf)
  matches several fab calculators; it also notes IPC-9592's 0.6 + 0.005 × V peak, in mm.
- **IEC 62368-1 energy classes** (ES1 up to 60 V DC) and the **EU Low Voltage Directive** scope (50 to 1000 V AC, 75 to 1500 V DC) are general knowledge, not read in the documents.
- **Power over Ethernet.** TI SLUA736 and Microchip AN3471, seen in summaries: 1500 V rms isolation for 60 s, usually met with 2 mm on FR-4.
- **MySensors forum, [Clearance and creepage in MySensors boards](https://forum.mysensors.org/topic/4175/clearance-creepage-and-other-safety-aspects-in-mysensors-pcbs)**.
  Hobby practice, low weight: 5 to 8 mm between mains and low voltage.

## KiCad's creepage rules

- KiCad forum, [Using the creepage custom rules](https://forum.kicad.info/t/how-do-i-use-the-new-creepage-custom-rules-v9-0-0/59328). They need net classes on both sides; 9.0.0 checked the front layer only.
- KiCad [issue 24853](https://gitlab.com/kicad/code/kicad/-/work_items/24853). Creepage rules ignore area conditions in 10.0.4, with no workaround.

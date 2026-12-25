# Assembly service, finish and process notes

Mostly JLCPCB's own service pages, with component and process makers' documents that qualify them. Read
October 2026: service pages change, so confirm on the live page and in the order you place. IDs are the
ones the skill files cite. X04 was dropped as a duplicate of [stackup](../layout/stackup.md).

Used by [assembly](../../skills/pcb-design/fabrication/assembly.md), [capabilities](../../skills/pcb-design/fabrication/capabilities.md),
[outputs](../../skills/pcb-design/fabrication/outputs.md), [assembly process](../../skills/pcb-design/testing/assembly-process.md)
and [manufacturing checks](../../skills/pcb-design/testing/manufacturing.md).

## X01: Component center and footprint origin

- JLCPCB, [Pick & Place File for PCB Assembly](https://jlcpcb.com/help/article/pick-place-file-for-pcb-assembly), September 2026.
- Taken: centroid in mm, side, counter-clockwise positive rotation. A footprint whose origin is not its center exports the wrong centroid.

## X02: Reflow compatibility

- JLCPCB, [PCB Assembly Technical Capabilities](https://jlcpcb.com/capabilities/pcb-assembly-capabilities), live table.
- Taken: Economic 255 ±5 °C, not adjustable; Standard 240 ±5 °C. No dwell time or pass count is published.
- Limit: a service peak is not the part's body profile. Compare it with each part's own reflow rating.

## X03: Optional coating and exclusions

- JLCPCB, [Conformal Coating Spray Service](https://jlcpcb.com/help/article/conformal-coating-spray-service), September 2026.
- Taken: optional, Standard assembly only; keep-free areas need an annotated drawing and remarks.
- Limit: the page words its minimum keep-out as "17 × 17 mm", which is unclear; ask. Coating is not proof of insulation.

## X05: Via-in-pad and covering processes

- JLCPCB, [Via-in-Pad (POFV) guide](https://jlcpcb.com/help/article/via-in-pad-pofv-guide), October 2026, and [Via Covering](https://jlcpcb.com/help/article/pcb-via-covering), September 2026.
- Taken: tenting, ink plugging, and filling with a plated cap are three different processes. Name the one you want in the order and check the production file.
- Limit: copper-filled epoxy is not solid copper. Package makers' thermal-pad rules still apply.

## X06: Assembly service selection

- JLCPCB, [PCB Assembly Technical Capabilities](https://jlcpcb.com/capabilities/pcb-assembly-capabilities).
- Taken: Economic places one side, 0.4 mm IC and 0.5 mm BGA pitch; Standard goes to 01005, 0.35 mm and 0.3 mm. Choose the service before release.

## X07: Silkscreen character spacing and hollow fonts

- JLCPCB, [Ordering Instructions](https://jlcpcb.com/help/article/instructions-for-ordering), September 2026, §9.
- Taken: 0.15 mm stroke and clearance, 1 mm height, letters at least 0.15 mm apart, hollow interiors over 0.2 mm. Thinner lettering may be widened.

## X08: Through-hole placement side and assembly route

- JLCPCB, [How to Reduce Prototype PCB Assembly Cost](https://jlcpcb.com/blog/reduce-pcb-assembly-cost-prototype), October 2026.
- Taken: through-hole parts are soldered in a separate step, and putting them on the opposite side can make the order double-sided, which needs Standard.

## X09: Via-fill marker layers and order remarks

- JLCPCB, [How to Prepare Gerber Files](https://jlcpcb.com/help/article/gerber-files-preparation), September 2026.
- Taken: an `sk` layer marks vias to fill; give the layer name and its purpose in the order remarks, because unexplained extra layers may be ignored.

## X10: Solder-paste storage, exposure and reuse

- Indium, [Solder Paste Storage and Handling Guidelines](https://www.indium.com/wp-content/uploads/2025/03/Solder-Paste-Storage-and-Handling-Guidelines-APPNOTE-98995-A4-R5-1.pdf), 2023, pp. 1–2.
- Taken: shelf life and working life differ; let cold paste warm up sealed; keep used stencil paste apart from fresh. Follow the product's own limits.

## X11: USB coupling and complete topology

- TI, [TUSB1002A Schematic Checklist](https://www.ti.com/lit/an/slla398/slla398.pdf), SLLA398, May 2018, Table 1. RX coupling differs between processor and receptacle connections.
- TI, [TMUXHS4412 EVM User's Guide](https://www.ti.com/lit/ug/slau848/slau848.pdf), SLAU848, November 2020, §3.2. Capacitors already in the host or device change the series total, and the switch needs a DC bias.
- TI, [Implementing USB Type-C Using TI's Portfolio](https://www.ti.com/lit/an/sdaa101/sdaa101.pdf), SDAA101, September 2025, §1.1. USB 2.0 data is DC coupled; USB 3 has separate AC-coupled TX and RX pairs.
- Taken: check the protocol and the whole path before copying a coupling example.

## X12: Capacitor underside and package keepouts

- Nichicon, [Aluminum electrolytic application guidelines](https://www.nichicon.co.jp/english/products/pdf_x/guide_P4-35_E.pdf), CAT.8100K, §1(10)–(15). No circuit pattern under the end seal of these parts, plus vent clearance and nearby heat.
- Murata, [3-terminal capacitor usage](https://www.murata.com/en-us/products/capacitor/ceramiccapacitor/library/solution/3-terminal-capacitor), undated. Its feed-through parts want ground vias underneath.
- Taken: read the exact package's underside instructions. Neither source bans copper under capacitors in general.

## X13: OSP handling and contact use

- JLCPCB, [Surface Finishes](https://jlcpcb.com/help/article/jlcpcb-surface-finish), October 2026, and [OSP vs Other Finishes](https://jlcpcb.com/blog/osp-plating-vs-other-finishes), undated.
- MacDermid Alpha, [ENTEK PLUS IC](https://www.macdermidalpha.com/products/circuitry-solutions/pcb-surface-finishes/organic-solderability-preservative/entek-plus-ic), undated. A named chemistry that allows more reflows and storage.
- Taken: OSP limits depend on the chemistry and handling; the supplier's two pages do not agree on numbers. Keep it off mating contacts and check probe contact.

## X14: Heatsink tabs, fasteners and insulation

- onsemi, [Mounting Considerations for Power Semiconductors](https://www.onsemi.com/download/application-notes/pdf/an1040-d.pdf), AN1040/D Rev 5, August 2021. Burrs and debris defeat insulators; the screw's potential matters.
- ST, [Mounting instructions for THD packages](https://www.st.com/resource/en/technical_note/tn1225-mounting-instructions-for-thd-throughhole-device-packages-stmicroelectronics.pdf), TN1225 Rev 3, September 2026. Flatness, interface material and torque, too low or too high, change heat flow.
- ST, [STP55NF06 datasheet](https://www.st.com/resource/en/datasheet/stp55nf06.pdf), Fig. 1. One example of a tab tied to drain; check your own part.
- Limit: a continuity test after assembly is not a dielectric withstand test.

## X15: Secondary assembly instructions

- JLCPCB, [SMT mechanical assembly components](https://jlcpcb.com/help/article/introduction-smt-mechanical-assembly-components) and [Personalized Services](https://jlcpcb.com/help/article/jlcpcb-supported-personalized-services), September 2026.
- Taken: hardware, cables and heatsinks need written instructions in the PCBA remark: method, parameters, expected result.

## X16: Gold fingers and mating durability

- JLCPCB, [Gold Fingers](https://jlcpcb.com/help/article/jlcpcb-gold-fingers), September 2026, and [Hard Gold PCB Finish](https://jlcpcb.com/blog/hard-gold-pcb-finish), August 2026. ENIG fingers; the second page says electroplated hard gold is not offered.
- Samtec, [Shock, Vibration and Corrosion](https://suddendocs.samtec.com/notesandwhitepapers/samtec-shock-vibration-and-corrosion-connector-supplier-ebook.pdf), March 2023, pp. 20–22, and [qualification report TC0853-2158](https://suddendocs.samtec.com/testreports/tc0853--2158_reportrev2_qua.pdf), 2013. Durability belongs to a tested mating pair, not to a gold thickness.

## X17: Backdrill instruction and depth

- JLCPCB, [Back Drill Process](https://jlcpcb.com/help/article/back-drill-process), September 2026.
- Taken: identify the layers by separate drill files or mapped diameters plus an order note; the drilled section is resin filled and hidden afterward.

## X18: Solder appearance and cooling

- ERSA, Mark Cannon, [Lead Free First Article Inspection](https://www.electronics.org/system/files/technical_resource/E18&S05-5.pdf), IPC APEX 2004.
- Cookson and Speedline, [Practical Lead-Free Implementation](https://www.ipc.org/system/files/technical_resource/E17&S18-1.pdf), 2005, Training section.
- Taken: lead-free joints can look dull or show freezing lines and be sound. Historical papers, not current acceptance criteria.

## X19: Cleaning compatibility

- JLCPCB, [SMT Stencil Cleaning Guide](https://jlcpcb.com/blog/smt-stencil-cleaning-guide-process-frequency-tips), August 2026.
- Epson, [Crystal handling precautions](https://www.epsondevice.com/crystal/en/support/precaution/), §9-4. Ultrasonic cleaning needs checking first, and tuning-fork parts carry no guarantee.
- Knowles, [SPA2629LR5H-B datasheet](https://www.knowles.com/docs/default-source/model-downloads/spa2629lr5h-b.pdf), 2016, §10(C). This microphone forbids board washing after reflow.
- Nichicon, [Application Guidelines](https://www.nichicon.co.jp/english/products/pdf/aluminum-e.pdf), CAT.8101E-1, §2-10-2. Some electrolytics allow bounded cleaning processes.
- Taken: the most restrictive fitted part decides whether a populated board may be cleaned.

# Manufacturer documents used across the skill

Datasheets, application notes and process pages that several skill files rely on and that do not belong
to one topic file. Accessed October 2026. Numbers in these documents belong to the named device,
instrument or supplier; the skill takes the method, not the limit.

## Component records and mixed-voltage supplies

Used by the [desk review](../../skills/pcb-design/testing/desk-review.md).

- **TI, [TPS54202 datasheet](https://www.ti.com/lit/ds/symlink/tps54202.pdf)**, SLVSD26C, February 2026, §§4, 5, 7.4.
  The switch-node transient rating carries its own duration; the sheet gives no switch rise time or
  Coss. The example for "a value the datasheet does not state stays unknown, not zero".
- **New Seagull Work, [published component records](https://github.com/New-Seagull-Work-Inc/klayout-macos-release/tree/HEAD/parts/components)** (JSON).
  A useful format for part data: each value keeps its source page or table and is marked specified,
  derived, estimated or not stated. An interpretation of the datasheets, so check values against the originals.
- **ST, [AN5967, Getting started with hardware development for STM32N6 MCUs](https://www.st.com/resource/en/application_note/an5967-getting-started-with-hardware-development-for-stm32n6-mcus-stmicroelectronics.pdf)**, Rev 6, September 2026, §§3.4–3.6, 12.4, 14.4.3.
  Supply grouping, sequencing and I/O bank voltages that must agree with firmware and option settings. The
  revision history adds and changes sequencing, which is why a cached part record needs its revision checked.
- **ST, [AN6000, How to build the discrete power supply for STM32N6 MCUs](https://www.st.com/resource/en/application_note/an6000-how-to-build-the-discrete-power-supply-for-stm32n6-mcus-stmicroelectronics.pdf)**, Rev 1, November 2024, §§2.2–2.3, 4.1.
  Limits at the regulator output reserve margin for the drop to the package balls. It covers an external
  regulator only, not the internal SMPS.

## BGA escape geometry

Used by [fanout and vias](../../skills/pcb-design/routing/fanout-and-vias.md).

- **TI, [Flip Chip Ball Grid Array Package Reference Guide](https://www.ti.com/lit/pdf/spru811)**, SPRU811B, May 2008, §§3.2.1–3.2.3.
  Track plus clearances must fit the channel between lands, and escape depends on the via capture pad.
  Its fabrication examples are old. The skill's inequality for a via centered between four round lands is
  our own geometry, not a TI formula.
- **TI, [Eye Doctor: Reflections and How to Deal with Them](https://www.ti.com/document-viewer/lit/html/SSZTAX3/GUID-2D2CAEAA-D7FA-43E3-8CAD-78D810632034)**, Mike Wolfe, SSZTAX3, September 2016.
  Follow impedance transitions along the whole path: BGA escape, vias and inline component pads.
- **Eurocircuits, [How to reduce the costs of fine-line PCBs](https://www.eurocircuits.com/tips-tricks/how-to-reduce-the-costs-of-fine-line-pcbs/)**, August 2015.
  A worked case linking BGA geometry and placement grid to the fabrication class. Prices and dimensions are historical.

## Drilled holes, vias and hole classification

Used by [fanout and vias](../../skills/pcb-design/routing/fanout-and-vias.md) and [manufacturing checks](../../skills/pcb-design/testing/manufacturing.md).

- **Eurocircuits, [Drilled holes](https://www.eurocircuits.com/technical-guidelines/pcb-design-guidelines/drilled-holes/)** and
  **[Tolerances on a PCB](https://www.eurocircuits.com/technical-guidelines/understanding-manufacturing-tolerances-on-a-pcb/tolerances-on-a-pcb/)**, undated.
  Finished size and production tool size differ, and an aspect ratio means nothing without its convention.
  This supplier may shrink holes classified as vias, so a functional hole must be classified correctly.
- **Eurocircuits, [Drill & Slot Editor guide](https://www.eurocircuits.com/user-guides/visualizer-user-guides/drill-slot-editor-user-guide/)**,
  [classifying drill and slot data](https://www.eurocircuits.com/drill-slot-editor-classifying-drill-and-slot-data/) and
  [how the automatic system works](https://www.eurocircuits.com/drill-slot-editor-how-the-automatic-system-works/), undated.
  Plating is inferred from copper and can be inferred wrongly; categories and end diameters can be corrected before ordering.
- **Eurocircuits, [Front-end data preparation](https://www.eurocircuits.com/frontend-data-preparation/)** and
  **[Pattern and drill classification](https://www.eurocircuits.com/technical-guidelines/pcb-design-guidelines/classification/)**.
  The annular ring is measured from the production tool, and the smallest tool sets the drill class, so enlarging only some vias may change nothing.
- **Würth Elektronik / WEdirekt, [Basic Design Guide](https://www.we-online.com/files/pdf1/basic_design-guide_110325_en_web.pdf)**, March 2025.
  Through, blind, buried and micro vias each have their own depth and diameter rules, with ratios stated in different conventions.

## Stackup construction data

Used by [stackup](../../skills/pcb-design/layout/stackup.md).

- **ASC Sunstone, [L08-062-1ozHoz construction sheet](https://cms.sunstone.com/uploads/L08_062_1oz_Hoz_Stackup_1e0af67259.pdf)**, Rev 1.0, undated.
  Separates base foil from plated outer copper and states the Dk frequency. The rows add to 1.5346 mm
  (our sum) while the printed total says 1.4630 mm: the example for reconciling a sheet with the fab before trusting an impedance.

## Loss, reference planes and channel models

Used by [signal integrity](../../skills/pcb-design/layout/signal-integrity.md).

- **Keysight, [PLTS PCB Material Characterization](https://helpfiles.keysight.com/csg/N1930xB/ToolsAndUtilities/PCB_Material_Characterization.htm)**, 2024.
  Wideband Dk/Df and conductor roughness have to agree with the physical stackup and the measured S21.
- **Keysight, [Analyzing Transmission Line Parameters](https://helpfiles.keysight.com/csg/N1930xB/Analyzing/Analyzing_Transmission_Line_Parameters.html)**, undated.
  RLCG extraction assumes a uniform cross-section with launches removed. Do not stretch it over connectors and vias.
- **Keysight, [Removing Unwanted Effects from the Measurement](https://helpfiles.keysight.com/csg/N1930xB/ToolsAndUtilities/Removing_Unwanted_Effects_from_the_Measurement.html)**, undated.
  Calibration, port extension and de-embedding are different operations. A delay-only extension does not
  remove fixture mismatch, and de-embedding inherits the fixture model's error.
- **TI, [What insertion loss is and why it hurts](https://www.ti.com/document-viewer/lit/html/SSZTBQ3/GUID-2FCE6D96-C34D-4659-9026-455D585736D2)**, SSZTBQ3, January 2016.
  Conductor and dielectric losses attenuate frequencies unequally and close the eye. Its crossover figures are examples.

## Serial-link error testing and GMSL2

Used by [interconnects](../../skills/pcb-design/testing/interconnects.md) and [protection](../../skills/pcb-design/schematic/protection.md).

- **Agilent/Keysight, [J-BERT N4903B User Guide](https://www.keysight.com/et/en/assets/9018-02578/user-manuals/9018-02578.pdf)**, December 2014, pp. 26–28, 208–219, 376–384.
  Zero-error confidence depends on the bits actually checked, so gated-off and unsynchronized intervals do not count.
- **TI, [Green-box testing: a method for optimizing high-speed serial links](https://www.ti.com/lit/pdf/slyt678)**, Casey Morrison, SLYT678, 3Q 2016, pp. 3–5.
  Sweep legal equalization settings, re-adapt the receiver at each point, choose the middle of the
  largest passing region and repeat in reverse. A tuning sweep, not a low-BER certificate.
- **Analog Devices, [GMSL2 Hardware Design and Validation Guide](https://www.analog.com/media/en/technical-documentation/user-guides/public-gmsl2-hardware-design-and-validation-guide.pdf)**, UG-2212 Rev 3, August 2025, pp. 40–58.
  TVS placement relative to the coupling capacitors, with or without power over coax or line-fault
  detection (the two are alternatives), and margin tests. The TVS values are for this PHY, and evaluation-kit results are not product limits.
- **Analog Devices, [GMSL2 General User Guide](https://www.analog.com/media/en/technical-documentation/user-guides/gmsl2-general-user-guide.pdf)**, Rev 1, December 2023, §§0.5, 4, 8.4, 20.3.
  Link PRBS, video PRBS, FEC statistics and delivered output are separate evidence. Counters clear on read
  or relock, and it discourages fixing the equalization by hand.
- **Analog Devices, [MAX96716A datasheet](https://www.analog.com/media/en/technical-documentation/data-sheets/max96716a.pdf)**, Rev 5.
  Its video PRBS does not exercise all link traffic, and a raw CSI PHY pattern is not a packetized frame.
- **Analog Devices EngineerZone, [detecting the pixel clock](https://ez.analog.com/ez-blogs/b/engineerzone-spotlight/posts/gmsl-debugging-detecting-the-pixel-clock)** and
  **[video lock across the link](https://ez.analog.com/ez-blogs/b/engineerzone-spotlight/posts/gmsl-debugging-video-lock-across-the-link)**, Tom Brady, 2025.
  Source clock, link lock and per-pipe video lock show where video stops. None of them proves the content is right.

## Motor-driver losses and current ratings

Used by [thermal](../../skills/pcb-design/layout/thermal.md).

- **TI, [Calculating Power Dissipation for a H-Bridge or Half Bridge Driver](https://www.ti.com/lit/pdf/slva504)**, Anand Gopalan, SLVA504A, July 2021, §1.
  Driver heat is conduction plus switching, dead-time and auxiliary losses, and depends on the recirculation mode.
- **TI, [Understanding Motor Driver Current Ratings](https://www.ti.com/lit/an/slva505a/slva505a.pdf)**, David Medis, SLVA505A, July 2024, §§1–3.
  RMS heating, peak current and the overcurrent threshold are different numbers; none states continuous capability on your board.

## Consigned part kits

Used by [manufacturing checks](../../skills/pcb-design/testing/manufacturing.md).

- **Cyber City Circuits, [Placing an assembly order](https://cybercitycircuits.com/2023/01/12/placing-an-assembly-order-with-cyber-city-circuits/)**, David Ray, January 2023, and its [terms](https://cybercitycircuits.com/tos/).
  An assembler's own instructions: label each package by job and BOM line, send overage, agree substitutes. Percentages and deadlines are this shop's.
- **Cyber City Circuits, [Splicing cut tape together](https://cybercitycircuits.com/2023/01/17/2-become-1-splicing-cut-tape-together/)**, January 2023.
  One shop's splice method. Ask your assembler whether they accept a splice before making one.

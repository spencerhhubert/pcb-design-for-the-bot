# Manufacturing evidence: sources

Behind [manufacturing checks](../../skills/pcb-design/testing/manufacturing.md), which cites these IDs. Read October 2026.
Limits and settings in a source belong to the device or instrument it names.
A supplier describing an inspection does not show that your order received it.

- **M01** JLCPCB, [Pick and place file](https://jlcpcb.com/help/article/pick-place-file-for-pcb-assembly), 2026. Centroid in mm, side, counter-clockwise angles. Package zero is not defined.
- **M02** JLCPCB, [Assembly BOM](https://jlcpcb.com/help/article/bill-of-materials-for-pcb-assembly), 2026. References are upper-cased, so names that differ only in case collide.
- **M03** JLCPCB, [SMT inspection and testing](https://jlcpcb.com/help/article/smt-inspection-and-testing-capabilities), 2026. Which inspection stage finds what.
- **M04** JLCPCB, [Component matching](https://jlcpcb.com/help/article/component-matching-guidelines-for-pcba-orders), 2026. Only parts you tick are assembled.
- **M05** JLCPCB, [BOM and CPL matching issues](https://jlcpcb.com/help/article/common-bom-and-cpl-matching-issues-and-explanations), 2026. A warning can untick a part.
- **M06** JLCPCB, [Functional test service](https://jlcpcb.com/help/article/functional-test-service), 2026. It tests what your instructions say.
- **M07** JLCPCB, [Reduce prototype assembly cost](https://jlcpcb.com/blog/reduce-pcb-assembly-cost-prototype), 2026. The preview is for reference; an engineer's placement drives production.
- **M08** Eurocircuits, [Quality during production](https://www.eurocircuits.com/technical-guidelines/quality/during-production/). Electrical test compares with your Gerbers, not with your schematic.
- **M09** Ucamco, [Gerber component and netlist attributes](https://www.ucamco.com/files/downloads/file/189/gerber_component_and_netlist_-_draft.pdf), 2016 draft. Net names in Gerbers are optional and are not test data.
- **M10** Altium, [Designing for testability](https://files.resources.altium.com/sites/default/files/uberflip_docs/file_1215.pdf). Flying probes and fixed fixtures need different access.
- **M11** Samtec, [Tolerance stack-up with several connectors](https://blog.samtec.com/post/tolerance-stack-up-in-multi-connector-applications/), Laura Kachnavage, 2025. Include the hardware in the stack.
- **M12** Samtec, [Multiple connector applications](https://suddendocs.samtec.com/processing/multi-connector_applications.pdf), 2016. Misalignment limits per connector series.
- **M13** Seeed Studio, [PCBA quality control](https://www.seeedstudio.com/blog/2026/08/18/seeed-fusion-pcba-quality-control-flying-probe-aoi-x-ray-ict-and-fct-explained/), 2026. Bare-board flying probe is not assembled-board test.
- **M14** JLCPCB, [Netlist cross-check](https://jlcpcb.com/blog/clean-pcb-netlist-foundation), 2026. Advertises a comparison with IPC-D-356. Confirm it for your order.
- **M15** JLCPCB, [Assembly FAQ, part 2](https://jlcpcb.com/help/article/pcb-assembly-faqs-part-2), 2026. Silkscreen can override your file, and the viewer's dot is not always pin 1.
- **M16** JLCPCB, [After-sales issues](https://jlcpcb.com/help/article/common-pcba-after-sales-issues-and-faq), 2026. The order code decides the part. Keep the record of what you selected.
- **M17** JLCPCB, [Reading an X-ray report](https://jlcpcb.com/help/article/x-ray-inspection-report-interpretation-guide), 2026. Automatic detection can miss a package.
- **M18** PCBWay, [Assembly testing](https://www.pcbway.com/pcb-assembly/pcb-assembly-testing.html). Agree on procedure and limits; an available service is not a performed test.
- **M19** Murata, [Cracks and insulation resistance](https://www.murata.com/en-us/support/faqs/capacitor/ceramiccapacitor/mnt/0028). A crack can lower insulation resistance.
- **M20** Murata, [Layout that prevents MLCC cracking](https://article.murata.com/en-sg/article/layout-helps-prevent-chip-mlcc-from-cracking), 2022. Bending stress depends on position and direction.
- **M21** TDK, [Appearance of flex cracks](https://product.tdk.com/en/contact/faq/capacitors-0085.html). Rarely visible from outside.
- **M22** JLCPCB, [Confirming the production file](https://jlcpcb.com/help/article/how-to-confirm-the-production-file), 2026. Compare the `ok` production files with your `yg` originals. An email or chat approval can release the job.
- **M23** JLCPCB, [Stencil data for SMT orders](https://jlcpcb.com/help/article/smt-stencil-data-prepared-for-smt-orders), 2026. Only parts selected for assembly get apertures.
- **M24** TI, [SLUA271C, QFN and SON attachment](https://www.ti.com/lit/an/slua271c/slua271c.pdf), 2023. Paste, voids and residue depend on package and process.
- **M25** JLCPCB, [Capabilities table](https://jlcpcb.com/capabilities/Capabilities). Finished opening tolerances differ between the standard and precision process.
- **M26** JLCPCB, [Stencil aperture rules](https://jlcpcb.com/help/article/opening-process-standard-of-stencil), 2025. Apertures are altered by default.
- **M27** NXP, [AN1902, QFN and SON assembly](https://cache.nxp.com/docs/en/application-note/AN1902.pdf), 2021, pp. 18–27, 37–39. Apertures, vias, X-ray, moisture and rework.
- **M28** Eurocircuits, [Finished hole size tolerances](https://www.eurocircuits.com/technical-guidelines/understanding-manufacturing-tolerances-on-a-pcb/finished-hole-size-tolerances/). Is your number the finished hole or the drill?
- **M29** Keysight, [In-circuit test limits](https://www.keysight.com/nl/en/assets/7018-05663/technical-overviews/5992-2186.pdf), 5992-2186. Parallel paths and the fixture shift the reading.

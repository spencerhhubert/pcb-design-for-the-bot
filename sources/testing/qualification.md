# Qualification and confidence: sources

Behind [qualification](../../skills/pcb-design/testing/qualification.md), which cites these IDs. Read October 2026.
Limits and settings in a source belong to the device or instrument it names.
NIST handbook sections are method guidance, and several come from the same book.

- **S01** NIST/SEMATECH, [Sampling plan with a given OC curve](https://www.itl.nist.gov/div898/handbook/pmc/section2/pmc232.htm), §6.2.3.2. What accepting a lot does and does not promise.
- **S02** NIST/SEMATECH, [Nested variation](https://www.itl.nist.gov/div898/handbook/pri/section5/pri55.htm), §5.5.5. Which units count as independent. Applying it to boards and lots is our inference.
- **S03** NIST/SEMATECH, [Randomized block designs](https://www.itl.nist.gov/div898/handbook/pri/section3/pri332.htm), §5.3.3.2. Compare within a block and randomize the order. It does not undo a stress already applied.
- **S04** NIST/SEMATECH, [One variable at a time](https://www.itl.nist.gov/div898/handbook/pri/section2/pri212.htm) and [confounding](https://www.itl.nist.gov/div898/handbook/pri/section3/pri3343.htm). Changing one thing at a time misses interactions.
- **S05** NIST/SEMATECH, [Physical acceleration](https://www.itl.nist.gov/div898/handbook/apr/section1/apr14.htm) and [accelerated life tests](https://www.itl.nist.gov/div898/handbook/apr/section3/apr314.htm). Acceleration holds only for the same failure mechanism.
- **S06** TI, [General quality guidelines](https://www.ti.com/lit/pdf/szzq076), SZZQ076Q, 2025, §§12, 21–22. What has to be shown again after a change. Semiconductor practice, applied to boards by us.
- **S07** ADI, [Firmware for safe power mode transitions](https://www.analog.com/media/en/technical-documentation/app-notes/firmware-for-safe-power-mode-transitions.pdf), AN5268, 2011, pp. 1–3. A rare supply event passed qualification and corrupted state.
- **S08** ASTER, [DFT analysis driven by test coverage](https://aster-technologies.com/app/uploads/2022/08/dft-analysis-driven-by-test-coverage-instead-of-accessability.pdf), pp. 1–4. Being able to reach a net is not the same as finding its defects. Vendor estimates.
- **S09** NASA, [Integrated vehicle health assurance](https://ntrs.nasa.gov/api/citations/20130011783/downloads/20130011783.pdf), 2013, §6.5.3.2. Record the conditions around an event nobody can reproduce. A preliminary concept.

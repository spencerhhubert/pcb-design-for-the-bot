# Isolation: sources

Behind [isolation tests](../../skills/pcb-design/testing/isolation.md), which cites these IDs. Read October 2026.
Limits and settings in a source belong to the device or instrument it names.
The exact part and instrument ratings govern.

- **I01** ADI, [Measuring common-mode transient immunity](https://ez.analog.com/cfs-file/__key/telligent-evolution-components-attachments/00-332-01-00-00-13-42-54/Inside_5F00_iCoupler_5F00_Technology_2D00_Measuring_5F00_CMTI.pdf), Chris Coughlin. Test both polarities and both static input states. A pass on the bench is not a guarantee over temperature.
- **I02** TI, [ISO772x datasheet](https://www.ti.com/lit/ds/symlink/iso7721.pdf), 2024, §§6.3, 8.3–8.4. The output is undefined between "powered" and "unpowered", and a driven input can feed an unpowered side.
- **I03** Vishay, [Faster switching from standard couplers](https://www.vishay.com/docs/83590/fastswit.pdf), AN41, 2012. A phototransistor turns off slowly, and slower still with more drive or a larger load resistor.
- **I04** Vishay, [Using normalized curves](https://www.vishay.com/doc/?83706=), AN45, 2021. Transfer ratio differs between saturated and linear use and changes with temperature.
- **I05** Vishay, [Manufacturing and reliability](https://www.vishay.com/docs/83718/manufacturing.pdf), 2011, pp. 1–2. Bias and temperature shifts are often mistaken for aging.
- **I06** ADI, [AN-0971, radiated emissions with isoPower](https://www.analog.com/media/en/technical-documentation/app-notes/an-0971.pdf), 2014. Barrier capacitance carries current that radiates. Stitching capacitance lowers emissions; it also passes more AC across the barrier (our inference).
- **I07** Tektronix, [TICP manual](https://download.tek.com/manual/TICP-User-Manual-077184400.pdf), 2024. An isolated probe still has capacitance to its surroundings, so its position matters.
- **I08** TI, [Power-sequencing challenges](https://www.ti.com/lit/pdf/sszt432), SSZT432, 2019. A switch's signal path may tolerate power off while its control pins do not.

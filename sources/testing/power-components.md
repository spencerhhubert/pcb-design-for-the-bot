# Power components: sources

Behind [power component tests](../../skills/pcb-design/testing/power-components.md), which cites these IDs. Read October 2026.
Limits and settings in a source belong to the device or instrument it names.

- **D01** OMICRON Lab, [DC-biased impedance measurements](https://www.omicron-lab.com/fileadmin/assets/Bode_100/ApplicationNotes/DC_Biased/App_Note_DC_Bias_Impedance_Caps_V2_0.pdf), 2017, §3. Apply the bias before calibrating.
- **D02** Coilcraft, [Selecting an inductor](https://www.coilcraft.com/en-us/resources/application-notes/selecting-the-best-inductor-for-your-dc-dc-convert/) ([PDF](https://www.coilcraft.com/getmedia/d4009ece-69be-49a6-9185-9cbacb65e3aa/doc469_selecting_inductors.pdf)), 2017. Saturation current and RMS current are different limits.
- **D03** TI, [SLVA759, choosing an output capacitor](https://www.ti.com/lit/pdf/slva759), 2015, §§3–4. A parallel ceramic or cold ESR can upset a regulator. TPS7B67xx.
- **D04** Murata, [Measuring MLCC capacitance](https://www.murata.com/en-eu/products/capacitor/ceramiccapacitor/library/solution/insufficient). The meter may not deliver the AC level you set.
- **D05** Linear Technology, [DC1863A manual](https://www.analog.com/media/en/technical-documentation/user-guides/dc1863af.pdf), 2013. Light-load modes change the ripple.
- **D06** Nexperia, [AN90011, half-bridge switching](https://assets.nexperia.com/documents/application-note/AN90011.pdf), 2025, §§2.1, 3.3. The current sensor changes what it measures.
- **D07** TI, [SLUA618A, gate driver fundamentals](https://www.ti.com/lit/ml/slua618a/slua618a.pdf), 2018, §§3.5, 4.2. A gate can turn on by itself before its driver has power.
- **D08** TI, [SLVA652A, basics of load switches](https://www.ti.com/lit/pdf/SLVA652), 2018. Output discharge and reverse blocking depend on the switch's state.
- **D09** TI, [TPS25947 evaluation module](https://www.ti.com/lit/ug/slvuc01/slvuc01.pdf), 2020, §§4–5. Blanking, start-up faults and hot faults behave differently.
- **D10** Infinus, [Inductor saturation jig](https://zen.infinus-electronics.net/projects/inductor-saturation-jig/), 2021. The home-made load oscillated. Check the test equipment first.
- **D11** ADI, [Regulators with active output discharge](https://www.analog.com/en/resources/technical-articles/2017/09/14/04/06/linear-regulators-with-active-output-discharge-target-systems-needing-fast-power-down.html), 2014. A residual voltage can remain.
- **D12** Nippon Chemi-Con, [KYC series](https://www.chemi-con.co.jp/products/relatedfiles/capacitor/catalog/KYCLL-e.PDF), 2026, pp. 1–2. Capacitance and ESR are specified at different frequencies.
- **D13** TI, [SLVA866A, output ripple during startup](https://www.ti.com/lit/an/slva866a/slva866a.pdf), 2019. Minimum on-time can make the ramp uneven.

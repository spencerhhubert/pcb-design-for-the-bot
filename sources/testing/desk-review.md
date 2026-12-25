# Desk review: sources

Behind [the desk review](../../skills/pcb-design/testing/desk-review.md), which cites these IDs. Read October 2026.
Limits and settings in a source belong to the device or instrument it names.
Component records and mixed supplies are in [primary-sources.md](primary-sources.md#component-records-and-mixed-voltage-supplies); logic margins in [power-and-interfaces.md](power-and-interfaces.md), P10.

- **DV01** KiCad, [Schematic Editor manual, 10.0](https://docs.kicad.org/10.0/en/eeschema/eeschema.html). Pin table export and netlist formats for an audit. Exported data is not proof that the symbol matches the datasheet.
- **DV02** KiCad, [PCB Editor manual, 10.0](https://docs.kicad.org/10.0/en/pcbnew/pcbnew.html). What the parity check covers, and that its severities can be changed.
- **DV03** The Aerospace Corporation, [Electrical design worst-case circuit analysis](https://s3vi.ndc.nasa.gov/ssri-kb/static/resources/TOR-2013-00297.pdf), TOR-2013-00297, 2013, §§1–3. Which worst cases can really happen together. Aerospace draft guidance: use the method, not its requirements.
- **DV04** ADI, [LTspice: worst-case circuit analysis](https://www.analog.com/en/resources/technical-articles/ltspice-worst-case-circuit-analysis-with-minimal-simulations-runs.html), Joseph Spencer and Gabino Alonso, 2017. Running every minimum and maximum. A nonlinear circuit's worst point may lie between them.
- **DV05** ADI, [Statistical tolerance analysis in LTspice](https://www.analog.com/en/resources/technical-articles/how-to-model-statistical-tolerance-analysis.html), Steve Knudtsen, 2021. The assumed distribution decides the answer.
- **DV06** ADI, [LTpowerPlanner introduction](https://www.analog.com/en/resources/technical-articles/introduction-of-ltpowerplanner-program-a-system-level-power-architecture-design-tool.html), Henry Zhang, 2016. Budget power through each converter with its efficiency. It does not cover power flowing back.
- **DV07** TI, [Large-signal specifications for high-voltage line drivers](https://www.ti.com/lit/an/sboa126/sboa126.pdf), SBOA126, 2011, §§4–5. An AC sweep says nothing about large signals.
- **DV08** Nexperia, [AN90034, electrothermal MOSFET models](https://assets.nexperia.com/documents/application-note/AN90034.pdf), 2025, §§4–8. Connect the thermal pins, and remember that the model describes a typical part.
- **DV09** ADI, [SPICE differentiation](https://www.analog.com/en/resources/technical-articles/spice-differentiation.html), Michael Engelhardt, 2015. Integration methods can add or hide ringing. From LTspice's author, who also argues for LTspice.
- **DV10** ST, [STM32CubeMX manual, chapter 4](https://dev.st.com/stm32cube-docs/stm32cubemx/6.18.0/en/docs/markup/CubeMX_UserManual/chapters/04_4_stm32cubemx_user_interface.html), 6.18. Exports the pin assignment, and explains automatic remapping. STM32 only.

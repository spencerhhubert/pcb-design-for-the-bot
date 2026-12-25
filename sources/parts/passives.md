# Passive components: sources

Behind [passives](../../skills/pcb-design/parts/passives.md). Read October 2026.

- **Mark Fortunato (Maxim), [Temperature and voltage variation of ceramic capacitors](https://www.edn.com/temp-and-voltage-variation-of-ceramic-caps-or-why-your-4-7-uf-part-becomes-0-33-uf/)**. Measured. Codes such as X7R say
  nothing about loss under DC bias: a 4.7 µF X7R at 12 V kept about 1.5 µF in 0805 and 3.4 µF in 1206. Use the maker's curves.
- **Vishay, [Tantalum derating](https://www.vishay.com/docs/40292/deratantcapsdeponcathsys.pdf)** and **KEMET, [polymer series](https://content.kemet.com/datasheets/KEM_T2079_SSD.pdf)**. MnO2 types at half voltage
  in surge or low-impedance use; polymer 10 % under up to 10 V, 20 % above. Known to us from summaries.
- **Yageo, [RC series resistors](https://yageogroup.com/content/datasheet/asset/file/PYU-RC_GROUP_51_ROHS_L)**. Power and maximum voltage by size: 0402 1/16 W 50 V, 0603 1/10 W 75 V, 0805 1/8 W 150 V, 1206 1/4 W 200 V. Known to us from a summary.
- **Accendo, [Basics of derating](https://accendoreliability.com/basics-derating-electronic-components/)** and **Altium, [Resistor derating](https://resources.altium.com/p/resistor-derating-improve-mean-time-between-failure)**. Secondary. Half power, and 50 to 70 % of rated voltage for MLCCs.
- **Andrew Zonenberg, [checklist](https://github.com/azonenberg/pcb-checklist)**. State the ratings, allow for bias, keep MLCCs away from break lines.

## Threads

- [Derating at DC bias](https://www.reddit.com/r/AskElectronics/comments/d2rc97/capacitor_derating_at_dc_bias_whats_up_with/). All class 2 dielectrics lose capacitance, C0G does not. A curve that looks miraculous was a datasheet error.
- [Choosing MLCCs in practice](https://www.reddit.com/r/PrintedCircuitBoard/comments/1n9374a/how_do_you_choose_mlcc_capacitors_in_practice/). C0G for signals, X7R for power, twice the working voltage. Learn one or two makers' tools.
- [Capacitors cracked at depaneling](https://www.reddit.com/r/PrintedCircuitBoard/comments/gsmdd9/tell_me_your_terrible_pcb_manufacturing_stories/). 20 % of one small board failed.
- [Schottky leakage lighting an LED](https://www.reddit.com/r/PrintedCircuitBoard/comments/1ps12eu/mistakes_on_a_pcb_nothing_is_prefect/) and [singing capacitors](https://www.reddit.com/r/PrintedCircuitBoard/comments/1rkewbw/pcb_review_second_go_at_the_esp32_2in1_relay/).

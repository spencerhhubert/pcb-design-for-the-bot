# Protection, regulators and USB: sources

Behind [protection](../../skills/pcb-design/schematic/protection.md) and [USB](../../skills/pcb-design/schematic/usb.md). Read October 2026.
USB coupling documents are in [the process notes, X11](../fabrication/jlcpcb-process-notes.md#x11-usb-coupling-and-complete-topology);
GMSL2 protection is in [primary-sources.md](../testing/primary-sources.md#serial-link-error-testing-and-gmsl2).

## Manufacturer documents

- **TI, [SLVA139, Reverse current/battery protection](https://www.ti.com/lit/an/slva139/slva139.pdf)**, Jeff Falin, 2003. A series diode costs voltage;
  a low-side N-FET or high-side P-FET with its body diode in the direction of normal current costs only RDS(on).
- **TI, [SLVA680A, ESD protection layout guide](https://www.ti.com/lit/an/slva680/slva680.pdf)**, 2022. TVS at the connector, no stubs, little inductance to ground.
- **Linear Technology, [AN88](https://www.analog.com/media/en/technical-documentation/application-notes/an88f.pdf)**. Plugging a live supply into ceramic input capacitors can ring to about twice the voltage.
- **Semtech, [TVS: it's just a diode, right?](https://blog.semtech.com/tvs-its-just-a-diode-right-part-two)** and **Littelfuse, [TVS diodes](https://www.newark.com/pdfs/techarticles/littelfuse/TVS_Diodes.pdf)**.
  Standoff voltage above normal operation; clamping voltage at the surge current below the protected part's maximum. Known to us from summaries.
- **Bourns, [Multifuse PTC guide](https://www.bourns.com/pdfs/mfsolgd.pdf)**. Choose hold current at the hottest ambient, where it can be half the 25 °C value. PTCs are slow and drift after tripping. Known to us from a summary.
- **Nexperia, [BAS316](https://www.lcsc.com/datasheet/C109218.pdf)** and **[PMEG6010CEH/CEJ](https://www.lcsc.com/datasheet/C406049.pdf)**, and **CJ, [B5817WS to B5819WS](https://www.lcsc.com/datasheet/C22624.pdf)**.
  Reverse leakage. Nexperia warns that a Schottky can run away thermally when reverse losses matter. Our estimate
  from the curves: a worst-case B5819WS at 24 V reverse runs away near 50 °C ambient, a typical one near 90 °C. A BAS316 leaks nanoamps.
- **USB 2.0 specification, §7.2.4.1**. 1 to 10 µF total on VBUS at attach. Cited through reviewers; not read in the specification.

## Articles and checklists

- Arya Voronova, [All about USB-C: resistors and e-markers](https://hackaday.com/2023/01/04/all-about-usb-c-resistors-and-emarkers/), Hackaday, 2023.
  Each CC pin needs its own 5.1 kΩ. One shared resistor fails with e-marked cables, and none at all works only from A-to-C cables.
- Andrew Zonenberg, [PCB checklist](https://github.com/azonenberg/pcb-checklist). Fuse and reverse protection at the inlet, inrush, regulator ratings and output capacitor ESR, current-limited power outputs, ESD on every line that leaves the board.

## Failures people reported

Forum threads: each shows that a mistake happens, not how often.

- [LT1766-5 fitted with an external divider](https://www.reddit.com/r/AskElectronics/comments/1c25x4c/my_pcb_designer_picked_the_wrong_component_caused/). The output ran high and burned a part. Put full ordering codes in the BOM, and power new designs current limited.
- [Fixed regulator with its feedback pin open](https://www.reddit.com/r/AskElectronics/comments/1oc1ams/why_is_the_output_voltage_of_my_buck_converter/). The output sat at the input voltage. Fixed parts still need feedback connected.
- [USBLC6 wired to the wrong pins](https://www.reddit.com/r/PrintedCircuitBoard/comments/1mlyewk/review_request_broke_15_year_olds_first_pcb/). It shorted 5 V to ground. Also: inductor saturation, and USB-C shells with through-hole tabs.
- [27 kΩ instead of 27 Ω in the USB lines](https://www.reddit.com/r/KiCad/comments/1n0xkkg/rp2040_dont_show_up_as_usb_device/).
- [ESP32 board burned when plugged in](https://www.reddit.com/r/AskElectronics/comments/1p8k2i1/help_esp32_got_fried_when_i_plugged_it_in/). Cause disputed: hot-plug overshoot or 5 V on a 3.3 V pin.
- [Too much capacitance on VBUS](https://www.reddit.com/r/PrintedCircuitBoard/comments/1jardzp/review_request_esp32_board_for_controlling_servos/), added up over several parts.
- [No flyback diodes on solenoids](https://www.reddit.com/r/PrintedCircuitBoard/comments/1oox71b/pcb_review_first_attempt_at_an_esp32_module/), and PWR_FLAG used to silence a warning.
- [TVS drawn upside down](https://www.reddit.com/r/PrintedCircuitBoard/comments/1nahpte/review_request_rc_esp32_controller/), and one connector type used for two voltages.
- [ESD array fitted backward on I2C](https://www.reddit.com/r/PrintedCircuitBoard/comments/1ps12eu/mistakes_on_a_pcb_nothing_is_prefect/).
- [No capacitance before a load switch; regulators back-fed from their outputs](https://www.reddit.com/r/PrintedCircuitBoard/comments/a89js7/what_did_you_learn_this_year/).
- [USB power levels and undersized slide switches](https://www.reddit.com/r/AskElectronics/comments/kmdooa/help_validate_my_first_pcb_usbc_liion/) on a Li-ion charger.
- [Is this ESD protection overkill?](https://www.reddit.com/r/PrintedCircuitBoard/comments/13lvm1f/is_this_esd_protection_overkill/) Contested for hobby boards. The skill adds cheap protection at connectors.

# Sourcing and datasheets: sources

Behind [part selection](../../skills/pcb-design/parts/selection.md) and [datasheets](../../skills/pcb-design/parts/datasheets.md). Read October 2026; service terms change.

## Assembler's terms

- JLCPCB, [Assembly FAQ](https://jlcpcb.com/help/article/pcb-assembly-faqs) and [capabilities](https://jlcpcb.com/capabilities/pcb-assembly-capabilities). Basic parts load free,
  extended parts cost about USD 3 each, and preferred extended parts are exempt on Economic orders.
- JLCPCB, [Parts pre-order](https://jlcpcb.com/help/article/what-is-jlcpcb-parts-pre-order-service) and [your own parts library](https://jlcpcb.com/help/article/how-to-build-your-own-parts-library-in-jlcpcb). Buy parts ahead for your own assembly orders.
- JLC, [Basic versus Preferred](https://jlccnc.com/help/answers/detail/837-What-is-the-practical-difference-between-Basic-and-Preferred). Known to us from a summary.

## Reading datasheets

- Analog Devices, [Absolute maximum ratings and thermal resistances](https://www.analog.com/en/resources/technical-articles/data-sheet-intricacies-absolute-maximum-ratings-and-thermal-resistances.html), with
  [Toshiba](https://toshiba.semicon-storage.com/ap-en/semiconductor/knowledge/faq/linear_led-drivers/what-are-the-differences-between-the-absolute-maximum-ratings.html) and
  [ROHM](https://fscdn.rohm.com/en/products/databook/applinote/discrete/diodes/absolute_maximum_rating_and_electrical_characteristics_of_diodes_an-e.pdf). Absolute maximums are stress limits, not operating conditions. Known to us from summaries.
- TI, [SLUA271, QFN and SON attachment](https://www.ti.com/lit/an/slua271c/slua271c.pdf), Rev C, 2023. θJA assumes a JEDEC board, and the exposed pad must be soldered.
- For modules, the module's datasheet overrides the chip's: some chip pins are already used by its flash or memory ([MCU sources](../schematic/mcu-and-signals.md)).

## The quirk table

Each row of the table in [datasheets](../../skills/pcb-design/parts/datasheets.md) was read in the maker's own document on 2026-12-26. Primary.

- Raspberry Pi, [Hardware design with RP2040](https://datasheets.raspberrypi.com/rp2040/hardware-design-with-rp2040.pdf). 1 uF at the regulator's input and output, 27 ohm in the USB lines close to the chip, 1 kohm at the crystal chosen there.
- Advanced Monolithic Systems, [DS1117](http://www.advanced-monolithic.com/pdf/ds1117.pdf). "22 uF solid tantalum on the output will ensure stability"; minimum load 5 mA typical, 10 mA at most. Copies of this chip from other makers have their own datasheets.
- TI, [TPS560430](https://www.ti.com/lit/ds/symlink/tps560430.pdf): EN "do not float". [DRV8833](https://www.ti.com/lit/ds/symlink/drv8833.pdf), rev E: internal pulldown on nSLEEP, 2.2 uF at VINT, 0.01 uF from VM to VCP. [TXS0108E](https://www.ti.com/lit/ds/symlink/txs0108e.pdf), sections 7.3.3 and 7.3.5: capacitive load and pull resistors.
- WCH, [CH340](https://cdn.sparkfun.com/assets/5/0/a/8/5/CH340DS1.PDF), a copy hosted by SparkFun. V3 to a 0.1 uF capacitor at 5 V, to VCC at 3.3 V.
- Espressif, [ESP32-S3](https://www.espressif.com/sites/default/files/documentation/esp32-s3_datasheet_en.pdf). Strapping pins GPIO0, 3, 45 and 46; the table of power-up glitches.

## What goes wrong

- r/PrintedCircuitBoard wiki, [BOM tips](https://www.reddit.com/r/PrintedCircuitBoard/wiki/bom_review_tips). Not to be copied, so read it there. The skill's habits in its own words: check stock when you add a part, before layout and before ordering; merge part numbers.
- [JLCPCB assembly, when things go wrong](https://www.reddit.com/r/electronics/comments/1sbbcdl/warning_jlcpcb_assembly_service_when_things_go/). Commenters find special-order parts behind most of the horror stories.
- [LT1766 or LT1766-5](https://www.reddit.com/r/AskElectronics/comments/1c25x4c/my_pcb_designer_picked_the_wrong_component_caused/). Use complete ordering codes, plus the marking code.
- [An AD8630 that was not one](https://www.reddit.com/r/AskElectronics/comments/1vxn099/when_is_an_ad8630_not_an_ad8630/). Remarked parts exist.
- [Manufacturing stories](https://www.reddit.com/r/PrintedCircuitBoard/comments/gsmdd9/tell_me_your_terrible_pcb_manufacturing_stories/). A pinout changed with no new part number; two land patterns on one reel.
- [Biggest layout mistakes](https://www.reddit.com/r/PrintedCircuitBoard/comments/y94v50/in_2022_what_do_you_think_are_the_biggest/). Check that parts are available at the assembler before layout.

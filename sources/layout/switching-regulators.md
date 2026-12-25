# Switching regulator layout: sources

Behind [switching regulators](../../skills/pcb-design/layout/switching-regulators.md). Read October 2026.

- **TI, [Five steps to a great PCB layout for a step-down converter](https://www.ti.com/lit/pdf/slyt614)**, Chris Glaser, SLYT614, 2015.
  Copying the evaluation board is the safest option. Place and route the input capacitor first, without vias.
  Keep the switch node small, the output capacitor close to power ground, the feedback short and quiet, and join quiet and power ground at the exposed pad. One via per amp.
- **TI, [Five steps to a good PCB layout of a boost converter](https://www.ti.com/lit/an/slva773/slva773.pdf)**, SLVA773, 2016. In a boost the output capacitor
  comes first, because its current is pulsed. The input side is less critical.
- **TI, [AN-1149, Layout guidelines for switching power supplies](https://www.ti.com/lit/an/snva021c/snva021c.pdf)**, SNVA021C, 2013. 15 mil per amp at least, a via per
  200 mA, feedback far from the inductor, and current loops that turn the same way.
- **ROHM, [PCB layout techniques of buck converter](https://fscdn.rohm.com/en/products/databook/applinote/ic/power/switching_regulator/converter_pcb_layout_appli-e.pdf)**, 60AN066E, 2024.
  The hot loop is the difference between the two switch states' paths. A 0.1 to 0.47 µF bypass belongs at the
  IC; every millimeter counts. Thermal vias 0.3 mm on a 1.2 mm pitch, 1 mm of width per amp. It advises no
  ground under the inductor, where most others keep the plane.
- **Analog Devices, [AN-136](https://www.analog.com/en/resources/app-notes/an-136.html)**, Henry Zhang. Smallest hot loop, and a ground layer between power parts and small signals. Known to us from a summary.
- **Todd Hubing** ([talk](https://resources.altium.com/p/keynote-common-pcb-layout-mistakes-cause-emc-compliance-failures-altiumlive-2022)). Converter layout is one of the top EMC failures, and nets that overlap across a filter bypass it.
- **Espressif** ([rf.md](rf.md)). Keep converters and unshielded inductors away from the crystal and antenna.

**The disagreement:** 0.2 A per via (AN-1149), 1 A (SLYT614, SLVA773), and more in Brooks' simulations ([power-distribution.md](power-distribution.md)).

LDO thermal figures: SOT-23 near 179 °C/W and TO-263 near 20 °C/W come from TI AN-2020 ([thermal.md](thermal.md)); SOT-223 and DPAK are typical datasheet ranges.

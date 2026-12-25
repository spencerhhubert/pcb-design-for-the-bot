# Signal integrity: sources

Behind [signal integrity](../../skills/pcb-design/layout/signal-integrity.md). Read October 2026. Hubing is introduced in
[grounding.md](grounding.md). Channel-model documents are in [primary-sources.md](../testing/primary-sources.md#loss-reference-planes-and-channel-models),
differential pairs in [routing technique](../routing/technique.md).

## When a trace is a transmission line

- Eric Bogatin, [Rules of thumb](https://colorado.edu/faculty/bogatin/publications/rules-thumb) (EDN). Each rule states
  its assumptions. Bandwidth is 0.35 / rise time (1); signals travel about 15 cm/ns in FR-4 (3); a
  [stub](https://www.edn.com/how-long-a-stub-is-too-long-rule-of-thumb-18/) should be under 0.75 cm divided by the bit rate in Gb/s (18); corners do not matter until very high frequencies (24).
- Eric Bogatin, [The critical length of a transmission line](https://www.polarinstruments.com/support/cits/Critical_length.pdf), 2004.
  A trace is a lumped capacitor when its delay is under a third of the rise time. At 0.5 ns that is about 1 inch.
- Todd Hubing, [Other good EMC design guidelines](https://learnemc.com/other-good-emc-design-guidelines). Match the
  termination when the delay exceeds half the transition time, but first slow the edge. Keep critical nets
  at least twice their height from the board edge, and unrelated traces out of the space between a connector and its device.
- The 1 to 10 ns edge range in the skill is typical of microcontroller outputs. Read your part's own table.

## Crosstalk and spacing

- Eric Bogatin, [Rule of thumb 20](https://www.edn.com/how-far-is-far-enough-signal-line-spacing-for-acceptable-near-end-crosstalk-rule-of-thumb-20/).
  An edge-to-edge gap of twice the width keeps near-end crosstalk below 5 % on a 50 ohm bus.
- Howard Johnson, [Mitigating crosstalk](https://www.sigcon.com/Pubs/news/6_01.htm). Once the separation exceeds the
  height over the plane, doubling it cuts crosstalk to about a quarter.
- Eric Bogatin, [Robust crosstalk design rules](https://www.edn.com/robust-crosstalk-design-rules/), 2013. Stripline
  gaps between channels: 1 to 1.5 widths for -30 dB, 3 to 4 widths for -50 dB.
- Marius Rangu, [EMC design right first time, part 7](https://www.edn.com/getting-emc-design-right-first-time-part-7-crosstalk/), 2014.
  Near-end crosstalk does not grow with coupled length, far-end does, and stripline has no far-end crosstalk.
- Where the 3W and 20H rules come from: [Mortensen's slides](http://valpont.s3-us-west-2.amazonaws.com/uploads/20160407180156/EMI_Mortensen.pdf),
  [PCBWay](https://www.pcbway.com/helpcenter/design_instruction/Common_Rules_for_PCB_Routing.html) and
  [JLCPCB](https://jlcpcb.com/blog/pcb-design-rules-best-practices) repeat them without a derivation, and we found no primary one.
- Our arithmetic: on a 50 ohm board 3W between centers is a gap of about 4H, so the rule works. It says nothing where width was chosen for current.

## Guard traces

- Howard Johnson, [Guard traces](https://www.sigcon.com/Pubs/news/15_02.htm). Useful at audio frequency on two-layer
  analog boards. Over a solid plane they add little; height and separation do the work.
- Eric Bogatin and Bert Simonovich, [Guard traces: love them or leave them?](https://www.signalintegrityjournal.com/articles/1341-guard-traces-love-them-or-leave-them), 2019.
  Simulated: spacing alone took microstrip from 3.8 to 0.8 %. A guard helped only in stripline, shorted at both ends, and a badly terminated one made it worse.
- Eric Bogatin, [Pathological design features](https://resources.altium.com/p/pathological-design-features). Pours and guards do not make up for a missing return path.

## Precision grounds

- Howard Johnson, [Reason for ground split](https://www.sigcon.com/Pubs/news/9_04.htm). Justified only for high-resolution
  converters. The remedy stressed is routing the input straight to its amplifier, away from the processor.

## Crystals and clocks

- ST, [AN2867, Oscillator design guide](https://www.st.com/resource/en/application_note/an2867-oscillator-design-guide-for-stm8afals-stm32-mcus-and-mpus-stmicroelectronics.pdf).
  Short tracks, a grounded guard ring, local ground joined at the microcontroller, fast signals kept away.
  32 kHz oscillators are the most sensitive. ST's separate local ground reads like a split; the skill keeps the plane whole and uses a guard pour on top.
- Espressif, [ESP32 layout guide](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32/pcb-layout-design.html).
  Crystal 2.0 to 2.7 mm from the chip, no vias on clock traces, stitching around them, no inductors or converters nearby.

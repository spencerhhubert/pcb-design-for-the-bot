# Stackup and layer count: sources

Behind [stackup](../../skills/pcb-design/layout/stackup.md). Read October 2026. Authors are introduced in [grounding.md](grounding.md).

## Choosing the layers

- **Rick Hartley**, [grounding talk](https://www.youtube.com/watch?v=ySuUZEjARPY) and
  [stackup interview](https://resources.altium.com/p/pc-board-stack-up-best-practices-with-rick-hartley) (2018, hosted by a CAD vendor).
  - Against power and ground on layers 2 and 3 of a 1.6 mm board: the planes are about 1 mm apart, which is a
    poor supply path at today's edge rates. The same for layers 2 and 5 of six.
  - Against one ground plane serving three signal layers.
  - For ground on both inner layers when density allows, or signals inside with stitched ground pours outside;
    the second fixed a board by 15 to 16 dB. For six layers: signals on 1, 3, 5 and ground on 2, 4, 6.
  - When a signal changes reference planes its field has to follow. Capacitors help only at low frequency.
  - The author later withdrew an older stackup paper of their own, because edges are now faster.
- **Kenneth Wyatt**, [Design PCBs for EMI, part 2](https://www.edn.com/design-pcbs-for-emi-part-2-basic-stack-up/), EDN. EMC consultant.
  Four layers as signal+power, ground, signal+power, ground, or signal, ground, ground, signal+power, with the grounds
  stitched about every 1 cm. On two layers, run a ground return beside signals.
- **Henry Ott**, PCB stack-up [part 2](https://hott.shielddigitaldesign.com/techtips/pcb-stack-up-2.html) and
  [part 3](https://hott.shielddigitaldesign.com/techtips/pcb-stack-up-3.html). Accepts signal, ground, power, signal
  when the signals are within 0.25 mm of the planes; rates ground on both outer layers best for four.
- **Eric Bogatin**, [Seven habits of successful 2-layer board designers](https://www.signalintegrityjournal.com/blogs/12-fundamentals/post/1207-seven-habits-of-successful-2-layer-board-designers).
  Parts, signals and power on top, ground below, short cross-unders with a return strap. No copper fill, which others dispute.
- **Espressif**, [ESP32-S3 layout guide](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/pcb-layout-design.html).
  Four layers: parts and signals, whole ground, power with few signals, few signals.
- **Infineon AN91445** (link in [rf.md](rf.md)). Four layers for RF; a two-layer RF board should be 0.8 mm or thinner.
- **TI**, [SLLA414A](https://www.ti.com/lit/an/slla414/slla414.pdf), Table 4-2. Rates all its four-layer examples "bad" for EMC and asks for six when there are fast signals.
- **Keith Armstrong** (link in [grounding.md](grounding.md)). Two more layers cost 20 to 25 % on the bare board, a 2007 figure.
- **Sierra Circuits**, [Hartley's recommendations](https://www.protoexpress.com/blog/rick-hartley-pcb-design-recommendations-to-minimize-emi/)
  and [grounding](https://www.protoexpress.com/blog/how-grounding-controls-noise-and-emi-by-rick-hartley/). A fab's summary: every signal and power layer one dielectric away from ground.
- **Altium articles** on [4-layer SIG/GND/SIG/PWR](https://resources.altium.com/p/siggndsig-pwrgnd-stackups-will-work-4-layer-pcbs),
  [power planes as return paths](https://resources.altium.com/p/should-you-use-your-power-plane-as-a-return-path) and
  [orthogonal routing](https://resources.altium.com/p/case-against-orthogonal-trace-routing-multilayer-pcbs). Secondary. Crossing
  adjacent layers at right angles does not cure crosstalk at fast edges; a ground plane between them does.

**The disagreement:** Ott accepts signal, ground, power, signal with thin outer dielectrics; Hartley rejects it. Wyatt and Altium favor two inner grounds.

## Dimensions and impedance

- **JLCPCB**, [controlled impedance stackups](https://jlcpcb.com/impedance), read October 2026. Primary for its own builds.

  | 1.6 mm stackup | Outer prepreg | Core |
  |---|---|---|
  | JLC04161H-7628 | 0.2104 mm | 1.065 mm |
  | JLC04161H-3313 | 0.0994 mm | 1.265 mm |
  | JLC04161H-2116 | 0.1164 mm | 1.265 mm |
  | JLC04161H-1080 | 0.0764 mm | 1.265 mm |
  | JLC06161H-7628 | 0.2104 mm (0.2028 middle) | 0.4 mm, two |
  | JLC06161H-3313 | 0.0994 mm (0.1088 middle) | 0.55 mm, two |

  Outer copper 0.035 mm, inner 0.0152 mm. Prepreg Dk about 4.4 (7628), 4.1 (3313), 4.16 (2116), 3.91 (1080).
- **Eric Bogatin**, [Rule of thumb 27](https://www.edn.com/what-is-the-aspect-ratio-for-50%cf%89-microstrip-rule-of-thumb-27/). A 50 ohm microstrip on FR-4 is about twice as wide as its dielectric is thick.
- **Construction data that does not add up:** see the Sunstone sheet in [primary-sources.md](../testing/primary-sources.md#stackup-construction-data).

### Our calculations

Hammerstad-Jensen microstrip with 35 µm copper and no mask; coplanar lines by conformal mapping. Estimates: use the fab's calculator for the real board.

- 50 ohm widths: 0.372 mm on 7628, 0.206 on 2116, 0.175 on 3313, 0.135 on 1080.
- Two layers, 1.6 mm: 2.80 mm microstrip, or coplanar 1.00, 1.23 and 1.41 mm with 0.15, 0.20 and 0.25 mm gaps.
- Delay 5.6 to 6.1 ps/mm.
- Plane capacitance: 37 pF/cm² at 0.1 mm, 16 at 0.25 mm, 3.8 at 1.065 mm.

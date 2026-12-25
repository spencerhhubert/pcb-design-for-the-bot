# Grounding and return current: sources

Behind [grounding](../../skills/pcb-design/layout/grounding.md) and [planes and pours](../../skills/pcb-design/routing/planes-and-pours.md).
Other layout files refer to the authors described here. Read October 2026.

## The people cited most

### Rick Hartley, "How to Achieve Proper Grounding"

- [Talk, Altium Academy](https://www.youtube.com/watch?v=ySuUZEjARPY). Retired principal engineer, L-3 Avionics;
  a widely followed teacher of PCB and EMC design. Taken from the automatic captions, so wording is approximate.
- Above about 20 kHz the return current runs under its trace, and rise time, not clock rate, sets the frequency.
- A trace over a slot in the plane radiated 20 to 30 dB more than one over solid copper (a relayed
  comparison). Never route across a plane split; a two-layer board of criss-crossed traces is worse still.
- Split analog and digital ground only when the analog signals are well below 20 kHz and cannot be separated
  by placement. Split power planes instead, and keep the ground whole.
- Crossing a split power plane is tolerable only with that plane within 8 mil of ground. In Archambeault's
  measurement it cost 20 to 40 dB, and bridging capacitors stopped helping above a few hundred MHz.
- Give a digital layer change a return via nearby, and a sensitive analog one about four around it.

### Rick Hartley, "RF / Microwave PC Board Design and Layout"

- [Slides](https://wwwold.jlab.org/eng/eecad/pdf/050rfdesign.pdf), undated, about 2000 to 2005. RF rules, stricter than a slow board needs.
- Pour ground on unused areas of every layer, stitched every twentieth of a wavelength or closer, without
  thermal reliefs. Remove pours too small to take a via.
- Route in layer pairs, each over its own ground. Keep digital, analog and RF routing inside their own areas.
- Its ladder of capacitor values is contested: see [power-distribution.md](power-distribution.md).

### Henry Ott

- [Grounding of mixed-signal PCBs](https://hott.shielddigitaldesign.com/techtips/split-gnd-plane.html) and
  [Partitioning and layout of a mixed-signal PCB](https://www.eetimes.com/partitioning-and-layout-of-a-mixed-signal-pcb-3/), 2001.
  Author of the textbook *Electromagnetic Compatibility Engineering*.
- One solid plane, partitioned by placement: analog routed only in the analog area, digital only in the
  digital area, on every layer. One stray trace undoes it. The converter straddles the boundary, with AGND and DGND tied to the same plane.
- Share of return current within ±x of a trace at height h: 70 % at 2h, 87 % at 5h, 94 % at 10h, 97 % at 20h.
  This matches (2/π)·atan(x/h), which gives 50 % at 1h.
- Exceptions: medical isolation, noisy industrial outputs, and converters of 14 bits and up whose LSB is
  below the ground noise. If split, use one bridge as wide as the IC and route every crossing over it.

### Todd Hubing

- LearnEMC: [PCB layout for EMC](https://learnemc.com/pcb-layout),
  [Some of the worst EMC design guidelines](https://learnemc.com/some-of-the-worst-emc-design-guidelines) and
  [Not so good EMC design guidelines](https://learnemc.com/not-so-good-emc-design-guidelines).
  [Conference talk on common layout mistakes](https://resources.altium.com/p/keynote-common-pcb-layout-mistakes-cause-emc-compliance-failures-altiumlive-2022), 2022.
  Bogatin's [summary](https://www.signalintegrityjournal.com/blogs/4-eric-bogatin-signal-integrity-journal-technical-editor/post/1978-worst-design-practices-for-controlling-emc-problems).
  Professor emeritus at Clemson and past president of the IEEE EMC Society.
- Do not gap a ground plane. Isolated grounds are called the most common layout mistake; most boards need one ground symbol.
- Connect parts to planes with vias, not ground traces. On boards with solid planes, ground fill on other layers usually adds nothing.
- Keep the connectors together on one edge or corner and bond to the chassis there. 1 mV between two parts of an
  accidental antenna can fail an emissions test. No ferrites in ground connections.
- Not worth the worry: right-angle corners, the 3W rule, perimeter via fences (which can form a resonant cavity). For the 20-H rule, 2 to 3 H is plenty.

### Keith Armstrong, "Design Techniques for EMC, part 5: PCB design and layout"

- [PDF, The EMC Journal, 2007](https://www.nutwooduk.co.uk/pdf/128424618153773750DesignTechPart5%281st%29.PDF) and
  [web version](https://www.nutwooduk.co.uk/archive/keitharmstrong/design_techniques5.html). EMC consultant and trainer. The host's certificate has expired. Fab capabilities are dated.
- A solid 0 V plane is the cheapest EMC measure there is. Extend it 3 mm, better 6 mm, beyond parts and traces.
- No gap in a plane larger than a hundredth of a wavelength: about 1.5 mm for 1 GHz in FR-4. Keep antipads small so they do not merge into slots.
- Bond parallel ground planes at least every tenth of a wavelength. Bond pours to the plane every 5 to 15 mm at irregular spacing.
- No thermal reliefs on ground connections except for leaded parts that are machine soldered.
- A track is about 1 nH per mm, so it is no reference above about 1 MHz.
- Two-layer boards: put the traces on one layer and keep the other as solid as you can. In one product that
  raised immunity from 5 to 50 V/m at 900 MHz. If both layers must route, cross at right angles and stitch the fills into a dense mesh.
- If a split is unavoidable, add pads so it can be bridged, test both ways, and remove it if bridging wins.
- Bond the plane to the chassis near connectors with short connections, every 50 to 100 mm on fast boards.

## Measurements and shorter sources

- Bruce Archambeault, [Resistive vs. inductive return current paths](https://ewh.ieee.org/soc/emcs/acstrial/newsletters/spring08/design_tips.pdf),
  IEEE EMC Society Newsletter, 2008. For a U-shaped trace the return moves under the trace above about 800 kHz.
- Eric Bogatin, [The case for split ground planes](https://www.signalintegrityjournal.com/articles/2982-the-case-for-split-ground-planes), 2023, and
  [Ground rules for grounding](https://www.signalintegrityjournal.com/blogs/4-eric-bogatin-signal-integrity-journal-technical-editor/post/502-ground-rules-for-grounding).
  The only defensible split runs parallel to every signal, and its benefit is small; crossing one brings reflection, crosstalk and EMI together.
- Eric Brock and Mike Steinberger, [Return current transition between planes](https://www.signalintegrityjournal.com/articles/1547-return-current-transition-between-planes), 2020.
  Measured. Return current couples directly between close planes; return vias mostly suppress resonances. A softer position than "a ground via at every signal via".
- TI, [Grounding in mixed-signal systems demystified, part 2](https://www.ti.com/lit/an/slyt512/slyt512.pdf), SLYT512, 2013. One plane, partitioned, following Ott.
- Analog Devices, [MT-031, Grounding data converters](https://www.analog.com/media/en/training-seminars/tutorials/mt-031.pdf).
  Tie AGND and DGND together at the converter; still describes joining split planes there. Known to us from summaries only.
- Ignacio de Mendizabal, [Myths and legends of EMI in PCB design](https://interferencetechnology.com/myths-and-legends-of-emi-in-pcb-design/).
  Split planes cause more EMC failures than the other myths listed.
- MIT, [PCB class, lecture 6](https://pcb.mit.edu/lectures/slides/IAP2026PCBClassLecture06.pdf), 2026. Course slides: reliefs help hand
  soldering, avoid copper islands. One slide accepts weakly joined ground planes, against everyone above.
- All About Circuits, [USB cable shield connection](https://forum.allaboutcircuits.com/threads/usb-device-cable-shield-connection-grounding-it-or-not.58811/).
  A forum thread showing that practice is split between a direct bond and a resistor with a capacitor. The skill follows Hubing and Armstrong: an RF bond at the connector.

## Where the sources disagree

- **Split grounds.** Ott, Armstrong, Hubing, Bogatin and Hartley: partition, do not split. Older converter notes,
  TI's motor-driver note (SLVA959) and Espressif's advice on motor grounds still describe separate grounds.
- **Stitching distance.** Hartley λ/20, Armstrong λ/10, Wyatt about 1 cm. Hubing would spread vias over the board rather than fence the edge.
- **Return via at each layer change.** TI, Philips and Ethernet guides: always. Brock and Steinberger: place them where they help.

## Values the skill settled on

- Ground via within 1 to 2 mm of a signal's layer change. TI allows 5 mm; the measurements say it is insurance.
- Fast traces at least 5h from a plane edge, preferably 2 to 3 mm. Hubing's floor is 2h, TI asks 2.3 mm, Armstrong 3 mm.
- Pour stitching every 5 to 15 mm, and about 3 mm near 2.4 GHz circuits. Our arithmetic: λ in FR-4 is about
  60 mm at 2.44 GHz between planes (εr 4.3) and 69 mm in microstrip.

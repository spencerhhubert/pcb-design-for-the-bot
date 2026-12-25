# Routing technique: sources

Behind the [routing folder](../../skills/pcb-design/routing/workflow.md): pairs, length matching, corners, fanout, vias, fab limits
and reliefs. Read October 2026. Grounding, stackups, current and crosstalk are in [`layout/`](../layout/).
Conversions: 1 mil is 0.0254 mm; FR-4 delay is about 166 to 170 ps per inch.

## Corners

- Eric Bogatin, [Should you worry about 90 degree bends?](https://www.signalintegrityjournal.com/articles/2104-should-you-worry-about-90-degree-bends-in-circuit-board-traces), 2021.
  Measured and simulated. A corner adds about half a square of line capacitance, 8.5 fF at 5 mil width: no visible
  effect to 70 GHz at 5 mil, to about 25 GHz at 20 mil, and noticeable near 5 GHz at 120 mil.
- Howard Johnson, [Who's afraid of the big bad bend?](https://www.sigcon.com/Pubs/edn/bigbadbend.htm), 2000. About 1 ps on an
  8 mil line, 0.3 % reflection with 100 ps edges. The rule came from microwave work.
- Howard Johnson, [Your layout is skewed](https://www.sigcon.com/Pubs/edn/SkewedLayout.htm). The real cost is in pairs: the outer
  trace is longer. Balance left and right turns.
- Altium, [Slaying the right-angle bend dragon](https://resources.altium.com/p/slaying-900-right-angle-bend-dragon), with Bogatin. Calls acid traps a myth.
- JLCPCB, [Routing rules](https://jlcpcb.com/blog/pcb-routing-rules-best-practices), and Siemens,
  [Less obvious DFM violations](https://blogs.sw.siemens.com/pcbflow/2020/03/16/4-less-obvious-pcb-dfm-violations/), 2020. Fab and vendor
  blogs that still advise against acute angles; Siemens puts the risk in small enclosed pockets. The skill uses 45 degree corners, which cost nothing.

## Differential pairs and length matching

- Eric Bogatin, [Tight or loosely coupled pairs?](https://www.signalintegrityjournal.com/blogs/4-eric-bogatin-signal-integrity-journal-technical-editor/post/402-pop-quiz-use-tight-or-loosely-coupled-differential-pairs-to-reduce-cross-talk).
  At the same impedance and spacing, tightly coupled pairs have over twice the crosstalk. The distance to the plane matters most. Without a plane, tight coupling does help.
- Lee Ritchey, [A treatment of differential signaling](https://www.speedingedge.com/PDF-Files/DiffSigDesign.pdf), 2008. Tight coupling is
  unnecessary; set a "not closer than" gap. Work out the length tolerance from the receiver's edge: ±1.2 inch
  for LVDS in one example and about ±150 mil at 2.4 Gb/s, far looser than vendor rules.
- Lee Ritchey, [podcast interview](https://resources.altium.com/p/lee-ritchey-and-high-speed-digital-design-podcast). Glass weave can skew a
  10 Gb/s pair by tens of picoseconds; spread glass or routing about 15 degrees off axis helps. Not a concern below a few Gb/s.
- Howard Johnson, [Differential vias with grounds](https://www.sigcon.com/Pubs/edn/XtkDiffViaGnds.htm) and
  [Via to trace](https://www.sigcon.com/Pubs/news/8_01.htm). Ground vias beside a pair's vias stop crosstalk spreading. Do not split a pair around a via.
- TI, [SLLA414A, High-speed layout guidelines](https://www.ti.com/lit/an/slla414/slla414.pdf), 2026. Conservative, for TI parts.
  - Route these nets first, over solid ground. If the reference changes, stitch the planes within 200 mil.
  - Pairs 5 widths apart, 30 mil to other signals, 50 mil to clocks, 90 mil from the plane edge, 1.5 widths from voids.
  - Match length at the end where the mismatch is. Equal vias on both sides, stubs under 15 mil, no test points on the pair.
  - Coupling capacitors 0402 or smaller with the plane voided beneath. Through-hole USB connectors routed on the bottom.
  - USB 2.0 at 90 ohm ±15 %; within-pair skew of 5 mil for USB 3.
- TI, [SPRAAR7J, High-speed interface layout](https://www.ti.com/lit/an/spraar7/spraar7.pdf), 2023. Fiber weave, and a table of limits
  by device: 50 mil within a USB 2.0 pair, 5 mil within USB 3, PCIe, SATA and HDMI pairs.
- TI, [SNLA387, Ethernet PHY layout checklist](https://www.ti.com/lit/an/snla387/snla387.pdf), 2021. MDI under 2 inches, matched within
  20 mil at 1 Gb/s and 50 mil at 100 Mb/s, pairs 30 mil apart, no metal under the magnetics.
- Microchip, [AN 13.10, USB3300 layout](https://ww1.microchip.com/downloads/en/Appnotes/AN13.10-Application-Note-DS00002972A.pdf), 2019. A 90 ohm
  example, a plane extending 5 gaps to each side, and plugged thermal vias.
- Philips/NXP, [AN10373, PCI Express PHY layout](https://community.nxp.com/pwmxy87654/attachments/pwmxy87654/powerquicc/2284/2/philips_PCIe_pcb_routing_guide.pdf), 2005.
  5 mil within a pair, 20 mil between pairs, one to three stitching vias per pair at a layer change.
- AMD/Xilinx, [UG583, UltraScale PCB design](https://docs.amd.com/v/u/en-US/ug583-ultrascale-pcb-design), v1.13. Capacitor mounting
  inductance, BGA breakout, and DDR4 limits for these devices: data to strobe ±10 ps, address to clock ±8 ps.
- Phil Salmony, [High-speed PCB design tips](https://resources.altium.com/p/high-speed-pcb-design-tips): keep traces three dielectric
  heights apart. Robert Feranec, [USB on a 4-layer board](https://fedevel.com/forum/schematic-design-pcb-layout/11347-usb-controlled-impedance-on-4-layer-pcb-routing-on-l3): keep the pair short, on top, over the ground.

## Fanout, vias and fab limits

- TI, [SPRACA4, AM57xx BGA PCB design](https://www.ti.com/lit/an/spraca4/spraca4.pdf), 2017. Typical sizes for a full array:

  | Pitch | Via pad / hole | Trace | Micro vias |
  |---|---|---|---|
  | 0.8 mm | 18 / 8 to 10 mil | 4 to 5 mil | No |
  | 0.65 mm | 16 / 8 mil, alternate vias only | 4 mil | Otherwise yes, with 12 / 6 |
  | 0.5 mm | 10 / 5 mil | 3 mil | Yes |
  | 0.4 mm | 8 to 10 mil pad | 3 mil | Yes |

- Published limits, all changing over time: JLCPCB [capabilities](https://jlcpcb.com/capabilities/pcb-capabilities),
  [impedance](https://jlcpcb.com/impedance) and [via covering](https://jlcpcb.com/help/article/pcb-via-covering);
  [PCBWay](https://www.pcbway.com/capabilities.html); OSH Park [2 layers](https://docs.oshpark.com/services/two-layer/) and
  [4 layers](https://docs.oshpark.com/services/four-layer/). The values taken are in the skill's table.
- Summit Interconnect, [Land sizes for plated holes](https://summitinterconnect.com/blog/article/drill-plated-hole-ipc-rule-land-sizes/). A fab's reading
  of the IPC rules: Class 3 keeps 0.05 mm of external ring, Class 2 allows 90 degree breakout with a teardrop, and drills run 0.1 to 0.18 mm oversize depending on the finish.
- PCBWay, [Annular rings](https://www.pcbway.com/pcb_prototype/Annular_rings.html). Teardrops add strength and drilling tolerance.

## Thermal reliefs

- Armstrong and Hartley ([grounding.md](../layout/grounding.md)): none on surface-mount ground connections. TI: none on thermal vias. MIT and fab blogs: keep them where someone solders by hand.
- EEVblog, [How much current can thermal reliefs handle?](https://www.eevblog.com/forum/beginners/how-much-current-can-thermal-reliefs-handle/) and
  [PCB design practices](https://www.eevblog.com/forum/projects/pcb-design-practices/). Forum opinion: four spokes are fine around 10 A, and spokes can act as fuses.
- Our arithmetic: one 0.5 mm spoke in 1 oz copper carries about 1.4 A for a 10 °C rise by IPC-2221.
- A pour keeps copper between two pads only if the gap is at least twice the zone clearance plus the minimum width. Checked in [kicad-10-headless.md](kicad-10-headless.md).

## Where the sources disagree

- **Pair coupling and skew:** Bogatin and Ritchey say loose coupling is fine and work skew out from the edge. TI and other vendors want symmetry and 5 mil for the fastest links.
- **Corners:** no signal reason to avoid 90 degrees below tens of GHz (Bogatin, Johnson, Hubing), yet vendors and fabs still ask for 45 degrees.

The IPC standards (2221, 2152, 6012) are paid documents we did not read; their numbers come from the pages above.

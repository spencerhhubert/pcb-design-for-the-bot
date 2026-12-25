# EMC and ESD: sources

Behind [EMC and ESD](../../skills/pcb-design/layout/emc-esd.md). Read October 2026. Hubing, Armstrong and Hartley are introduced in [grounding.md](grounding.md).

- **Eric Bogatin, [Rule of thumb 31](https://www.edn.com/how-much-common-current-is-too-much-rule-of-thumb-31/)**. 5 µA of common-mode current on a 1 m cable is enough to fail FCC Class B at 100 MHz.
- **Todd Hubing** ([LearnEMC](https://learnemc.com/pcb-layout), [automotive layout slides](https://cecas.clemson.edu/cvel/Presentation_Slides/Automotive-Circuit-Board-Layout.pdf)). Connectors together on one edge.
  Below 100 MHz the antennas are cables and heatsinks, not traces. Common mistakes: isolated grounds, bypassed filters, converter layout, misused common-mode chokes.
- **Rick Hartley**. A few millivolts of coupling drives 10 to 30 µA of common-mode current.
- **TI, [SLVA680, ESD protection layout guide](https://www.ti.com/lit/pdf/slva680)**, Guy Yater. An 8 kV strike rises at about 40 A/ns, so 0.25 nH adds 10 V. Put the TVS as
  near the connector as rules allow, with no stub and no via before it, its ground via beside the pin, and unprotected traces kept away. The one place corners matter.
- **John Maas (IBM)**, in the [IEEE EMC newsletter](https://ewh.ieee.org/soc/emcs/acstrial/newsletters/spring08/design_tips.pdf). ESD falsely triggers reset lines: use a pull resistor with a small capacitor, or filter in firmware.
- **FCC, [KDB 996369 D04](https://apps.fcc.gov/kdb/GetAttachment.html?id=bNCiEdkFEKnHsZF9GHCNdg%3D%3D&desc=996369+D04+Module+Integration+Guide+V02&tracking_number=44637)**. A module's grant does not cover the
  host's own emissions; the host's maker must test those. Known to us from a summary.

## Where the sources disagree

- **20-H pullback of power planes:** Armstrong for, Hubing against (2 to 3 H is enough).
- **Via fences:** Armstrong and Infineon use them around RF; Hubing says a perimeter fence can resonate. The skill stitches pours and RF feeds and asks for no board-edge fence.
- **Corners:** irrelevant to emissions (Bogatin, Hubing). TI gives a real reason on an unprotected ESD entry trace.

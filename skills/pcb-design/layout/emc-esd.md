# EMC and ESD

What makes boards fail emissions and immunity tests, how cables and connectors
are handled, filtering at the board edge, ESD and TVS placement, and what a
board can claim about compliance. Read when placing connectors and their
protection parts, and before calling any board with fast logic, a radio or a
switching regulator done.

## What actually radiates

- **Cables radiate, driven by common-mode current.** About 5 uA of
  common-mode current on a 1 m cable at 100 MHz is enough to fail FCC Class B
  at 3 m. Traces and ICs rarely radiate much directly below 1 GHz; they push
  noise onto cables and heatsinks.
- **Common-mode current comes from voltage between the points where cables
  attach.** As little as 1 mV between two attachment points can fail a
  radiated test. Everything below aims to keep the board's reference quiet
  where cables leave it.

## The usual causes of failure

1. Split or gapped return planes, signals crossing gaps, several "grounds"
   ([grounding.md](grounding.md)).
2. A filter bypassed by layout: filtered and unfiltered copper overlapping on
   different layers or running side by side.
3. Switching converter layout: a large hot loop or a large SW node
   ([switching-regulators.md](switching-regulators.md)).
4. Decoupling through high-inductance connections, or caps of very different
   values in parallel ([power-distribution.md](power-distribution.md)).
5. Connectors on several edges with fast circuits between them; fast traces
   running beside I/O traces.
6. Edges faster than needed: maximum GPIO drive, no series resistors.
7. Clocks on outer layers near board edges or connectors.
8. Stackups where signal layers are far from their plane or share one
   ([stackup.md](stackup.md)).
9. Cable shields, connector shells and heatsinks left unbonded or bonded
   through long paths.
10. Common-mode chokes on unbalanced lines (they belong only on balanced
    pairs).

## Connectors, cables and filtering

- **All connectors on one edge or corner**, I/O protection and filter parts in
  a strip along it, each interface's device within about 2 cm of its
  connector, nothing unrelated in between ([placement.md](placement.md)).
- **Filter where the cable enters.** Ferrite, capacitor, common-mode choke and
  TVS sit right at the connector and return to the plane (or chassis) at the
  connector, so noise is shunted before it reaches the cable. Keep each
  filter's input side and output side apart; a filter's input trace running
  past its output trace is bypassed.
- **Common-mode chokes** only on genuinely balanced pairs (USB, Ethernet,
  CAN, RS-485). On a single-ended line with a ground return they convert
  modes and make things worse.
- **Bond shells and shields at the connector** ([grounding.md](grounding.md)).
- **Do not route high-frequency signals under I/O connectors or I/O filter
  parts.**

## Edges, heatsinks and planes

- Keep fast traces at least 5h (h = height above the plane), preferably 2 to
  3 mm, inside the plane edge; never route a clock along an edge with
  connectors.
- Pull power planes 1 to 3 mm back from the ground plane edge. Hubing calls
  the 20-H rule unnecessary in most cases; Armstrong still recommends it. Our
  call: 2 to 3 H.
- A heatsink is a good antenna: ground it, keep it small, and keep traces from
  running under or beside it.
- Hubing says not to worry about via fences around the board periphery,
  right-angle corners, or the 3W rule as EMC measures; spend the effort on
  return paths, filters and edge rates.

## ESD and TVS placement

An 8 kV contact discharge (IEC 61000-4-2) reaches about 30 A with a 0.8 ns
rise, about 4 x 10^10 A/s. Every 0.25 nH in the path adds 10 V.

First choose the [interface's protection topology](../schematic/protection.md#esd-on-connectors).
The connector-side rules below apply when that topology permits it; powered
AC-coupled links can require a TVS on the IC side of the capacitor.

- **TVS as close to the connector as the design rules allow.** The protected
  IC sits much farther from the TVS than the TVS is from the connector, so
  the surge prefers the TVS.
- **Route connector, then TVS pad, then onward to the IC.** No stub from the
  line to the TVS, and no via between the connector and the TVS. If a via is
  unavoidable, make the current reach the TVS pin before it reaches the via
  toward the IC.
- **TVS ground: via straight into the plane at the ground pin**, ideally
  several. This connection's inductance dominates the voltage the IC sees.
- **Keep unprotected traces away from the connector-to-TVS segment** on every
  layer; its fields couple into neighbors. Use straight runs or gentle curves
  on that segment, no sharp corners.
- A series resistor or ferrite after the TVS adds protection for slow lines.
- Buttons, touch pads and exposed metal need a defined discharge path to
  ground away from sensitive circuits. Keep reset and boot lines away from
  edges and give them RC filtering.

## Compliance: what a board can claim

- EMC compliance is tested on the finished product with its cables and
  enclosure (FCC Part 15 in the US, the EMC Directive in the EU). A layout
  can only be designed for margin.
- **A certified radio module's grant does not cover the host.** The host still
  needs unintentional-radiator testing (FCC Part 15 Subpart B) and must follow
  the module's integration rules (antenna, keep-out, approved antennas) to
  keep using the module's grant ([rf.md](rf.md)).
- Pre-compliance on a prototype (near-field probe and spectrum analyzer,
  common-mode current clamp on cables) finds most problems before a lab does.

Sources: [research notes](../../../sources/layout/emc-esd.md)

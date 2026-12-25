# Differential pairs and length matching

How to route differential pairs and nets with a length or skew budget, the
numbers to put in net classes and DRC rules, and corner practice. Read before
routing USB, Ethernet, HDMI, LVDS, MIPI, PCIe, DDR, or anything whose data
sheet gives an impedance or skew figure. The physics (rise time, critical
length, crosstalk) is in
[layout/signal-integrity.md](../layout/signal-integrity.md); impedance widths
in [layout/stackup.md](../layout/stackup.md).

## Before routing

- The interface's vendor layout guide (PHY, SoC, connector) is the first
  authority for that interface: it is what the part was validated against.
  Use the rules below where it is silent.
- Put the pair's width and gap from the stackup calculation in its net class
  (`diff_pair_width`, `diff_pair_gap`), and its gap, skew and uncoupled-length
  limits in the `.kicad_dru` ([headless-kicad](headless-kicad.md)).
- Name the nets with a common base and `_P`/`_N` (or `+`/`-`) so
  `inDiffPair()` rules and DRC treat them as a pair.

## Routing a pair

- Route both members together: same layer, same length, same number of vias,
  symmetric. Keep the gap constant; tight coupling is not required and does
  not reduce crosstalk from other nets (Bogatin, Ritchey). What breaks a pair
  is a changing gap (impedance jumps) and asymmetry (differential becomes
  common mode, which radiates).
- Never split a pair around a via, pad or other obstacle; go around it
  together (Johnson: the smallest asymmetry shows as differential noise).
- Over unbroken ground for the whole run; TI does not recommend referencing
  pairs to a power plane. Keep the width constant; after a BGA or connector
  escape that forces a neck, return to the impedance width within a few mm.
- Change layers as a pair, vias side by side, with ground vias beside them
  ([planes-and-pours](planes-and-pours.md)). Each via pair costs about
  0.25 dB (Philips, PCIe). One SoC vendor's limits: up to 4 vias per USB 2.0
  trace, 2 for USB 3, none for PCIe, SATA and HDMI.
- No stubs, test points or branches on the pair. A through-hole connector pin
  is a stub unless the pair connects on the far side of the board.
- AC coupling capacitors and ESD parts sit symmetrically on both members, in
  0402 or smaller; for multi-Gb/s links void the plane under the capacitor
  pads (TI).
- Keep pairs away from crystals, oscillators, switching regulators,
  magnetics and mounting holes (TI). Ethernet: no copper on any layer under
  the magnetics.
- Every corner makes the outer member longer. Balance left and right turns so
  skew cancels along the route, and orient parts so pairs enter and leave in
  the same direction (Johnson).

## Spacing to set in rules

- Pair to pair at least 5 widths; 0.75 mm (30 mil) to other signals; 1.27 mm
  (50 mil) to clocks (TI SLLA414).
- Ethernet MDI: pairs 0.75 mm apart, same-layer ground at least 3 widths from
  the traces (TI SNLA387).
- USB 2.0 (Microchip AN13.10): other lines and parts at least 5 times the
  pair gap away; cross the pair only on the far side of the plane.

## Length and skew matching

- Compute the budget from the edge, not from habit. Johnson: skew starts to
  matter near 10 % of the rise time. Ritchey: the window in which the two
  edges can cross on the straight part of the slope, at about 6.5 ps per mm
  (166 ps/in) in FR4. Over-tight matching wastes space on meanders and adds
  discontinuities of its own.
- Vendor numbers in common use (one vendor's guides; others differ):

| Interface | Within a pair | Other |
|---|---|---|
| USB 2.0 | 1.25 mm (50 mil) | 90 Ω ±15 % |
| USB 3.x, PCIe, SATA, HDMI | 0.13 mm (5 mil) | PCIe RX pair to pair 14 mm (550 mil) |
| Ethernet 1000BASE-T MDI | 0.5 mm (20 mil) | MDI under 50 mm (2 in), 100 Ω ±10 % |
| Ethernet 10/100 MDI | 1.27 mm (50 mil) | |
| DDR3/DDR4 (one FPGA family) | DQS and CK pairs 0.3 mm (12 mil) | DQ to DQS ±1.5 mm (±10 ps) |
| LVDS (Ritchey's calculation) | ±30 mm (400 ps) tolerated | |

- Compensate at the end where the mismatch arises (a bend, a pin offset), not
  wherever there is room (TI, Philips).
- Inside a pair, add small symmetric bumps on the shorter member: jog length
  at least 3 widths, spacing between jogs at least 3 widths, bump height no
  more than twice the normal gap (Philips).
- Single-ended meanders for bus matching: keep the meander's own segments at
  least 3 to 4 widths (or 4h) apart, or they couple and add less delay than
  their length suggests.
- KiCad's length tuner is GUI-only. Headlessly, compute meanders as segments
  and let `length` and `skew` rules confirm them; KiCad 10 also accepts
  time-domain limits (`500ps`).
- Above about 5 to 10 Gb/s the glass weave adds skew (glass Dk about 6, resin
  under 3; Ritchey saw 62 ps at 10 Gb/s): route long pairs at 10 to 15° to
  the board axes, have the fab rotate the image, or specify a spread glass
  style. Irrelevant at USB 2.0 and 100 Mb/s Ethernet speeds.

## Corners in practice

- 90° corners cost nothing measurable at normal widths (Johnson: about 0.3 %
  reflection on an 8 mil line with 100 ps edges; Bogatin: no effect on 5 mil
  lines to 70 GHz). They matter for very wide lines at GHz and for skew in
  pairs.
- Use 45° corners anyway: shorter, no acute inner angles for fab DFM checks,
  and free. Arcs are fine, but not through a Freerouting round trip.

Sources: [routing technique notes](../../../sources/routing/technique.md)
(Bogatin, Ritchey, Johnson, TI SLLA414, SPRAAR7 and SNLA387, Philips AN10373,
Microchip AN13.10, AMD UG583, Ritchey podcast),
[layout signal-integrity notes](../../../sources/layout/signal-integrity.md).

# Grounding and return current

Where return current flows, why one solid ground plane wins, when separate
analog and digital areas make sense, stitching, pours, and chassis and shield
bonds. Read before placement and again before routing anything fast,
sensitive or high-current.

## Where return current flows

- **Every current returns to its source.** "Ground" is not a sink; it is the
  return half of every circuit. Design return paths, not grounds.
- **At DC and low frequency the return takes the path of least resistance**
  and spreads across the plane. **At high frequency it takes the path of least
  inductance: directly under the trace**, in a band a few dielectric heights
  wide. The crossover depends on geometry: Hartley puts essentially all of
  it under the trace above about 20 kHz, Hubing's measurement shows almost
  none in the short path above 100 kHz, and an Archambeault example crosses
  over at 800 kHz. Above about 1 MHz, treat it as under the trace.
- **How wide the band is** (Ott, trace at height h over its plane): 50 % of
  the return flows within ±1h of the trace center, 70 % within ±2h, 87 %
  within ±5h, 94 % within ±10h. Hence the rule that fast traces stay at least
  5h, preferably 2 to 3 mm, inside the edge of their plane
  ([stackup.md](stackup.md)).
- **Digital edges are high frequency regardless of clock rate.** A GPIO that
  toggles once a second with a 2 ns edge has content to about 175 MHz
  ([signal-integrity.md](signal-integrity.md)). Its return wants to be under
  the trace.
- **One ground net, one solid plane.** A schematic with several ground symbols
  (AGND, DGND, PGND as separate nets) is usually the first sign of an EMC
  problem. Give every net one reference.

## Never route over a gap

- A trace crossing a slot, split or cut in its reference plane forces the
  return around the gap; the fields spread, and the result radiated 20 to
  30 dB more than the same trace over solid copper in a published comparison.
  Bridging a split power plane with capacitors helps below about 200 MHz and
  does nothing above about 500 MHz.
- **Accidental gaps are the common case.** Look for: merged clearances around
  a row of vias or through-hole pins (headers, connectors, QFN breakouts); a
  trace sneaked into the ground layer "just here"; boundaries between power
  islands on the layer a signal references; keepouts and cutouts; plane
  necks between holes. Size via and pin clearances so copper webs remain
  between them. Keep any unavoidable gap under about 0.01 wavelength at the
  highest frequency of concern (1.5 mm at 1 GHz in FR4).
- **If a trace must cross a gap,** give the return a path right at the
  crossing: a stitching capacitor (1 uF or less, TI) or a link between the two
  planes beside the trace.
- **Check it from the files:** export each plane layer and look at it as an
  image with the fast nets overlaid. Every fast trace must lie over unbroken
  copper along its whole length.

## Layer changes

- When a signal changes layers its return must change planes too.
- **Ground to ground:** put a ground via within 1 to 2 mm of the signal via.
  For a sensitive analog or RF signal, surround it with up to four. TI allows
  up to 5 mm; measurements (Brock and Steinberger) show the two planes also
  couple directly and the via mostly damps cavity resonances, so it is cheap
  insurance. How to place them while routing:
  [routing/planes-and-pours.md](../routing/planes-and-pours.md).
- **Ground to power reference:** the return must cross through plane
  capacitance or a decoupling cap. On a 4-layer board the planes are about
  1 mm apart and give almost nothing, so place a cap from the power plane to
  ground right beside the via, or keep such signals from changing layers.

## Analog and digital

- **One continuous ground plane; partition the board instead.** Analog parts
  and analog traces in the analog area on every layer, digital in the
  digital area, the ADC on the boundary. Routing discipline must be
  complete: one digital trace through the analog area undoes the scheme.
- **ADC AGND and DGND pins** both go to the one plane, at the ADC. A converter
  with low digital current is an analog part: decouple it to the analog area.
- **Split the ground only as a last resort**: when an analog section works at
  audio frequencies or microvolt levels and physical separation is
  impossible, or for very high resolution converters where ground noise must
  stay below an LSB (about 15 uV for 16 bits). If you split, join the halves
  at one point under the ADC and route every crossing signal over that
  bridge.
- **Galvanic isolation** (isolated supplies, medical, mains) is the other
  reason to split. Nothing crosses the gap except the isolator, the
  transformer or a true differential pair; join the two sides at RF with
  small capacitors spread along the gap, rated for the voltage across it
  (safety-rated Y capacitors across a mains barrier,
  [high-voltage.md](high-voltage.md)).
- **Split power, not ground.** A separate analog or RF supply island is fine:
  feed it through a ferrite bead or RC/LC filter at the boundary, and keep
  the ground under it continuous. Never put a ferrite in a ground connection.
- Contested: some vendor notes (motor drivers, some radio guidelines) still
  show split or separate grounds joined by a trace. Ott, Hubing, Hartley and
  Bogatin all argue for one plane with partitioned placement. Our call: one
  plane, and control where large currents flow by placement.

## High-current returns

- Amps of motor, servo, LED or heater current return through the plane along
  the least-resistance path at DC. Place the power entry and those loads so
  that path does not pass under the MCU, ADC inputs, crystal or radio.
- "Control low-frequency currents by limiting their options; control
  high-frequency currents by giving them one good option" (Hubing). For
  large DC currents, route supply and return as a pair of wide pours from the
  connector to the load, over a region of the plane that nothing sensitive
  uses.
- **Regulator and driver quiet grounds.** Datasheets ask for the feedback
  divider, compensation, soft-start and current-sense grounds to return to
  the IC's AGND pin, joined to power ground at one point (usually the
  exposed pad). With a solid plane, do it locally: route those grounds on the
  top layer to the AGND pin, and drop the hot loop's ground vias near the
  input and output caps. That is a local star on top of an unbroken plane,
  not a plane split ([switching-regulators.md](switching-regulators.md)).

## Stitching and pours

- **Two ground planes** (4-layer stackup A, or 6-layer S/G/S/G/S/G): stitch
  them with vias on a grid no coarser than about 10 mm, and beside every
  layer-change via.
- **Ground pour on a signal layer** is only useful bonded to the plane: vias
  every 5 to 15 mm (vary the spacing), at every pour corner and finger end,
  and tighter near RF: a twentieth of a wavelength, which at 2.4 GHz in FR-4
  (er about 4.3, wavelength about 60 mm) is about 3 mm. Delete unconnected
  islands and thin fingers; an unstitched sliver is an antenna. Drawing pours
  and stitching as KiCad zones:
  [routing/planes-and-pours.md](../routing/planes-and-pours.md).
- **Spread the stitching across the board.** A via fence only around the
  perimeter (every 2 cm, say) can form a resonant cavity (Hubing).
- **A mesh of thin fills is not a plane.** It works only well below about
  30/L MHz, L being the largest opening's diagonal in meters (Armstrong).
- Contested: Hubing says a board with solid ground planes usually needs no
  ground fill on other layers; Bogatin says never use copper fill on 2-layer
  boards; Ritchey fixed a failing board with densely stitched pours (8 to
  10 dB), and Hartley gained 15 dB by moving signals inward and pouring
  stitched ground on the outer layers. Our call: pours are optional, never a
  substitute for the plane, and when used they are stitched densely and kept
  back from controlled-impedance traces by the calculator's gap.

## Chassis, shields and mounting holes

- **Bond cable shields and connector shells at the connector, to the plane,
  with short wide copper and several vias.** A shield works only when bonded
  at RF where the cable enters. Bond at the I/O edge, never at the clock or
  elsewhere.
- If DC between circuit ground and chassis or shield must be blocked (two
  powered devices with ground loops), bond through several 1 to 10 nF caps
  with low-inductance placement, often with about 1 Mohm in parallel (common
  on USB shells). Contested: some guides tie USB shells directly, others
  through the RC; both are RF bonds when the cap is placed well. Never leave a
  shell floating or bond it through a long trace.
- **Metal enclosure:** bond the plane to the chassis at several points near
  the connectors with bonds under 4 mm long; high-speed boards may need a
  bond every 50 to 100 mm.
- **Mounting holes:** plated with a ring of vias to the plane when the screw
  lands on a metal chassis that is part of the EMC plan (put those holes near
  the connectors); non-plated with a copper keepout otherwise.

Sources: [research notes](../../../sources/layout/grounding.md)

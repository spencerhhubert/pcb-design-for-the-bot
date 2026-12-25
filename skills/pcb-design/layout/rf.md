# RF on small boards

Placing Wi-Fi/BLE modules with PCB antennas, chip antennas, 50 ohm feeds and
matching networks, coexistence with the rest of the board, and what module
certification requires of the layout. Read whenever a board has a radio
module, an RF chip, an antenna or a coax connector.

## Modules with a PCB antenna (ESP32 and similar)

- **Antenna at the board edge, feed point closest to the edge.** Best: the
  module's antenna area overhangs the board edge. Next best: the module sits
  at the edge with the base board cut away on both sides of and under the
  antenna. Worst: antenna over the board interior, or board material with
  copper under it. Espressif ranks module positions this way; most module
  vendors say the same.
- **No copper, traces, vias, pads or parts under the antenna on any layer**,
  inner layers included. Make the keep-out a rule area on all copper layers
  in the footprint (check the library footprint has one; add it if not) and
  copy its outline from the module datasheet's land-pattern figure.
- **About 15 mm clear of metal in every direction around the antenna** inside
  the enclosure: no batteries, displays, screws, shields or metal cases. When
  the antenna cannot overhang the edge, keep the base board under it and
  15 mm around it free of copper, traces and parts (Espressif's older
  guideline). A metal enclosure over the antenna kills the link; use a module
  with an external antenna connector instead.
- **Ground copper with dense vias beside the module body**, not under or in
  front of the antenna. Ground the module's ground pads to the plane with
  plenty of vias.
- **Keep noise sources away:** switching regulators and their inductors,
  USB and USB-UART chips, UART lines, crystals and clocks, displays, cameras.
- **Supply:** 10 uF plus 0.1 uF at the module's 3.3 V pin and a rail that
  delivers at least 500 mA; transmit peaks are about 350 mA. Espressif's
  ripple limits are under 80 mV peak-to-peak (802.11n) and 120 mV (802.11b)
  while transmitting.
- **Test the finished product** for throughput and range in its enclosure;
  enclosure plastic alone detunes antennas by 100 to 200 MHz downward.

## Chip antennas and printed antennas

- Copy the antenna vendor's evaluation board layout exactly: board-edge
  position, ground clearance shape and size, feed line length, and matching
  pad positions. Small dimension changes move the resonance.
- **Place the antenna at a board corner or edge**, with the vendor's
  ground clearance (no ground on any layer) around it. Typical figures for a
  2.4 GHz chip antenna: a few mm from its ends and about 4 mm along its long
  side; some parts work with 0.8 mm but match better at 2 to 3 mm.
- **The ground plane is half the antenna.** Its size sets the resonance and
  efficiency: Infineon measured the resonance and match shifting as the
  ground grew from 20 x 20 to 50 x 50 mm. Aim for continuous ground at least
  a quarter wavelength (31 mm at 2.4 GHz) along the antenna's edge; smaller
  boards work with lower efficiency and more detuning, and must be tuned.
- **Always lay out a pi (or T) matching network** at the antenna feed: three
  pads, series 0 ohm fitted, shunts not fitted. Antenna impedance moves with
  ground size, plastic, nearby parts and board material, and it can only be
  retuned with a VNA in the final enclosure.
- Without a VNA and the patience to tune, use a module with an integrated,
  pre-tuned antenna, or a u.FL/SMA connector and an off-board antenna.

## 50 ohm feeds (chip-down radios, external antennas, RF connectors)

- **Constant impedance everywhere:** constant width (and constant gap for
  coplanar), no branches, no stubs, no test pads on the line, components
  placed in line exactly as the reference design shows.
- **Outer layer, no vias**, as short as possible. If a layer change is
  unavoidable, surround the via with ground vias.
- **Solid ground directly under the whole feed**, no other traces crossing
  under it.
- **Bends:** 135 degree steps or arcs.
- **Coplanar ground:** keep the coplanar gap less than the dielectric height
  (otherwise it is just a microstrip), keep the side grounds wider than the
  gap, and fence them with vias at most a twentieth of a wavelength apart
  (about 3 mm at 2.4 GHz, 1.5 mm at 5.5 GHz), close to the gap edges.
- **Widths** depend on the stackup ([stackup.md](stackup.md)): about 0.35 mm
  microstrip on a 7628-prepreg 4-layer board; on a 1.6 mm 2-layer board use
  grounded coplanar at about 1.0 to 1.2 mm with 0.15 to 0.2 mm gaps.
  Compute with the fab's stackup, not a remembered number. Four layers is the
  normal choice for chip-down RF.
- **Matching network** next to the chip's RF pin (Espressif uses 0201 parts
  in a pi network), then the line to the antenna or connector.
- No high-speed digital traces near or parallel to the RF line.

## Coexistence

- Keep the radio and antenna in a quiet corner: away from switching
  converters, DC motor brushes, LED PWM lines, fast buses, crystals and the
  USB connector. Their harmonics fall in-band and lower receive sensitivity
  even when transmit looks fine.
- Do not let battery, motor or speaker wires cross the antenna or its feed.

## Certification

- A certified module (FCC modular approval and equivalents) keeps its grant
  only when its integration guide is followed: approved antenna types,
  antenna keep-out, trace layout for external antennas. Changing the antenna
  or feed can void it.
- The host product still needs its own unintentional-radiator testing
  ([emc-esd.md](emc-esd.md)). A chip-down radio needs full intentional
  radiator certification of the product.

Sources: [research notes](../../../sources/layout/rf.md)

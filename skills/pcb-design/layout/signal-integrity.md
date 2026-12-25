# Signal integrity

Rise time and bandwidth, when a trace is long enough to need termination,
crosstalk, layer changes, crystals and clocks, and sensitive analog and sense
lines. Read before routing clocks, fast buses, crystals, differential pairs
or analog inputs.

## Rise time, not clock frequency

- **Bandwidth is about 0.35 / rise time.** A 1 ns edge has content to about
  350 MHz, a 5 ns edge to 70 MHz, no matter how slowly the signal toggles.
  Microcontroller GPIO edges are typically 1 to 10 ns depending on the drive
  or slew setting and the load: read the I/O AC characteristics table.
- **Use the slowest edge that meets timing.** Pick the lowest GPIO speed or
  drive setting, and add a series resistor footprint on fast outputs. Edges
  faster than needed only add high-frequency energy.
- **Signal speed:** about 150 mm/ns inside the board (stripline) and about
  165 to 180 mm/ns on outer layers (5.6 to 6.1 ps/mm). Use 6 ps/mm as a round
  number.

## When a trace is long

| Trace length | Behavior | Do |
|---|---|---|
| under about 25 mm per ns of rise time | lumped; reflections hide inside the edge | nothing |
| 25 to 50 mm per ns | reflections mostly smeared into the edge | keep it point-to-point; series resistor footprint |
| over about 50 mm per ns | transmission line | controlled impedance and a termination |

Example: a 1 ns edge needs no thought under 25 mm and a termination plan
beyond 50 mm. Bogatin's critical length is 2 inches per ns of rise time
(about 50 mm per ns); Hubing asks for a matched termination when the delay
exceeds half the transition time (about 75 mm per ns). The table uses the
stricter number; the 25 mm line is the conservative "delay under a sixth of
the rise time" rule.

## Termination

- **Point-to-point CMOS: series termination at the driver.** 22 to 33 ohm is
  typical, chosen so driver output impedance plus resistor is about the line
  impedance (50 to 60 ohm). Place it within a few millimeters of the driver
  pin.
- **Default to a series resistor footprint on every clock and fast bus line**
  (SPI and SDIO clocks, camera and display pixel clocks, MCU-to-memory
  lines); fit 0 ohm if it turns out unneeded. Hubing's default is that every
  digital trace driving a capacitive load needs one to control its edge.
- **One driver, several loads:** daisy-chain with short stubs, or give each
  load its own series-terminated branch from the driver. Avoid stars.
- **Stubs:** keep them short. For gigabit links, stub length in mm must stay
  under about 7.5 divided by the bit rate in Gb/s. Test pads on fast lines are
  stubs; put them in line.
- **Corners do not matter** for signal integrity below many GHz (Bogatin,
  Hubing). Corner practice (45 degrees for fab checks, skew inside pairs) is in
  [routing/differential-pairs.md](../routing/differential-pairs.md).

## Crosstalk

- **Spacing:** keep edge-to-edge spacing at least twice the trace width
  between 50 ohm lines (about 2.5 percent near-end crosstalk per aggressor,
  about 5 percent for a victim between two). This is the "3W rule" measured
  center to center. It holds only where width tracks height
  (impedance-controlled traces are about 2h wide); for wide power traces or
  2-layer boards, think in multiples of the height over the plane.
- **A closer plane beats wider spacing.** Crosstalk falls with trace-to-plane
  height; a 4-layer board's thin prepreg helps more than doubling the gap.
  Once the gap exceeds the height, crosstalk falls roughly with its square:
  doubling the gap cuts it to about a quarter (Johnson).
- **Long parallel runs** between a fast aggressor and a sensitive victim are
  the problem: separate them, or put them on different layers with a plane
  between. Never run fast signals parallel to I/O traces; coupled noise rides
  the cable off the board.
- **Guard traces** are mostly unnecessary when spacing is 2W over a solid
  plane. If used, stitch them to ground at both ends and along their length;
  a floating guard trace makes things worse. Bogatin calls guard traces a
  band-aid for a missing return path. Two exceptions: a 2-layer analog board
  at audio frequencies (a guard grounded at both ends cut crosstalk by an
  order of magnitude, Johnson), and a stripline guard shorted to the planes
  at both ends when crosstalk must stay below about 0.3 % (Bogatin and
  Simonovich).

## Reference and layer changes

- Every fast trace runs over its unbroken reference plane for its whole length
  ([grounding.md](grounding.md)). Each layer change gets a ground via within
  1 to 2 mm of the signal via.
- Minimize vias on fast nets.

## Qualify a channel model

Match geometry, material data and frequency range to the actual channel.
Include conductor/dielectric loss and roughness where relevant; an ideal LC
line omits dissipation, even though reflections can reduce transmitted
amplitude. A geometry report alone cannot establish real-channel loss or
eye margin. Keep assumptions and model limits visible. State which nets and
transitions were modeled and why they bound the remaining geometry; a sample from each
class does not by itself cover every routed channel.

Name the extracted quantity, reference impedance/plane and terminations.
Port input impedance is not automatically uniform-line characteristic
impedance. Inspect port geometry and material/loss settings separately from
mesh convergence; a converged wrong model remains wrong.

Uniform-line RLCG extraction does not represent arbitrary connector/via
discontinuities. Preserve calibrated raw
measurements and fixture models: a delay-only port extension does not remove
fixture mismatch, and de-embedding inherits the fixture model's errors.
Compare like boundaries when checking prediction against measurement.

## Differential pairs

- An unbalanced pair radiates like a single-ended signal (Hubing): balance,
  not tight coupling, is what a pair needs. Impedance targets and widths come
  from the stackup ([stackup.md](stackup.md)); routing pairs, skew budgets
  and length tuning are in
  [routing/differential-pairs.md](../routing/differential-pairs.md).

## Crystals and oscillators

- **Crystal as close to its oscillator pins as placement allows, load caps
  right beside the crystal**, traces short and direct, no vias in the crystal
  traces, smallest possible loop.
- **Nothing under or beside it:** no signal traces under the crystal or its
  load caps on any layer; a solid ground plane under it.
- **Guard ring:** a top-layer ground pour around the crystal and load caps,
  tied to the MCU ground next to the oscillator pins and stitched to the
  plane. ST recommends this; a floating ring does harm.
- **Keep it away** from switching inductors and SW nodes, board edges,
  connectors, the antenna (crystal harmonics desense the receiver) and heat.
- 32.768 kHz crystals are the most fragile (microamp drive, very high
  impedance): leakage and humidity stop them starting. ST recommends
  conformal coating there in humid environments.
- Follow the chip's own crystal layout rules when it has them (Espressif
  gives a minimum distance between crystal and chip and forbids vias on the
  clock traces).

## Clock traces

- Series resistor at the source, short route over solid ground, away from
  board edges and connectors; for EMC put long clocks on an inner layer
  between planes, with ground vias along them.
- Keep clock traces at least 5h, preferably 2 to 3 mm, inside the plane
  edge, and never along an edge that carries connectors.

## Analog inputs and sense lines

- Keep op-amp input and feedback loops small; keep high-impedance nodes short.
- Route ADC inputs over ground, away from digital and switching copper; put
  the RC filter cap at the ADC pin.
- Current-sense shunts and feedback taps use Kelvin connections: separate
  sense traces from the pad edges, routed as a tight pair
  ([power-distribution.md](power-distribution.md)).

Sources: [research notes](../../../sources/layout/signal-integrity.md),
[loss and reference-plane methods](../../../sources/testing/primary-sources.md),
[Port-model and extraction sources](../../../sources/tools/agent-pcb-tools.md).
The coverage requirement is engineering synthesis.

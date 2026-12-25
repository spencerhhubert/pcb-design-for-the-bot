# Stackup and layer count

Choosing 2, 4 or 6 layers, assigning each layer, and when trace impedance
matters. Read before placement: the stackup decides where every signal can run
and what it returns through.

## The rule everything follows

- **Every signal and power trace needs a reference plane on the adjacent
  layer, one dielectric away, unbroken under its whole length.** Prefer
  ground. The signal energy travels in the dielectric between trace and
  plane, and the return current flows in the plane directly under the trace
  ([grounding.md](grounding.md)).
- **Closer is better.** Loop area, radiation and crosstalk all scale with the
  trace-to-plane distance. A 4-layer board puts outer traces 0.08 to 0.21 mm
  above their plane; a 1.6 mm 2-layer board puts them about 1.5 mm away, 7 to
  20 times farther.
- **No two signal layers share one plane.** Signal layers adjacent to each
  other, or two signal layers referencing the same plane through one shared
  dielectric space, couple into each other. If two signal layers must be
  adjacent, route them orthogonally and keep fast signals off them.

## 2 or 4 layers

Default to 4 layers when any of these holds; prototype pricing for small
4-layer boards is close to 2-layer at the common fabs, and in volume two more
layers add about 20 to 25 percent to bare-board cost (Armstrong):

- a Wi-Fi/BLE radio or module together with a switching regulator and an MCU;
- USB high speed, Ethernet, SDRAM, camera or display buses, or SDIO;
- dense QFN/BGA escape;
- edges faster than about 5 ns on traces longer than about 5 cm;
- the product must pass EMC testing;
- a precision ADC (14 bits or more) beside digital logic.

2 layers is fine for slow, sparse boards and simple module carriers, done
this way:

- **Bottom is a ground plane**, nearly unbroken. Top carries all parts, all
  signals, and power as wide traces. Armstrong reports a tenfold immunity
  gain (5 to 50 V/m at 900 MHz) on one product from this alone.
- **Cross-unders on the bottom are short** (a few mm), never under a fast
  trace or a crystal. If one must be long, add a ground strap over it on top.
- **Never criss-cross top and bottom traces with no plane**: every crossing is
  a slot in the other signal's return path.
- **Thinner is better**: a 0.8 mm 2-layer board halves the loop height and
  the width of a 50 ohm trace.

## 4-layer stackups

Standard fab construction is thin prepreg, thick core, thin prepreg. Example
1.6 mm builds (JLCPCB, 2026): `JLC04161H-7628` is 0.21 / 1.065 / 0.21 mm;
`-2116` is 0.116 / 1.265 / 0.116 mm; `-3313` is 0.099 / 1.265 / 0.099 mm.
Default inner copper there is 0.5 oz. So L1 couples to L2, L4 couples to L3,
and L2 and L3 barely couple to each other (about 4 pF/cm2 of plane
capacitance: useless for decoupling).

- **Default (A): L1 signals, parts and routed power | L2 solid GND | L3 GND
  (power pours allowed where no signal crosses their edges) | L4 signals and
  routed power.** Stitch L2 to L3 with vias on a grid no coarser than about
  10 mm. Every signal layer references ground, and any layer change needs only
  a ground via beside the signal via, so a stray fast trace on L4 is still
  safe. Route power as wide traces and pours on the outer layers; small boards
  with a few rails have room for it.
- **Alternative (B): L1 signals and parts | L2 solid GND | L3 power pours plus
  slow signals | L4 slow signals plus GND fill.** Use it when many rails or
  high currents need a whole layer. Put every fast signal (clocks, USB, RF,
  SDIO, SPI above about 10 MHz) on L1 over L2. L4 traces reference L3, so keep
  them slow and never let one cross the boundary between two L3 power
  islands. The ESP32 hardware guidelines recommend this stackup, and most
  practitioners use it.
- **(C) GND | signals and power | signals and power | GND** shields the inner
  traces and is the best 4-layer stackup for EMC on paper, but pads of every
  SMD part punch through the outer planes. Rarely worth it here.
- **Avoid:** S | S | GND | S (two signal layers sharing one plane), a single
  ground plane with power on the other three layers, and fast signals that
  hop between L1 and L4 on stackup (B).

Contested: Rick Hartley calls power and ground on L2/L3 of a 4-layer board
"one of the worst stack-ups" (planes about 1 mm apart give no useful
capacitance, and signals changing from L1 to L4 change reference); Henry Ott,
Espressif and most practitioners accept it when the outer prepregs are thin.
TI rates every 4-layer example in its high-speed layout guide "EMC bad" and
asks for at least six layers when high-speed interfaces are present.
Our call: ground-ground (A) when in doubt; (B) with fast signals held to L1.

## 6-layer stackups

Standard 1.6 mm 6-layer builds are thin, core, thin, core, thin (for example
`JLC06161H-3313`: 0.099 / 0.55 / 0.109 / 0.55 / 0.099 mm). The tightly coupled
pairs are L1-L2, L3-L4 and L5-L6. Give each pair one signal layer and one
plane.

- **S | GND | S | GND | S | GND**, power as pours on the signal layers: every
  signal layer has an adjacent ground, and moving between L1, L3 and L5 needs
  at most one ground via. Bottom becomes a plane, so parts go on top. This is
  Hartley's preferred 6-layer board and fits the standard builds.
- **S | GND | S | PWR | GND | S** is the common one. On the standard builds
  L3 sits closer to L4 (PWR) than to L2, so L3 really references power: keep
  L3 slow, or order a custom stackup that puts the thin dielectric between L2
  and L3.
- **Avoid S | PWR | S | S | GND | S and power on L2 with ground on L5**: the
  planes are far apart and inner signal layers share field space. Hartley and
  Ritchey both document EMC failures from it.

## Plane edges

- Carry the ground plane to the board edge, minus the fab's copper-to-edge
  clearance.
- Keep fast traces at least 5h (h = their height over the plane), preferably
  2 to 3 mm, inside the edge of their reference plane, and the same from
  cutouts, slots and power-island boundaries on the reference layer.
- Pull a power plane or pour 1 to 3 mm back from the ground plane's edge. The
  "20-H rule" (pull back 20 times the plane spacing) is rarely needed; 2 to
  3 H is enough when edge fields matter at all.

## Controlled impedance

**When it matters:** RF feeds (50 ohm single-ended), USB 2.0 high speed
(90 ohm differential), Ethernet, HDMI, MIPI and LVDS (100 ohm differential),
DDR, and any trace longer than the critical length for its edge rate
([signal-integrity.md](signal-integrity.md)). **When it does not:** I2C,
UART, slow SPI, GPIO, and LED data lines at board-scale lengths. USB full
speed (12 Mb/s) tolerates a lot; still route it as a 90 ohm pair.

**How:**

1. Pick the fab's named stackup before routing and enter it in the board
   file (KiCad Board Setup, Physical Stackup). Retain its revision and layer
   dimensions; reconcile units and row totals with nominal thickness and
   tolerance. Distinguish finished outer copper from base foil, and record
   Dk with frequency. Resolve inconsistent construction data with the fab
   before treating modeled impedance as established
   ([stackup construction data](../../../sources/testing/primary-sources.md#stackup-construction-data)).
2. Compute widths and gaps from that stackup's dielectric thickness and Dk
   with the fab's impedance calculator, or Saturn PCB Toolkit, or KiCad's
   calculator. Put them in net classes.
3. Order impedance control when tolerance matters (typically plus or minus
   10 percent). Changing fab or stackup means recomputing every width.

**Ballpark 50 ohm widths** (Hammerstad-Jensen, 35 um copper, no solder mask;
solder mask lowers impedance by a few ohms, so trust the fab's calculator):

| Stackup | Structure | Width |
|---|---|---|
| L1 over L2, 7628 prepreg (0.21 mm, Dk 4.4) | microstrip | 0.35 to 0.37 mm |
| L1 over L2, 2116 prepreg (0.116 mm) | microstrip | about 0.20 mm |
| L1 over L2, 3313 prepreg (0.099 mm) | microstrip | about 0.17 mm |
| 2-layer 1.6 mm | microstrip | about 2.8 mm (impractical) |
| 2-layer 1.6 mm | grounded coplanar, 0.15 mm gaps | about 1.0 mm |
| 2-layer 1.6 mm | grounded coplanar, 0.20 mm gaps | about 1.2 mm |

Rule of thumb: a 50 ohm microstrip on FR4 is about twice as wide as its
dielectric is thick. Coplanar ground closer than about one dielectric height
to a trace changes its impedance; account for pours beside impedance
traces or keep them back.

Sources: [research notes](../../../sources/layout/stackup.md)

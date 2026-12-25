# High voltage and mains

Creepage, clearance, isolation slots, separating mains from low voltage,
input protection, and what a board design can and cannot claim about safety.
Read before placing any part connected to mains, any circuit above 60 V DC or
30 V AC, and before anyone calls a board "safe" or "certified".

## What a board can and cannot claim

- **Safety approval belongs to the finished product**, evaluated under its
  product standard: IEC/UL 62368-1 (audio, video, IT and communication
  equipment), IEC 60335-1 (household appliances), IEC 61010-1 (lab and
  measurement equipment), IEC 61800-5-1 (motor drives). The enclosure,
  wiring, markings, fusing and type tests are part of that evaluation.
- **A layout alone can only claim** that it was designed to the creepage and
  clearance of a named standard, for a named insulation grade, pollution
  degree, overvoltage category, material group and altitude. Never call a
  board "certified", "UL listed" or "safe".
- **IPC-2221 spacing is functional**: it prevents arcing and tracking between
  conductors. It is not shock protection. User safety uses the product
  standard's tables.
- **Simplest safe path: keep mains off the board.** Use a certified external
  adapter, or a certified enclosed AC/DC module, so the board sees only safety
  extra-low voltage. A module's certification holds only under the conditions
  in its datasheet (input fuse, spacing to your circuits, enclosure).
- **ES1 (no insulation from users needed):** at most 60 V DC, or 30 V rms and
  42.4 V peak AC, in normal operation (IEC 62368-1). Above that, accessible
  circuits need basic or reinforced insulation.
- In the EU the Low Voltage Directive covers 50 to 1000 V AC and 75 to 1500 V
  DC; below that, general product safety rules still apply.

## Terms that set the numbers

- **Clearance:** shortest path through air. Set by the transient (impulse)
  voltage, pollution degree and altitude.
- **Creepage:** shortest path along insulating surfaces. Set by the working
  voltage (rms), pollution degree and the insulator's material group.
  Creepage is never less than clearance.
- **Pollution degree:** 1 sealed or coated; **2 normal indoor (homes,
  offices): the default for consumer products**; 3 industrial, conductive
  dust or expected condensation; 4 outdoor, wet.
- **Material group by CTI:** I is 600 or more; II 400 to 600; IIIa 175 to 400;
  IIIb 100 to 175 or unknown. Most FR4 is IIIa. Assume III unless the
  laminate datasheet states a CTI.
- **Overvoltage category:** II for equipment plugged into an outlet; III for
  fixed installation; IV at the service entrance.
- **Insulation grades:** functional (operation only), basic (one level of
  shock protection), supplementary, double (basic plus supplementary), and
  reinforced (equal to double, in one barrier; twice the basic creepage).
  Mains to user-accessible, ungrounded low voltage needs reinforced.

## Numbers for 230 V mains

Plugged-in equipment (overvoltage category II), pollution degree 2, at most
2000 m altitude. Verify against the product standard you are designing to.

| Between | Clearance | Creepage on FR4 (group III) |
|---|---|---|
| Line and neutral, before or after the fuse (functional/basic) | 1.5 mm | 2.5 mm |
| Mains and grounded metal (basic) | 1.5 mm (some product standards: about 1.8 mm) | 2.5 mm |
| Mains and ungrounded SELV or anything a user can touch (reinforced) | 3.0 mm (some product standards: 3.6 to 3.8 mm) | 5.0 mm |

- Creepage at 250 V rms, pollution degree 2, basic: material group I 1.25 mm,
  II 1.8 mm, III 2.5 mm (IEC 60664-1 Table F.4). Reinforced is twice that.
  The same table has a smaller "printed wiring material" column (1.0 mm at
  250 V); product standards do not all accept it, so do not design to it.
- Clearance comes from the impulse voltage: 2.5 kV for basic and 4 kV for
  reinforced at 230 V, category II (IEC 60664-1 Tables F.1 and F.2).
- **Practical target on a bare FR4 board: at least 6 mm mains to low voltage,
  8 mm where room allows**, which covers stricter standards and
  manufacturing tolerance.
- Universal-input (100 to 240 V) products design to the 230 V numbers.
- Above 2000 m, multiply clearance (by 1.48 at 5000 m).

## Functional spacing within a circuit (IPC-2221B Table 6-1)

A few of the standard's minimums, by peak voltage. It has more voltage steps,
inner layers and altitude cases: read it for anything that depends on them.

| Peak V | Outer, uncoated | Outer, permanent coating |
|---|---|---|
| up to 30 | 0.1 mm | 0.05 mm |
| 51-100 | 0.6 mm | 0.13 mm |
| 171-300 | 1.25 mm | 0.4 mm |
| 301-500 | 2.5 mm | 0.8 mm |

230 V rms mains peaks at 325 V: 2.5 mm on an uncoated outer layer, which
matches the line-to-neutral creepage above. IPC-9592 (power conversion
equipment) uses 0.6 mm plus 0.005 mm per peak volt instead.

## Layout rules

- **Draw the hazardous zone.** Keep all mains parts and copper inside one
  outlined area, nothing else inside it, and mark it in silk (outline plus a
  high-voltage warning).
- **Measure on every layer.** Creepage and clearance apply on inner layers,
  around pads, vias, slots and part bodies, and from copper to mounting
  holes, screws and the enclosure. Never overlap mains and low-voltage copper
  on different layers: insulation through the laminate is solid insulation
  with its own rules and tests. The simple path is full horizontal spacing on
  every layer.
- **Slots add creepage, not clearance.** A slot forces the surface path around
  it; clearance through the air over it is unchanged. A slot counts only when
  at least 1.0 mm wide at pollution degree 2 (0.25 mm at degree 1, 1.5 mm at
  degree 3); a narrower slot is bridged and measured straight across. Run
  slots under optocouplers, relays, transformers and isolated converters,
  between primary and secondary pins, and extend them past the part body far
  enough that the path around the slot's ends still meets creepage.
- **Solder mask is not insulation** for safety spacing. Conformal coating
  reduces required spacing only with a qualified material and process (IEC
  60664-3); do not design to coated numbers unless you control the coating.
- **Parts that bridge the barrier must be rated for it:** optocouplers and
  digital isolators with a reinforced rating and enough package creepage; Y
  capacitors (Y1 for reinforced, Y2 for basic) between primary and secondary
  or earth, never X capacitors there; transformers with approved insulation;
  relays with a coil-to-contact rating at least as high as the barrier needs,
  plus a slot under the relay between coil and contact pins.
- **Input protection order:** connector, fuse in the line (live) conductor,
  then MOV across line and neutral, X capacitor with a bleeder resistor,
  inrush limiter, then rectifier or converter. Choose the fuse's voltage,
  breaking capacity and time-lag to the standard and the load.
- **Mains current:** size traces for the fused current with the IPC tables in
  [power-distribution.md](power-distribution.md); use 2 oz copper or wide
  pours for amps. At kilovolts, round copper corners (sharp points
  concentrate the field); at mains voltages corners do not matter.
- **Protective earth** to accessible metal goes through a dedicated wire and
  terminal sized for the fault current, not a thin PCB trace.
- **Low-voltage connectors** (USB, headers, buttons) stay far from the
  hazardous zone, on the side a user can touch.

## Checking in KiCad

- Put mains nets in their own net class with the mains-internal clearance,
  and add custom rules (KiCad 9 and later support a creepage constraint):

```scheme
(version 1)
(rule mains_to_lv_clearance
  (constraint clearance (min 6mm))
  (condition "A.hasNetclass('Mains') && !B.hasNetclass('Mains')"))
(rule mains_to_lv_creepage
  (constraint creepage (min 6mm))
  (condition "A.hasNetclass('Mains') && B.hasNetclass('SELV')"))
```

- Creepage rules need net-class conditions; conditions on rule areas
  (`enclosedByArea` and the like) do not work for creepage as of KiCad 10.0.4.
  DRC is an aid: also measure the critical paths yourself, including around
  slots and part bodies.

## DC above extra-low voltage

- 48 V systems are ES1 but arc on hot-plug and see inductive kicks: TVS at the
  input, bulk capacitance, IPC-2221 functional spacing (0.6 mm on an outer
  layer for 31 to 100 V).
- PoE ports need isolation withstanding 1500 V rms for 60 s between the
  cable side and the rest of the device (IEEE 802.3). Vendor notes satisfy it
  with at least 2 mm between the two sides on FR4; follow the PD controller's
  reference layout.

Sources: [research notes](../../../sources/layout/high-voltage.md)

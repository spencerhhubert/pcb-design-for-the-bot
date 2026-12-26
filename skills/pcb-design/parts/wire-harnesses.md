# Wire harnesses

Choosing connectors a harness shop can build well, wire and terminals that fit,
drawings a supplier reads the way you meant, checking pins against the board,
and ordering. Read when a board's cables leave the bench: before choosing the
board's connectors, and again before sending a harness drawing out. Pin 1,
keying and live plugging at the board's side are in [connectors.md](connectors.md). Before
having one made, see whether the cable is sold finished: [easy-wires.md](easy-wires.md).

## Connector families, rated by a harness shop

From a chart by Lucas Crupi, who runs a harness factory (Loombotic), with his
answers under it. It rates how easy a family is to crimp and build, and how much
abuse the finished cable takes.

| Rating | Families |
|---|---|
| Just use these | Molex Mini-Fit Jr, Micro-Fit 3.0, Mega-Fit; Deutsch DT, DTP, DTM (Amphenol AT, ATP, ATM); ferrules, ring terminals, quick disconnects |
| Worth the tooling, for harsh use | MIL-DTL-38999, Deutsch HD30 and AS, Harting Han, LEMO, D-sub, field-wired M12 |
| Fine for a prototype, weak in a product | JST PH, GH and SM, 0.1 inch "Dupont", IDC ribbon, screw terminals, barrel jacks, banana plugs, RJ45, Anderson Powerpole |
| Hard to build and still weak | JST XH and SH, Molex PicoBlade, Hirose DF13, XT30 (2+2), XT60, GX16 aviation plugs, hand-wired USB-C |

- It rates building a cable, not buying one: JST XH and SH score badly here and are easy to buy finished.
- It is one builder's view, and tooling moves a part: he calls PicoBlade
  painful from the days before his shop had a strip crimp machine. Read the
  table as what costs money and fails in the field, not as a ban.
- Wago 221 lever splices are easy and cheap. MIL-DTL-5015 is hard to strain
  relieve and poor in high-flex use.
- An IDC ribbon connector terminates every wire in one press without
  stripping, which is why it is quick on the bench.

## Choosing connectors and wire

- **A bought part's own plug sets that end.** Motors, servos, sensors and
  supplies come with a connector: mate it there and keep the end you choose in
  the first row of the table.
- **Make the wrong socket impossible:** keyed and latched, one family with a
  different pin count per harness.
- **The terminal sets the wire.** Check its gauge range and its insulation
  diameter. Suppliers have refused UL1007 18 AWG in Micro-Fit (insulation too
  thick) and 22 AWG in JST PH. Thinner-wall wire (UL1061, for one) can fix the
  first case: compare outer diameters.
- **Size the wire for the current the circuit allows**, which may be a driver's
  limit rather than the motor's rating, and write that current on the drawing. A
  later change of driver then shows that the cable must change too.
- Check voltage drop over both conductors: 24 AWG is about 0.084 ohm per meter,
  so a 2 m cable at 2 A loses 0.67 V over its two wires.
- Twist supply with return and each differential pair; put a pair on facing
  pins of a two-row connector.
- Put an unplug point where a part gets replaced, so nobody opens a clamp or
  cuts a wire to change it.

## Check every pin against the board

- **Keep the wiring as data** (one table: end A connector and pin, wire, end B
  connector and pin, net) and compare it by script with the board's exported
  netlist: swapped pins, shorts, wires on empty pins, plugs that do not match
  the footprint. One harness drawing went out with a switch's ground on the
  wrong pin of three; nothing but this comparison catches that.
- **Use the maker's pin numbers** at each end, and confirm that the footprint
  numbers its pads the same way.
- Draw each connector from the wire side or the mating side and say which.
- Build or buy one sample, and meter it end to end against the table before
  ordering the rest.

## A drawing the supplier reads right

- **Every wire is on the drawing, not in a note:** color, gauge, insulation type,
  from pin and to pin.
- **Each connector:** housing and terminal by genuine maker part number (Molex
  43025-1400 with 43030-0001, not "Micro-Fit 14 pin"), which cavities are
  filled, whether equivalents are allowed. Some builders stock copies of Molex
  and JST unless told otherwise.
- **Each branch:** length, where it is measured from and to, and a tolerance.
- **Draw a splice as a splice.** A Y drawn as a box called "molded Y junction"
  was quoted with an injection mold. Write "Y split, soldered and
  heat-shrunk".
- **Say what is not included.** A drawing that shows the lamp or motor at the
  end gets asked, or quoted, as if the supplier should provide it.
- Labels (text, place, which end), sleeving, heat shrink, boots and tie points
  are drawn, not implied.
- Every end arrives terminated. A bare end means someone crimps it at your
  bench with the wrong tool.

## Ordering

- **The price on the screen may not be the price.** Some online configurators
  count only the connector parts, so length does not change the figure, and
  branched cables show none. Ask for a quote.
- **Compare the supplier's production drawing with yours, line by line, before
  paying:** pinout, wire colors, filled cavities, branch lengths, labels. They
  build from theirs, and this is the last point where a mistake is free.
- Ask for continuity testing of every cable, not a sample.

## Before you send it

- [ ] Every connector is from the first row of the table, or the reason is
      written down.
- [ ] No plug fits a wrong socket; every plug keys and latches.
- [ ] Gauge and insulation diameter fit each terminal; wire sized for the
      allowed current, with the current on the drawing.
- [ ] Pins compared by script with the board's netlist, in the maker's numbers.
- [ ] Every wire drawn with color, gauge and insulation; filled cavities, branch
      lengths with tolerances, labels, sleeving and splices shown.
- [ ] Parts not included are listed.
- [ ] Both ends of a powered link without a ground-first contact say
      `POWER OFF TO PLUG`.

Sources: Lucas Crupi, "Connector families, rated by a harness shop",
November 2026 (https://x.com/lucas_crupi/status/2127202608737652915, chart and
replies); David Hansen on IDC ribbon
(https://x.com/boxcardavid/status/2127296542721867794); our own harnesses and
quotes, 2026.

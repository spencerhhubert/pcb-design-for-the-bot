# Wires you can buy ready-made

Choosing a board's connectors so that the cable is easy to get, for anyone who has no crimp tool and no opinion about
connectors. Read before placing the first connector: the connector decides whether the wire is a two dollar purchase or a
project. For a cable made to your drawing, see [wire-harnesses.md](wire-harnesses.md).

## The order to try

1. **A finished cable**, right connector on both ends, sold in several lengths.
2. **A pigtail**: connector on one end, bare wire on the other, into a screw or lever terminal.
3. **Pre-crimped wires and an empty housing.** The metal terminals are already on the wires; you push them into the housing
   until they click, in the order you want. No tool.
4. **A harness made to order**, only when none of those exist.

Never plan on the person crimping. Then:

- **Find the cable before you fix the connector.** Put its link, length and wire gauge in the parts list beside the board's half, and
  check that it is in stock.
- **One or two families for the whole board,** a different pin count for each job, so nothing fits the wrong socket.
- **What you plug in chooses first.** A motor, fan, sensor or supply that comes with a plug keeps it: put its mate on the board.
- **Keyed and latched** beats keyed; keyed beats a bare pin header, which goes in backward.
- Print `+`, `-`, voltage, pin 1 and each pin's name at the connector ([connectors.md](connectors.md#labels)).

## Pick by job

| Job | Pick | Why |
|---|---|---|
| Signals between two boards, up to 6 wires | JST PH 2.0 mm | Finished cables from 10 to 60 cm with their pin order stated |
| A small I2C sensor on a wire | JST SH 1.0 mm, 4-pin (Qwiic, STEMMA QT) | Finished cables and sensor boards everywhere |
| Many signals at once | 2.54 mm shrouded box header and IDC ribbon | One keyed plug, 10 cm to 1 m, all sizes |
| Small motor or stepper | The motor's own plug, else JST XH 2.5 mm | Pre-crimped wires in stock; 3 A |
| LED strip, wire to wire | JST SM | Sold as latched pairs |
| 5 V power in | USB-C ([usb.md](../schematic/usb.md)) | Everyone owns the cable and the supply |
| 12 to 24 V, up to about 3 A | Molex Micro-Fit 3.0, 2-pin pigtail | Latched, two to four dollars; or a barrel jack for a wall supply |
| 12 to 24 V, up to about 7 A | Molex Mini-Fit Jr, 2-pin | Latched; finished cables rated 7.5 A, 16 AWG wires 9 A |
| Up to about 20 A | XT60 pigtail | Thick wire already soldered on. Inside a product, never plugged live |
| Bare wires someone will change on site | Pluggable screw terminal, 5.08 mm | A screwdriver is enough |
| Outdoors, or a machine that shakes | M12 | Screwed, sealed, sold in lengths; dearer |
| Plugged daily by a user | USB-C, or M12 for rough use | Made for hands |

## What is sold, family by family

| Family | Finished cable | Pigtail | Pre-crimped wires | Limit at a wire size | Holds by |
|---|---|---|---|---|---|
| JST PH 2.0 | 2 to 6 pins, 10 to 63 cm | yes | yes | 2 A, 24 AWG | friction, keyed |
| JST XH 2.5 | 2 to 12 pins, marketplaces | yes | yes | 3 A, 22 AWG | friction, keyed |
| JST SH 1.0 | 2 to 6 pins, 10 to 63 cm | yes | yes | 1 A, 28 AWG | friction, keyed |
| JST GH 1.25 | 2 to 6 pins, short | hard to find | yes | 1 A, 26 AWG | latch |
| JST VH 3.96 | short, marketplaces | yes | yes, 16 AWG | 10 A, 16 AWG | latch |
| JST SM | plug and socket pairs | yes | in part | 3 A | latch |
| 2.54 mm "Dupont" | ribbon jumpers | cut one | yes | read the listing | nothing: goes in backward |
| 2.54 mm IDC ribbon | 2x3 to 2x25 | cut one | no | signals | key, with a shrouded header |
| Micro-Fit 3.0 | 2 to 10 pins, 15 to 60 cm | yes | 18 to 22 AWG | 8.5 A, less with many pins | latch |
| Mini-Fit Jr | 2 to 10 pins, 0.5 to 2 m | yes | 16 to 20 AWG | 9 A, 16 AWG, 2 or 3 pins | latch |
| XT60 | plug to socket | yes, 12 AWG | no | 35 A, 12 AWG | friction, keyed |
| Barrel 5.5 mm | extension leads | yes | no | the wire's: 24 AWG on a common one | friction |

Limits are the makers' for genuine parts at the wire size shown. Stay well under them, and read the rating of the wire too. Where to
look: Pololu, Adafruit and SparkFun for small finished cables that say what they are; DigiKey and Mouser for the makers' own cables and
pre-crimped wires (search `pre-crimped lead` and the family); LCSC for short cables; AliExpress and Amazon for the rest,
where the listing is a claim to check.

## Pin 1 does not always go to pin 1

**A finished cable can be crossed, and the maker's own often is.** On Molex's drawings, the single-row Micro-Fit cable takes contact 1
to 4, 2 to 3, 3 to 2 and 4 to 1. The two-row one swaps within each row, 1 with 2 and 3 with 4. Every wire in both is black. Their
molded Mini-Fit Jr cable is straight. A crossed cable between two boards with the same pinout puts power on ground.

- Read the cable's drawing, not its title. Sellers write `same direction`, `reverse` or `type A`, and mean different things by them.
- If only a crossed cable is sold and both boards are yours, mirror the pinout on one of them, and say so on both.
- Pre-crimped wires put each wire where you want it: the way out when no finished cable fits.
- **Meter every cable from a new source, end to end, before it carries power.** Say this to the person in the assembly notes: which pin to
  which, and the color to expect.

## What listings get wrong

- **Color is not polarity.** One shop puts black on pin 1 of its PH cables and another puts red there; a barrel lead has a black and a
  black-striped wire, and the striped one is the center.
- **"JST 1.25" is not one thing.** It can be a JST GH, or a copy of Molex PicoBlade, and they do not mate. Look for the latch, and use the
  maker's series name.
- **XH is 2.5 mm, listed as 2.54.** A few pins fit either way; at ten the row no longer lines up.
- **Gauge as sold.** A two dollar barrel lead is 24 AWG. Cheap wire is also reported thinner than stated, or copper-clad aluminum: for power, buy a
  named wire.
- **Copies of a housing may not hold another maker's terminals.** Buy both halves and the wires from one source.
- **A "kit" may be loose terminals** that need the crimp tool. The words to look for are `pre-crimped`.
- PC power-supply cables with the same plug are wired differently from brand to brand. Do not reuse them.

Sources: [ready-made cable notes](../../../sources/parts/ready-made-cables.md).

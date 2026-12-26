# Connectors

Pin numbering across mating parts and cables, keying, look-alike families,
current and mechanical strength. Read when choosing any connector, and when
two boards or a cable connect.

## Pin 1 must meet pin 1

- A pinout is drawn from a viewpoint. A header and its mating receptacle,
  seen face-on, are mirror images; a connector moved to the bottom of the
  board mirrors again. For every board-to-board link and every cable, write
  down which pin meets which and decide "straight through or mirrored" on
  purpose.
- Take both halves of a board-to-board pair from the same manufacturer
  series and check their numbering against each other, not each against
  your schematic separately. A designer who mirrored a footprint and also
  swapped two pins, then "fixed" both in the next revision, ended with a
  second broken interconnect.
- IDC ribbon cables keep pin 1 to pin 1 along the stripe, but vendors number
  two-row headers differently (odd/even by row, or by column). Check the
  mating device's drawing.
- Pre-made wire-to-board cables are often reversed end to end, the connector maker's own included
  ([easy-wires.md](easy-wires.md#pin-1-does-not-always-go-to-pin-1)).
  Specify the cable or check it, and label pin 1 and each pin's function in
  silkscreen.
- FPC and FFC: top-contact versus bottom-contact connectors, and type A
  (contacts on the same side at both ends) versus type B (opposite sides)
  cables, each reverse the order. Draw the cable on the mechanical sketch.
- For standard connectors (USB, barrel jacks, RS-232, JTAG), take the pin
  numbering from the standard or the manufacturer's drawing, not a forum
  image.
- **A bought device's cable is part of the pinout.** Motors, servos and
  sensors ship with cables whose pin 1 can be the last pin of the connector
  you chose. Check with a meter on the real cable before first power, and
  write which end you counted from.
- Number two-row connectors the way the maker does and check that the
  footprint agrees. In Molex Micro-Fit, circuits 1 to N/2 are one row and pin
  n faces pin n + N/2, so a twisted pair takes facing pins; a 2.54 mm header
  counts odd and even across the rows.

## Keying and look-alikes

- Unkeyed connectors (0.1 inch headers) get plugged reversed or one pin off.
  Use shrouded or keyed parts, or arrange the pinout so reversal is harmless
  (ground on both end pins, supply in the middle). An empty position does not
  key a 0.1 inch housing: it still goes in either way round.
- **One family, different sizes.** Give each harness on a board its own pin
  count (6, 14, 16) in one connector family. One set of terminals and one crimp
  tool, and no plug fits the wrong socket.
- Do not use the same connector type for two different voltages or functions
  on one board; they will be swapped one day.
- Look-alike wire-to-board families differ in pitch: JST SH 1.0 mm, GH
  1.25 mm, ZH 1.5 mm, PH 2.0 mm, XH 2.5 mm. Marketplace "JST" parts are
  often a different family. Name family and pitch on the schematic and in
  the BOM.

## Current and strength

- Check the per-contact current rating and its derating when many contacts
  carry current; spread power across several pins.
  Read the rating for your wire gauge and circuit count: JST PH is 2 A, XH
  3 A; Micro-Fit 3.0 falls to about 5 A per contact in a 12-circuit housing.
- **Barrel jacks:** a plug with a 2.1 mm bore does not go on a 2.5 mm pin, and
  a 2.5 mm bore on a 2.1 mm pin makes contact only sometimes. Certified 24 V
  supplies of 5 A and up mostly use 5.5 x 2.5 mm; take the size from the
  supply's drawing before choosing the jack. Many desktop supplies tie the
  output negative to mains earth: your ground, and any USB cable or scope on
  it, is then grounded.
- Anything plugged by hand (USB, barrel jacks, terminal blocks, battery
  connectors) needs through-hole pins or SMD parts with through-hole anchors.
  Purely SMD connectors are the parts most often reported torn off.
- Leave room for the mating plug, its latch, fingers and the cable's bend,
  and check it with the cable plugged into the enclosure. A designer of
  twenty years reports forgetting exactly this.

## Live plugging

Most wire-to-board connectors have no pin that mates first (Micro-Fit,
Mini-Fit and JST included). If a powered cable is plugged in, the supply pin can
touch before ground: the board's bulk capacitors charge through the contact, and
the first current returns through signal pins and their clamp diodes. Choose a
connector with a ground-first contact, or switch the supply on after mating and
print `POWER OFF TO PLUG` at both ends. See
[hot plug](../schematic/protection.md#hot-plug-and-inrush).

## A board stacked on another board

- Add up the stack before choosing the socket: tallest part on the host,
  socket body, standoff, and the pin insertion the socket's drawing allows
  (minimum and maximum). A standard header often bottoms out or barely engages;
  elevated sockets come in steps (Samtec ESW, SSQ and similar).
- Put a standoff near every socket and every plug that is pushed by hand. A
  socket that overhangs its supports bends the board at each insertion and
  cracks ceramic capacitors nearby. If a support cannot go there, print the
  assembly order (`fit modules before mounting`).
- Check the pins of a host's header against the host's own schematic, not only
  its pin list ([../schematic/signals.md](../schematic/signals.md#a-host-computers-header)).

## Labels

- Silkscreen pin 1, the function of each pin where space allows, the
  connector family and pitch, and for power inputs the polarity and maximum
  voltage (`+ 12V MAX`, `center +`).
- Give every off-board signal group a ground pin; protect touchable pins
  ([../schematic/protection.md](../schematic/protection.md)).
- `+` and `-` at every power connector, in letters large enough to read, on the side the user sees, and the
  voltage beside them. It is the cheapest protection on the board.
- Cables sold ready-made are in [easy-wires.md](easy-wires.md); drawing one to be made is in
  [wire-harnesses.md](wire-harnesses.md).

Sources: [footprint and connector notes](../../../sources/parts/footprints-and-connectors.md);
our own boards and harnesses, 2026 (live plugging, host stacks, bought cables)

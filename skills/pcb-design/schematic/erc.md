# ERC and connectivity

What KiCad's electrical rules check catches, how to satisfy it honestly, and
the connectivity mistakes it misses. Read before running ERC, and whenever a
warning tempts you to suppress it.

## Run it

```bash
"$KICAD_CLI" sch erc --severity-all --exit-code-violations --format json --output out/erc.json board.kicad_sch
"$KICAD_CLI" sch erc --severity-exclusions --output out/erc-excluded.rpt board.kicad_sch
```

Exit code 5 means violations. Read the excluded list too: every exclusion is
someone's claim that they checked it, and a stale one hides a real error.
Annotate before running; duplicate references break ERC, the BOM and parity.

KiCad 10.0.6's ERC JSON declares `"coordinate_units": "mm"` but reports
item positions, and wire lengths in messages, 100 times too small. A pin at
16.51 mm reads `0.1651`. Multiply by 100 before locating anything by
position. DRC JSON positions are correct.

## Pin types are what ERC checks

ERC compares pin electrical types: a power input must be driven by a power
output, two outputs must not drive one net, an input must not float. It is
only as good as the pin types.

- In custom symbols set types truthfully: supply pins Power input, regulator
  outputs Power output, open-drain pins Open collector, pins the datasheet
  calls NC "Not connected", connector and passive-part pins Passive.
- A symbol from an outside library with every pin "Unspecified" or
  "Passive" turns ERC off for that part. Fix the types or check it by hand.

## PWR_FLAG

- `Input Power pin not driven by any Output Power pins` means the net has no
  power-output pin. Rails that enter through a connector, battery, fuse,
  ferrite bead, inductor or switch have only passive pins upstream.
- Place one PWR_FLAG per such net, at the point where power really enters
  (after the connector or fuse). GND from a connector needs one too.
- A rail passed through a ferrite or load switch (`+3V3` to `+3V3A`) is a new
  net and needs its own flag.
- Do not put flags on every net to quiet ERC. A flag on a net that a regulator
  should drive hides a missing or miswired regulator.

## No-connect flags

- Put a no-connect flag on each pin left open on purpose, after the datasheet
  confirms it may float. Some NC pins must stay unconnected (internally bonded
  to something), and some unused inputs must be tied
  ([signals.md](signals.md)).
- Never place a flag just to clear a warning.

## What ERC misses, or only warns about

- **Near-miss names.** `SDA` and `SDA1`, `I2C_SCL` and `I2C_SCK` are separate
  nets. If each name appears twice, both connect and ERC is silent. After ERC,
  export the netlist and read the sorted net names for near duplicates and for
  nets with a single pin.
- **Label scope.** A local label on one sheet and the same name on another
  sheet are different nets. Hierarchical labels need a matching sheet pin.
- **Hidden power pins.** An invisible Power-input pin connects to the global
  net with the same name as the pin (`VCC`, `VDD`, `GND`). A logic IC with a
  hidden `VCC` pin in a design whose rail is `+3V3` lands on a net called
  `VCC` that may be 5 V or nothing. Show all power pins, then confirm every IC
  supply pin sits on the intended rail.
- **Merged rails.** Two power symbols on one wire (`+5V` and `VBUS`) silently
  make one net named after one of them; KiCad warns about multiple net names.
  When two names are needed, join them through a part (0 ohm, ferrite, net
  tie) on purpose.
- **Dangling wires and pins** are only warnings. A wire end that stops near
  a pin is not connected; treat `pin not connected` and unconnected wire-end
  warnings as errors.
- **Everything about values and logic**: wrong rail, crossed TX/RX, inverted
  enable polarity, wrong strap level, wrong regulator variant. That is review
  ([../review/checklist.md](../review/checklist.md)).

## Footprints and parity

- Every placed symbol needs a footprint, except virtual ones (power symbols,
  flags). After updating the PCB, run DRC with `--schematic-parity`
  (command in [../kicad/checks.md](../kicad/checks.md)); parity catches missing footprints,
  extra footprints and net mismatches between schematic and board.
- KiCad 10 can declare pads that are internally connected (jumpers, the paired
  pins of a tactile switch) so ERC and DRC stop reporting them as separate
  nets. Use it instead of drawing extra wires.
- Symbol pin numbers map straight to footprint pad numbers. The mapping is the
  most common source of dead boards ([../parts/footprints.md](../parts/footprints.md)).

Sources: [structure and ERC notes](../../../sources/schematic/structure-and-erc.md), [KiCad 10 headless notes](../../../sources/routing/kicad-10-headless.md) (the JSON units)

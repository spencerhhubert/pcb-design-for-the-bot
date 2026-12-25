# Review renders

KiCad's own renders, for checking a design and for showing a reviewer the board as it will be built. Product pictures
are made in Blender instead ([photoreal.md](photoreal.md)).

```bash
"$KICAD_CLI" pcb render --side top --width 2400 --height 2250 --quality basic --background opaque --output out/top.png board.kicad_pcb
"$KICAD_CLI" pcb render --side bottom --width 2400 --height 2250 --quality basic --background opaque --output out/bottom.png board.kicad_pcb
```

Read both renders. Check pin 1, connector cable direction, mounting holes, copper exposure, readable silk and any
central opening. Renders show parts, not copper detail: look at each copper layer on its own as a plot too
([../routing/headless-kicad.md](../routing/headless-kicad.md)).

A render shared with people is an overview of the board as it will be built: the top side at `--quality basic` (about
20 s on a 130 mm board; `high` takes minutes and is for when someone asks for it), in KiCad's green. A dark mask hides
the routing, so leave it green even when the boards are ordered black. Make it on a render-only copy of the board and
project, never committed:

- **Parts fitted by hand are shown.** Power modules and other parts the assembler does not place are usually DNP, and
  DNP footprints do not render. Clear DNP on the copy for every part that will be on the delivered board. Parts
  nobody fits (unpopulated options, spare connectors) stay off.
- **Every fitted part has a body.** A render draws only the parts whose 3D models it finds. A fitted part without a
  body looks unplaced, and a reviewer reports it as missing. Before sharing,
  list the fitted footprints whose model path does not resolve or that have none.
- **The fab's own models** fill the gaps (KiCad 10's library has no JST VH or XA models) and show what the assembler
  actually fits: [fetch_models.sh](../scripts/fetch_models.sh) fetches them for every part in the fab's BOM, and
  [as_delivered.py](../scripts/as_delivered.py) makes the copy from the BOM and placement file (`--fit` for hand-fitted parts,
  `--mask Green` for a review render). It also prints how far each model's pads land from the board's, which shows a
  placement rotation the assembler would get wrong.
- **A color other than green** goes in the copy's stackup (`(color ...)` on the mask and silk layers, replacing any
  the board has) and renders with `--use-board-stackup-colors`. KiCad's stock "Black" mask is translucent and renders
  brown; use a near opaque custom color such as `#101010F2`.

When sharing a render, say what it leaves out.

Sources: [revision lessons](../../../sources/review/revision-lessons.md),
[KiCad 10 headless notes](../../../sources/routing/kicad-10-headless.md).

# Mechanical handoff

Exporting the board as STEP for mechanical CAD, and the dimensions to read
from it. Read when a board must fit an enclosure, mate with other parts, or
be checked in CAD.

```bash
"$KICAD_CLI" pcb export step --force --subst-models --include-tracks --include-pads --include-zones --output out/board.step board.kicad_pcb
```

- STEP copper is opt-in: `--include-tracks` covers tracks and vias,
  `--include-pads` covers pads (custom contact pads included),
  `--include-zones` covers zones.
- KiCad's STEP puts the board bottom at Z=0 with components at +Z.
- Specify the stackup when thickness matters to CAD: a nominal 1.6 mm
  default board exports a 1.51 mm substrate, with 0.035 mm copper on each
  side and 0.01 mm mask allowance per side. Read the exported bounds when
  setting contact height or connector clearances; nominal board thickness
  alone is not the STEP body height.
- Missing component models must be reported or modeled from their
  datasheets. `--subst-models` swaps VRML models for STEP ones of the same
  name; a VRML-only model cannot go into STEP.
- Write down the board's frame in the enclosure's axes with the export (origin,
  which way X, Y and Z point, which face is up) and give the bounding box. Most
  fit errors between board and case are a sign or an origin.
- Import with the CAD tool's own workflow, confirm the translation finished,
  and measure the imported part before mating it.
- **The board on its mate, in one frame.** To check a board on the
  computer or housing it plugs into, hang the mate's vendor STEP as an extra
  3D model on an ordinary top-side SMD footprint at 0 degrees (KiCad skips
  models on mounting holes and other virtual footprints), with the offset
  and rotation that put it in place. Export the board alone, then a copy of
  the board where that footprint carries only the mate's models, with
  `--no-board-body --component-filter REF`. Use the same `--user-origin`
  for both and give the models absolute paths: a relative path silently
  drops the model. The two STEPs then line up in CAD with no mates.
- **A 3D model's Z rotation can come out reversed in STEP.** A KiCad
  2x13 header model given `Rotation Z` +90 exported as -90, pointing off
  the board. Check every hand-placed model by its exported bounding box
  before trusting the fit.

Sources: our own boards, 2026, on KiCad 10.0.6.

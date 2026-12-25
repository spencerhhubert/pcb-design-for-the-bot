# Photoreal board renders

Product pictures of a board as it will be delivered, made in Blender's Cycles with
[pcb2blender](https://github.com/30350n/pcb2blender)'s board shader, solder joints and part materials. For checking a
design, KiCad's own renders are enough ([review.md](review.md)); KiCad's raytracer is not photoreal.

## Set up once

On a host with KiCad 10, Blender 5.1 or newer and an NVIDIA GPU:

```bash
BLENDER=/path/to/blender ./blender_setup.sh ~/pcb2blender
```

[blender_setup.sh](../scripts/blender_setup.sh) fetches pcb2blender v2.17.5 (KiCad 9 exporter, Blender 5.1 importer; both work on
KiCad 10 and Blender 5.2) and checks the release's SHA-256, unpacks the exporter as a package without its wx dialog,
raises the importer's Blender version cap (it stops at 5.2 and runs unchanged there) and installs it, and fetches Poly
Haven's `studio_small_09` HDRI (CC0).

## Make a picture

For a board seen straight from above, `render_board.py` does steps 2 and 3 in one command. It also closes the vias,
rounds the screw holes, keeps a small board's textures sharp, and lists fitted parts that have no 3D model:

```bash
BLENDER=/path/to/blender python3 render_board.py FOLDER/NAME.kicad_pcb top bottom
```

1. **The board as delivered, on a render-only copy.** Every fitted part needs a body, or it reads as "not placed".
   `fetch_models.sh MODELS BOM.csv` fetches the fab's footprint and model for every part in its BOM, then
   `as_delivered.py MODELS BOARD.kicad_pcb BOM.csv CPL.csv COPY.kicad_pcb --fit U3,U4,U5` draws each placed part as
   the fab's model at the placement file's position, shows the hand-fitted parts (`--fit`, DNP cleared, their own
   models), leaves unfitted options as bare pads, and sets the ordered colors (`--mask Black --silk White`, the
   defaults), which the board shader reads. `--origin X,Y` when the placement file is relative to the drill and place
   origin (0,0 when not). Parts the placement file puts on the Bottom layer go on the back, from JLCPCB's bottom
   rotation (180 minus the angle of the fab's footprint flipped onto the back); its unit suffix (`12.5mm`) is read.
   `--zscale J2=0.588` scales a fab model drawn at the wrong height (a generic 8.5 mm header for a 5.0 mm socket).
   Copy the project file beside the copy, and the board's own models where its footprints find them
   (`${KIPRJMOD}/...`) when `--own` keeps them.

   An older order's placement file may put parts' origins at pin 1, KiCad's footprint origin, instead of at the fab
   model's origin. The fab corrected that during its placement check, but the models would land beside their pads,
   and the landing report shows it (8.9 mm for a 1x8 socket). `--snap all` moves each part that lands more than
   0.5 mm off to where its model's pads meet the board's. It keeps the file's rotation or turns it by a quarter, and
   prefers the file's rotation when a pattern is symmetric. A part whose fab model has a different pin spacing than
   the footprint cannot snap. `--own REF,REF` draws it with the board's own model instead.
   Some EasyEDA bodies sit millimeters from their own pins, or are turned half round, though the pads match (USB-C
   shells and right-angle headers above all). `as_delivered.py` compares each body with KiCad's courtyard: one more than
   2 mm off is replaced by KiCad's model, or moved into place when KiCad has none. It says which; look at those parts.
2. **Export** (seconds, CPU): `python3 pcb3d_export.py COPY.kicad_pcb BOARD.pcb3d`. It runs pcb2blender's
   exporter without the PCB editor, with KiCad's own VRML export (meters, no DNP models, models beside it), and maps
   KiCad 10's drill shapes to the exporter's (it reads KiCad 9's, and dropped every oblong hole as unknown).
3. **Render** (GPU): `blender -b -P render_pcb.py -- BOARD.pcb3d OUT.png X0,Y0,X1,Y1 --hdri
   ~/pcb2blender/hdri/studio_small_09_2k.exr`, where `X0,Y0,X1,Y1` is the Edge.Cuts box in mm (defaults: 256
   samples, environment 0.15, -3 EV). Add `--white` for a plain white background (the transparent render
   composited onto exactly 255 white; a white world seen by the camera comes out 254 in places under AgX),
   `--size WxH --ppmm N` to match an existing picture's framing, and `--exposures -2.5,-3.5` to save the same render
   at other exposures. `--view bottom` shows the back as seen from behind (turned over left to right, mirrored), and
   `--view angle` an orthographic view from `--elevation` degrees (35) and `--azimuth` degrees round from the board's
   +x side (-60), framed on every part, 4:3 at `--res`. `OUT.map.json` maps board mm to pixels for overlays (top and
   bottom views).
4. **Preview first**: `--res 1200 --samples 48` takes about 40 s on an RTX 3090, most of it the import. A final at
   2968 x 2776 and 256 samples takes about 2 minutes.

## What makes it look real

- **Part colors are display colors.** VRML and STEP colors from KiCad's and EasyEDA's models are sRGB, as their
  viewers show them; pcb2blender reads an unnamed material's color as linear, so a 0.22 gray socket renders almost
  white. `render_pcb.py` renames each unnamed part material for mat4cad from its color read as sRGB before the
  importer's material step: gold-hued (hue 0.08 to 0.18, saturation over 0.25, value over 0.6) becomes gold pins,
  near-gray from 0.6 to 0.8 value becomes tin pins, the rest plastic of that color. Dark bodies (value under 0.35)
  get mat4cad's glossy variant: its plastic carries roughness noise, which shows as cloudy gray patches on a large
  flat top lit from the side (a power module's), while a glossy top's reflections miss the camera and it reads black.
- **Nothing bright overhead.** A straight-down camera sees the mirror image of the zenith in the solder mask and every
  glossy body. Keep the environment dim (HDRI strength 0.15) and light with two large disk lights (1.2 x the board) at
  48 degrees elevation, key from 135 degrees and fill from -30 degrees at 0.45 of its power.
- **Expose for black mask.** AgX with the Medium High Contrast look at -3 EV keeps black mask black, traces visible
  under it, and white silkscreen white. An over-lit scene reads gray and flat: darks lift, white silk clips. Choose
  from one render saved at several exposures rather than rendering again.
- Cycles on CUDA with OpenImageDenoise on the GPU; OptiX is not needed.

## Traps

- `bpy.ops.wm.read_factory_settings()` unloads installed extensions: the import operator then "could not be found".
  Empty the scene by removing its objects instead.
- pcb2blender's layer images are in page coordinates, so the VRML is exported with `--user-origin 0x0mm` to match.
- easyeda2kicad bakes the model origin fix into its `.wrl` only; `as_delivered.py` uses the `.wrl`, not its `.step`.
- A board's own mask color line wins over one added after it; `as_delivered.py` replaces it (an adapter whose file
  said green rendered green until it did).
- **A plug-in module from a vendor's STEP** (a breakout in its sockets) goes on as an extra footprint carrying the
  STEP, offset up by the socket height. KiCad converts it into the export's VRML. A STEP exported from Fusion carries
  its solder mask color only as a Fusion appearance, so the board comes out tan. Paint the body's material in the
  exported `.wrl`, and keep the color's value under 0.35: a brighter one gets semi-matte noise, which clouds a flat
  board that size.

## Licenses

pcb2blender is GPLv3; the pictures it makes are not covered by it. Poly Haven HDRIs are CC0.
[kicad-blender-render](https://github.com/No1089/kicad-blender-render) (generated solder joints, copper relief, shot
sets) is PolyForm Noncommercial: not for pictures of products for sale.

Sources: [photoreal render notes](../../../sources/rendering/photoreal.md).

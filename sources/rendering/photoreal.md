# Photoreal rendering: sources

Behind [photoreal renders](../../skills/pcb-design/rendering/photoreal.md). Read and tried November 2026.

- **[pcb2blender](https://github.com/30350n/pcb2blender)**, GPL-3.0. The usual KiCad to Blender route, and the one the skill uses. Its own exporter runs inside the editor;
  `kicad-cli pcb export vrml --units m --no-dnp --user-origin 0x0mm --models-dir DIR --models-relative` made the same files headless on KiCad 10.0.6. The importer ran on Blender 5.2.1 once its
  manifest's version limit was raised. Two things we found:
  - Its material step reads unnamed models' sRGB colors as linear, so black plastics come out light gray. Rename the materials first.
  - Its plastic shader adds noise that shows as cloudy patches on large flat tops.
- **[kicad-blender-render](https://github.com/No1089/kicad-blender-render)**, PolyForm Noncommercial 1.0.0. Headless, with solder fillets and mask relief. Taken: keep lights out of the solder mask's mirror direction. Not used, because the license excludes commercial pictures.
- **[kicad-to-blender-pro](https://github.com/g210101021/kicad-to-blender-pro)** and **[ZoidTechnology/KiCad-Tools](https://github.com/ZoidTechnology/KiCad-Tools)**. Looked at, not used.
- **Poly Haven, [studio_small_09](https://polyhaven.com/a/studio_small_09)**, CC0. The studio lighting.
- **Exposure, from our own test on a black board:** full environment light with 900 W area lights washed it out. A 20 W key and 9 W fill at 48 degrees, environment 0.15, looked right at -3 EV (AgX).

# Rendering

Pictures of a board: quick KiCad renders for checking a design, and photoreal Blender renders of the product.

1. [review.md](review.md): KiCad renders for a review or a design check, top and bottom, with every fitted part
   shown.
2. [photoreal.md](photoreal.md): product pictures (a shop, a datasheet) in Blender with pcb2blender, from the board as
   delivered.

Both start from a render-only copy of the board as it will be delivered:
[fetch_models.sh](../scripts/fetch_models.sh) gets the fab's footprint and 3D model for every part in its BOM, and
[as_delivered.py](../scripts/as_delivered.py) draws each placed part as that model, at the placement file's position, with
hand-fitted parts shown and the ordered colors. The Blender scripts are [blender_setup.sh](../scripts/blender_setup.sh),
[pcb3d_export.py](../scripts/pcb3d_export.py) and [render_pcb.py](../scripts/render_pcb.py);
[render_board.py](../scripts/render_board.py) runs the export and the render in one go.

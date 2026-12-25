# Runs inside Blender (5.1 or newer, pcb2blender's importer installed), for render_board.py:
# blender -b --python-exit-code 1 -P render_scene.py -- RENDER_PCB.py SCENE.json IN.pcb3d OUT.png X0,Y0,X1,Y1 [options]
# render_pcb.py makes the picture: everything after SCENE.json is its command line. This adds
# what that script does not do, each needed once a small board fills a large picture or its parts are KiCad's own:
#  - The board's texture at the picture's resolution. The importer rasterizes copper, mask and silkscreen at 1016 dpi
#    (40 px/mm) whatever the render's size, so a small board shown large comes out blurred.
#  - The solder mask's grain kept faint. The importer's mask has a mottle a tenth of a millimeter across, a faint
#    texture at 20 px/mm and a coarse speckle at 80; it is weakened by as much as the picture is enlarged.
#  - Vias closed. A via's hole lets the white background through, a white dot on the mask that reads as silkscreen;
#    each gets a plug in the mask's color just under the surface, as a tented via looks.
#  - Open holes round. KiCad's VRML draws a round hole as a polygon of about 20 sides, with slivers of bare laminate
#    left in its corners; each hole nothing is fitted in is cut again as a circle.
#  - Tin leads. KiCad's library models paint leads and terminations one gray, which render_pcb.py takes for
#    white plastic (it knows the assembler's models' colors); they become tin.
#  - Bare pads that read as tin. The importer's HASL is nearly a mirror, and render_pcb.py's lighting keeps what is
#    overhead dark so the mask stays black: a flat pad with nothing soldered to it rendered black.
#  - Gold that reads as gold. The importer's ENIG is a pale cream, which these lights wash out to white.
#  - No render on the CPU. render_pcb.py falls back to it when no GPU answers, which takes many minutes; refused here.
#  - The importer's temporary files in a folder of this run's own (it shares one fixed folder with the exporter,
#    which empties it).
# SCENE.json: {"texture_dpi": N, "mask_grain": 0 to 1, "vias": [[x, y, drill], ...], "holes": [[x, y, drill], ...]},
# places and drills in KiCad mm.
import importlib
import json
import os
import runpy
import shutil
import sys
import tempfile
import traceback

import bmesh
import bpy
from mathutils import Matrix, Vector

IMPORTER = 'bl_ext.user_default.pcb3d_importer'
RECESS_MM = 0.03       # a via plug's face below the board's surface
PLUG_OVERSIZE = 1.15   # of the drill's radius: the hole in the mesh is a polygon, the plug fills its corners
# The name render_pcb.py gives the gray of KiCad's leads ("metal gray pins", 0.824, 0.820, 0.781), and tin's.
KICAD_LEADS, TIN = 'plastic-custom_d2d1c7-semi_matte', 'special-pins_silver-default'
BARE_PAD_ROUGHNESS = 0.4  # the importer's finish has 0.15
ENIG_GOLD = (0.72, 0.36, 0.07, 1.0)  # linear

separator = sys.argv.index('--')
render_script, scene_path = sys.argv[separator + 1:separator + 3]
del sys.argv[separator + 1:separator + 3]
edge = [float(v) for v in sys.argv[separator + 3].split(',')]
with open(scene_path) as f:
    extras = json.load(f)
materials = importlib.import_module(IMPORTER + '.materials')


operator = importlib.import_module(IMPORTER + '.importer').PCB2BLENDER_OT_import_pcb3d
rasterize = operator.svg2img
operator.svg2img = staticmethod(lambda svg_path, dpi: rasterize(svg_path, max(dpi, extras['texture_dpi'])))


def cylinders(scene, board, name, holes, oversize, shorten_mm, segments):
    """An object of one upright cylinder per hole (x, y, drill in KiCad mm), in the board's own frame: through the
    board and beyond, or SHORTEN_MM short of each face."""
    low, high = (Vector([f(c[i] for c in board.bound_box) for i in range(3)]) for f in (min, max))
    per_mm = (high.x - low.x) / (edge[2] - edge[0])
    depth = high.z - low.z - 2 * shorten_mm * per_mm if shorten_mm else 3 * (high.z - low.z)
    shapes = bmesh.new()
    for x, y, drill in holes:
        center = Vector((low.x + (x - edge[0]) * per_mm, high.y - (y - edge[1]) * per_mm, (low.z + high.z) / 2))
        radius = drill / 2 * per_mm * oversize
        bmesh.ops.create_cone(shapes, cap_ends=True, segments=segments, radius1=radius, radius2=radius, depth=depth,
                              matrix=Matrix.Translation(center))
    mesh = bpy.data.meshes.new(name)
    shapes.to_mesh(mesh)
    shapes.free()
    obj = bpy.data.objects.new(name, mesh)
    scene.collection.objects.link(obj)
    obj.matrix_world = board.matrix_world
    return obj


def plugVias(scene, board, mask):
    plugs = cylinders(scene, board, 'via plugs', extras['vias'], PLUG_OVERSIZE, RECESS_MM, 32)
    material = bpy.data.materials.new('via plug')
    shader = next(n for n in material.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    shader.inputs['Base Color'].default_value = mask.inputs['Dark Color'].default_value
    shader.inputs['Roughness'].default_value = 0.4
    plugs.data.materials.append(material)


def roundHoles(scene, board):
    cutter = cylinders(scene, board, 'round holes', extras['holes'], 1.0, 0, 128)
    cutter.hide_render = True
    cut = board.modifiers.new('round holes', 'BOOLEAN')
    cut.operation, cut.solver, cut.object = 'DIFFERENCE', 'EXACT', cutter


def finish(scene):
    if scene.cycles.device != 'GPU':
        raise RuntimeError('no GPU for Cycles: not rendering on the CPU')
    for material in bpy.data.materials:
        if materials.remove_blender_name_suffix(material.name) == KICAD_LEADS:
            material.name = TIN
            materials.enhance_materials([material])
    board = max((o for o in scene.objects if o.type == 'MESH'), key=lambda o: o.dimensions.x * o.dimensions.y)
    nodes = board.data.materials[0].node_tree.nodes
    nodes['exposed_copper'].inputs['Roughness'].default_value = BARE_PAD_ROUGHNESS
    if nodes['exposed_copper'].surface_finish == 'ENIG':
        nodes['exposed_copper'].inputs['Color'].default_value = ENIG_GOLD
    nodes['solder_mask'].inputs['Texture Strength'].default_value = extras['mask_grain']
    if extras['vias']:
        plugVias(scene, board, nodes['solder_mask'])
    if extras['holes']:
        roundHoles(scene, board)


def beforeRender(scene, *_):
    """As the render starts: render_pcb.py has imported the board, turned it for its view and chosen a device.
    Blender carries on past an error raised here, so a failure ends it."""
    try:
        finish(scene)
    except Exception as error:
        traceback.print_exc()
        print(f'FAIL {error}', flush=True)
        shutil.rmtree(tempfile.tempdir, ignore_errors=True)
        os._exit(1)


bpy.app.handlers.render_init.append(beforeRender)
with tempfile.TemporaryDirectory() as own:
    tempfile.tempdir = own
    runpy.run_path(render_script, run_name='__main__')

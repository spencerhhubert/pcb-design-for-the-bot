# Runs inside Blender 5.1+ with pcb2blender's importer installed (blender_setup.sh):
# blender -b -P render_pcb.py -- IN.pcb3d OUT.png X0,Y0,X1,Y1 [--size WxH --ppmm PX_PER_MM | --res W --margin PCT]
#     [--samples 256] [--hdri FILE.exr] [--env 0.15] [--key 1.0] [--exposure -3] [--exposures -2.5,-3.5] [--white]
#     [--view top|bottom|angle] [--elevation 35] [--azimuth -60]
# X0,Y0,X1,Y1 is the board outline's box in KiCad mm. A photoreal, orthographic render of the board: straight down on
# its top (--view top) or its bottom (the board turned over left to right, as seen from behind), or seen from ELEVATION
# degrees above the board and AZIMUTH degrees round from its +x side, framed on every part (4:3 at --res).
# OUT.png (transparent, or on pure white with --white), OUT_ev<E>.png for each extra exposure, and for the straight-down
# views OUT.map.json with px = x_mm * px_per_mm + x0 and py = y_mm * px_per_mm + y0 (a bottom view's px_per_mm is
# negative: it is mirrored).
import colorsys
import importlib
import json
import math
import os
import sys

import bpy
import numpy
from mathutils import Matrix, Vector

DEFAULTS = {'res': 4000, 'margin': 3.0, 'size': '', 'ppmm': 0.0, 'samples': 256, 'hdri': '', 'env': 0.15, 'key': 1.0,
            'exposure': -3.0, 'exposures': '', 'white': False, 'view': 'top', 'elevation': 35.0, 'azimuth': -60.0}
LIGHTS = (('key', 135, 1.0), ('fill', -30, 0.45))  # azimuth (degrees) and share of the key light's power
LIGHT_ELEVATION = 48
KEY_WATTS_PER_130MM = 20.0
IMPORTER = 'bl_ext.user_default.pcb3d_importer'

argv = sys.argv[sys.argv.index('--') + 1:]
src_path, out_path, edge = argv[0], argv[1], [float(v) for v in argv[2].split(',')]
opt = dict(DEFAULTS)
rest = argv[3:]
while rest:
    key = rest.pop(0)[2:]
    opt[key] = True if isinstance(DEFAULTS[key], bool) else type(DEFAULTS[key])(rest.pop(0))

for obj in list(bpy.data.objects):  # empty the start-up scene; a factory reset would unload the importer
    bpy.data.objects.remove(obj)
scene = bpy.context.scene

# Part colors. KiCad's and EasyEDA's VRML colors are display (sRGB) values, as their own viewers show them, but
# pcb2blender reads an unnamed material's color as linear: a 0.22 gray socket renders almost white. Before its
# material step, each unnamed part material is named for mat4cad from its color read as sRGB: gold and tin pins
# become metal, the rest plastic of that color. Named KiCad materials (PIN-01, IC-BODY-EPOXY-04, ...) keep their map.
importer = importlib.import_module(IMPORTER + '.importer')
materials = importlib.import_module(IMPORTER + '.materials')
enhanceMaterials = importer.enhance_materials


def mat4cadName(r, g, b):
    hue, sat, val = colorsys.rgb_to_hsv(r, g, b)
    if 0.08 < hue < 0.18 and sat > 0.25 and val > 0.6:
        return 'special-pins_gold-default'
    if sat < 0.1 and 0.6 < val < 0.8:
        return 'special-pins_silver-default'
    hex_color = ''.join(f'{round(min(max(c, 0), 1) * 255):02x}' for c in (r, g, b))
    # mat4cad adds roughness noise to plastic, which shows as cloudy patches on a large flat top (a power module) lit
    # from the side; dark bodies are made glossy, so their reflections miss a straight-down camera and they read black
    return f'plastic-custom_{hex_color}-{"glossy" if val < 0.35 else "semi_matte"}'


def enhanceWithDisplayColors(part_materials):
    part_materials = list(part_materials)
    for material in part_materials:
        name = materials.remove_blender_name_suffix(material.name)
        if materials.Mat4CadMaterial.from_name(name) or name in materials.KICAD_2_MAT4CAD or not material.node_tree:
            continue
        shader = next((n for n in material.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if shader and not shader.inputs['Base Color'].is_linked:
            material.name = mat4cadName(*shader.inputs['Base Color'].default_value[:3])
    enhanceMaterials(part_materials)


importer.enhance_materials = enhanceWithDisplayColors
bpy.ops.pcb2blender.import_pcb3d(filepath=src_path, import_components=True, add_solder_joints='SMART',
                                 center_boards=False, cut_boards=True, stack_boards=True, merge_materials=True,
                                 enhance_materials=True, pcb_material='RASTERIZED', texture_dpi=1016.0)


def worldBox(obj):
    points = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    return [f(p[i] for p in points) for f in (min, max) for i in range(3)]


# the board is the mesh with the largest top-view area; KiCad mm map onto its box
meshes = [o for o in scene.objects if o.type == 'MESH']
board = max(meshes, key=lambda o: (lambda b: (b[3] - b[0]) * (b[4] - b[1]))(worldBox(o)))
bx0, by0, bz0, bx1, by1, bz1 = worldBox(board)
if opt['view'] == 'bottom':  # turned over left to right about the board's own center line
    pivot = Vector(((bx0 + bx1) / 2, (by0 + by1) / 2, (bz0 + bz1) / 2))
    turn = Matrix.Translation(pivot) @ Matrix.Rotation(math.pi, 4, 'Y') @ Matrix.Translation(-pivot)
    for obj in [o for o in scene.objects if o.parent is None]:
        obj.matrix_world = turn @ obj.matrix_world
    bpy.context.view_layer.update()
ex0, ey0, ex1, ey1 = edge
units_per_mm = (bx1 - bx0) / (ex1 - ex0)
top_z = max(worldBox(o)[5] for o in meshes)
w_mm, h_mm = ex1 - ex0, ey1 - ey0
if opt['view'] == 'angle':
    res_x = opt['res']
    res_y = round(res_x * 3 / 4)
elif opt['size']:
    res_x, res_y = (int(v) for v in opt['size'].split('x'))
    view_w_mm = res_x / opt['ppmm']
else:
    margin_mm = opt['margin'] / 100 * max(w_mm, h_mm)
    res_x = opt['res']
    res_y = round(res_x * (h_mm + 2 * margin_mm) / (w_mm + 2 * margin_mm))
    view_w_mm = w_mm + 2 * margin_mm
scene.render.resolution_x, scene.render.resolution_y, scene.render.resolution_percentage = res_x, res_y, 100

camera_data = bpy.data.cameras.new('camera')
camera = bpy.data.objects.new('camera', camera_data)
scene.collection.objects.link(camera)
scene.camera = camera
cx, cy = (bx0 + bx1) / 2, (by0 + by1) / 2
if opt['view'] == 'angle':  # orthographic along the view direction, framed on every part's projected corners
    corners = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
    center = sum(corners, Vector()) / len(corners)
    elevation, azimuth = math.radians(opt['elevation']), math.radians(opt['azimuth'])
    toward = Vector((math.cos(elevation) * math.cos(azimuth), math.cos(elevation) * math.sin(azimuth),
                     math.sin(elevation)))
    camera.rotation_euler = (-toward).to_track_quat('-Z', 'Y').to_euler()
    bpy.context.view_layer.update()
    right, up = (camera.matrix_world.to_3x3() @ Vector(axis) for axis in ((1, 0, 0), (0, 1, 0)))
    across = [(c - center).dot(right) for c in corners]
    along = [(c - center).dot(up) for c in corners]
    camera_data.type = 'ORTHO'
    camera_data.sensor_fit = 'HORIZONTAL'
    camera_data.ortho_scale = max(max(across) - min(across), (max(along) - min(along)) * res_x / res_y) * 1.06
    reach = max((c - center).length for c in corners)
    camera.location = (center + right * (max(across) + min(across)) / 2 + up * (max(along) + min(along)) / 2
                       + toward * reach * 4)
    camera_data.clip_start, camera_data.clip_end = reach / 100, reach * 10
else:
    camera_data.type = 'ORTHO'
    camera_data.sensor_fit = 'HORIZONTAL'
    camera_data.ortho_scale = view_w_mm * units_per_mm
    camera_data.clip_end = 10
    camera.location = (cx, cy, top_z + 0.5)

# Light. Looking straight down, the camera sees the mirror image of whatever is overhead in every glossy surface
# (solder mask, plastic), so the environment is kept dim and two large area lights at 48 degrees do the lighting.
world = bpy.data.worlds.new('studio')
scene.world = world
world.use_nodes = True  # still needed in 5.2 for a new world to have a node tree
tree = world.node_tree
tree.nodes.clear()
background = tree.nodes.new('ShaderNodeBackground')
output = tree.nodes.new('ShaderNodeOutputWorld')
background.inputs['Strength'].default_value = opt['env']
if opt['hdri']:
    environment = tree.nodes.new('ShaderNodeTexEnvironment')
    environment.image = bpy.data.images.load(opt['hdri'])
    tree.links.new(environment.outputs[0], background.inputs['Color'])
tree.links.new(background.outputs[0], output.inputs[0])
size = max(w_mm, h_mm) * units_per_mm
for name, azimuth, share in LIGHTS:
    light_data = bpy.data.lights.new(name, 'AREA')
    light_data.shape = 'DISK'
    light_data.size = size * 1.2
    light_data.energy = KEY_WATTS_PER_130MM * opt['key'] * share * (size / 0.13) ** 2
    light = bpy.data.objects.new(name, light_data)
    scene.collection.objects.link(light)
    elevation, distance = math.radians(LIGHT_ELEVATION), size * 2.2
    light.location = (cx + distance * math.cos(elevation) * math.cos(math.radians(azimuth)),
                      cy + distance * math.cos(elevation) * math.sin(math.radians(azimuth)),
                      top_z + distance * math.sin(elevation))
    light.rotation_euler = (Vector((cx, cy, top_z)) - light.location).to_track_quat('-Z', 'Y').to_euler()

# Cycles on CUDA (OptiX is not needed), denoised on the GPU
scene.render.engine = 'CYCLES'
preferences = bpy.context.preferences.addons['cycles'].preferences
preferences.compute_device_type = 'CUDA'
preferences.get_devices()
for device in preferences.devices:
    device.use = device.type == 'CUDA'
scene.cycles.device = 'GPU' if any(d.use for d in preferences.devices) else 'CPU'
print('render devices', [d.name for d in preferences.devices if d.use], 'on', scene.cycles.device)
scene.cycles.samples = opt['samples']
scene.cycles.use_adaptive_sampling = True
scene.cycles.use_denoising = True
scene.cycles.denoiser = 'OPENIMAGEDENOISE'
scene.cycles.denoising_use_gpu = True
scene.render.use_persistent_data = True
scene.render.film_transparent = True
scene.view_settings.view_transform = 'AgX'
scene.view_settings.look = 'AgX - Medium High Contrast'
scene.view_settings.exposure = opt['exposure']
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGBA'


def flattenOnWhite(path):
    # the saved picture over pure white: a white world seen by the camera comes out 254 in places under AgX
    image = bpy.data.images.load(path)
    pixels = numpy.empty(len(image.pixels), dtype=numpy.float32)
    image.pixels.foreach_get(pixels)
    rgba = pixels.reshape(-1, 4)
    rgba[:, :3] = rgba[:, :3] * rgba[:, 3:] + (1 - rgba[:, 3:])
    rgba[:, 3] = 1
    image.pixels.foreach_set(pixels)
    image.save()
    bpy.data.images.remove(image)


renders = [(out_path, opt['exposure'])]
renders += [(f'{os.path.splitext(out_path)[0]}_ev{float(v):+g}.png', float(v)) for v in opt['exposures'].split(',') if v]
scene.render.filepath = out_path
bpy.ops.render.render(write_still=True)
for path, exposure in renders:
    scene.view_settings.exposure = exposure
    if path != out_path:  # the same render at another exposure
        bpy.data.images['Render Result'].save_render(path, scene=scene)
    if opt['white']:
        flattenOnWhite(path)

if opt['view'] == 'angle':
    print('wrote', out_path)
else:
    px_per_unit = res_x / camera_data.ortho_scale
    left, top = cx - camera_data.ortho_scale / 2, cy + camera_data.ortho_scale * res_y / res_x / 2
    pixel_map = {'px_per_mm': units_per_mm * px_per_unit, 'x0': (bx0 - ex0 * units_per_mm - left) * px_per_unit,
                 'y0': (top - by1 - ey0 * units_per_mm) * px_per_unit, 'res': [res_x, res_y]}
    if opt['view'] == 'bottom':  # x mirrored about the board's center line
        pixel_map['px_per_mm'] = [-pixel_map['px_per_mm'], pixel_map['px_per_mm']]
        pixel_map['x0'] = (bx1 + ex0 * units_per_mm - left) * px_per_unit
    with open(os.path.splitext(out_path)[0] + '.map.json', 'w') as f:
        json.dump(pixel_map, f, indent=1)
    print('wrote', out_path, pixel_map)

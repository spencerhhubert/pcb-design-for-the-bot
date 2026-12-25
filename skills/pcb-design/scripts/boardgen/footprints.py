"""Footprints a project writes into its own .pretty library: ones made here from a part's drawing, and KiCad's own
with a change (a model, a description, joined pads). Each function returns (name, text); writeLibrary() saves a set
and removes files no longer made."""
from pathlib import Path

from .kicad import KICAD_FOOTPRINTS
from .sexpr import atom, children, getUuid, number, parse, quote, setChild, write


def _uuid(key):
    return quote(getUuid('footprint:' + key))


def prop(key, name, value, x, y, layer, hide=False):
    hidden = ' (hide yes)' if hide else ''
    return (f'\t(property {quote(name)} {quote(value)} (at {number(x)} {number(y)} 0) (layer {quote(layer)}){hidden} '
            f'(uuid {_uuid(key + name)}) (effects (font (size 1 1) (thickness 0.15))))')


def line(key, index, a, b, layer, width=0.12):
    return (f'\t(fp_line (start {number(a[0])} {number(a[1])}) (end {number(b[0])} {number(b[1])}) '
            f'(stroke (width {width}) (type solid)) (layer {quote(layer)}) (uuid {_uuid(f"{key}line{index}")}))')


def rect(key, index, a, b, layer, width=0.05):
    return (f'\t(fp_rect (start {number(a[0])} {number(a[1])}) (end {number(b[0])} {number(b[1])}) '
            f'(stroke (width {width}) (type solid)) (fill no) (layer {quote(layer)}) (uuid {_uuid(f"{key}rect{index}")}))')


def circle(key, index, center, radius, layer, width=0.05):
    return (f'\t(fp_circle (center {number(center[0])} {number(center[1])}) '
            f'(end {number(center[0] + radius)} {number(center[1])}) (stroke (width {width}) (type solid)) (fill no) '
            f'(layer {quote(layer)}) (uuid {_uuid(f"{key}circle{index}")}))')


def smdPad(key, pad_number, x, y, w, h, shape='roundrect', layers=('F.Cu', 'F.Mask', 'F.Paste'), ratio=0.2):
    round_text = f' (roundrect_rratio {ratio})' if shape == 'roundrect' else ''
    return (f'\t(pad {quote(pad_number)} smd {shape} (at {number(x)} {number(y)}) (size {number(w)} {number(h)}) '
            f'(layers {" ".join(quote(layer) for layer in layers)}){round_text} (uuid {_uuid(f"{key}pad{pad_number}{x}{y}")}))')


def thruPad(key, pad_number, x, y, size, drill, shape='circle', slot=None):
    """A plated through pad. SLOT (w, h) makes an oval drill, with SIZE then (w, h) too."""
    if slot:
        return (f'\t(pad {quote(pad_number)} thru_hole oval (at {number(x)} {number(y)}) '
                f'(size {number(size[0])} {number(size[1])}) (drill oval {number(slot[0])} {number(slot[1])}) '
                f'(layers "*.Cu" "*.Mask") (uuid {_uuid(f"{key}pad{pad_number}{x}{y}")}))')
    return (f'\t(pad {quote(pad_number)} thru_hole {shape} (at {number(x)} {number(y)}) (size {number(size)} {number(size)}) '
            f'(drill {number(drill)}) (layers "*.Cu" "*.Mask") (uuid {_uuid(f"{key}pad{pad_number}{x}{y}")}))')


def hole(key, x, y, drill):
    return (f'\t(pad "" np_thru_hole circle (at {number(x)} {number(y)}) (size {number(drill)} {number(drill)}) '
            f'(drill {number(drill)}) (layers "*.Cu" "*.Mask") (uuid {_uuid(f"{key}hole{x}{y}")}))')


def model(path, offset=(0, 0, 0), rotate=(0, 0, 0), scale=(1, 1, 1)):
    return (f'\t(model {quote(path)} (offset (xyz {offset[0]} {offset[1]} {offset[2]})) '
            f'(scale (xyz {scale[0]} {scale[1]} {scale[2]})) (rotate (xyz {rotate[0]} {rotate[1]} {rotate[2]})))')


def written(name, descr, tags, attr, body, ref_y=-2.2, value_y=2.2):
    lines = [f'(footprint {quote(name)}', '\t(version 20260206)', '\t(generator "boardgen")',
             '\t(generator_version "10.0")', '\t(layer "F.Cu")', f'\t(descr {quote(descr)})', f'\t(tags {quote(tags)})',
             prop(name, 'Reference', 'REF**', 0, ref_y, 'F.SilkS'), prop(name, 'Value', name, 0, value_y, 'F.Fab'),
             prop(name, 'Datasheet', '', 0, 0, 'F.Fab', hide=True),
             prop(name, 'Description', '', 0, 0, 'F.Fab', hide=True), f'\t(attr {attr})',
             '\t(duplicate_pad_numbers_are_jumpers no)'] + body + ['\t(embedded_fonts no)', ')']
    return name, '\n'.join(lines)


def plainHole(name, drill, keep_radius, descr):
    """A hole with no copper. Its courtyard on both sides is the circle a screw head, washer, boss or pin needs,
    so DRC keeps parts out of it."""
    body = [circle(name, 0, (0, 0), drill / 2, 'Cmts.User', 0.15), circle(name, 1, (0, 0), keep_radius, 'F.CrtYd'),
            circle(name, 2, (0, 0), keep_radius, 'B.CrtYd'), hole(name, 0, 0, drill)]
    return written(name, descr, 'hole', 'exclude_from_pos_files exclude_from_bom', body,
                   ref_y=-keep_radius - 1, value_y=keep_radius + 1)


def derived(source, name, descr=None, model_path=None, jumpers=None, edit=None):
    """KiCad's footprint SOURCE ('Library.pretty/Name.kicad_mod') renamed NAME, optionally with another description
    or model, its duplicate pad numbers marked as joined, or changed by EDIT(node)."""
    node = parse((KICAD_FOOTPRINTS / source).read_text())
    node[1] = quote(name)
    if descr:
        setChild(node, 'descr', [quote(descr)])
    if jumpers is not None:
        setChild(node, 'duplicate_pad_numbers_are_jumpers', ['yes' if jumpers else 'no'])
    if model_path:
        node[:] = [item for item in node if not (isinstance(item, list) and item[0] == 'model')]
        node.append(parse(model(model_path).strip()))
    for item in children(node, 'property'):
        if atom(item[1]) == 'Value':
            item[2] = quote(name)
    if edit:
        edit(node)
    return name, write(node)


def writeLibrary(folder, library, footprints):
    target = Path(folder) / (library + '.pretty')
    target.mkdir(parents=True, exist_ok=True)
    names = set()
    for name, body in footprints:
        (target / (name + '.kicad_mod')).write_text(body + '\n')
        names.add(name + '.kicad_mod')
    for stale in target.glob('*.kicad_mod'):
        if stale.name not in names:
            stale.unlink()
    return sorted(names)

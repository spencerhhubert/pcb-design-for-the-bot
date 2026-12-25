"""Write a circuit's board: footprints copied from the libraries and placed, the outline, zones, rule areas, text
and graphics, and the copper the router made. Everything a board script gives is in board millimeters, x to the right
and y down from the board's own origin (its top left corner); the writer shifts it onto KiCad's page. Reads KiCad's
footprint libraries."""
import json
import math
from pathlib import Path

from .sexpr import atom, child, children, getUuid, number, quote, setChild, write

PAGE_ORIGIN = (100.0, 60.0)

LAYER_TABLE = {
    2: '(0 "F.Cu" signal) (2 "B.Cu" signal)',
    4: '(0 "F.Cu" signal) (4 "In1.Cu" signal) (6 "In2.Cu" signal) (2 "B.Cu" signal)',
}
USER_LAYERS = '''(9 "F.Adhes" user "F.Adhesive") (11 "B.Adhes" user "B.Adhesive") (13 "F.Paste" user) (15 "B.Paste" user)
 (5 "F.SilkS" user "F.Silkscreen") (7 "B.SilkS" user "B.Silkscreen") (1 "F.Mask" user) (3 "B.Mask" user)
 (17 "Dwgs.User" user "User.Drawings") (19 "Cmts.User" user "User.Comments") (21 "Eco1.User" user "User.Eco1")
 (23 "Eco2.User" user "User.Eco2") (25 "Edge.Cuts" user) (27 "Margin" user) (31 "F.CrtYd" user "F.Courtyard")
 (29 "B.CrtYd" user "B.Courtyard") (35 "F.Fab" user) (33 "B.Fab" user)'''

# JLCPCB's standard 1.6 mm builds: 2 layers, and the 4-layer JLC04161H-7628 (0.21 mm prepreg, 1.065 mm core,
# 1 oz outer and 0.5 oz inner copper). A board whose inner layers carry its power asks for 1 oz inner copper
# (Board(inner_oz=1.0)): the order must say so too, the stackup here only records it.
STACKUPS = {
    2: '''(layer "F.Cu" (type "copper") (thickness 0.035))
 (layer "dielectric 1" (type "core") (thickness 1.51) (material "FR4") (epsilon_r 4.5) (loss_tangent 0.02))
 (layer "B.Cu" (type "copper") (thickness 0.035))''',
    4: '''(layer "F.Cu" (type "copper") (thickness 0.035))
 (layer "dielectric 1" (type "prepreg") (thickness 0.2104) (material "7628") (epsilon_r 4.4) (loss_tangent 0.02))
 (layer "In1.Cu" (type "copper") (thickness 0.0152))
 (layer "dielectric 2" (type "core") (thickness 1.065) (material "FR4") (epsilon_r 4.6) (loss_tangent 0.02))
 (layer "In2.Cu" (type "copper") (thickness 0.0152))
 (layer "dielectric 3" (type "prepreg") (thickness 0.2104) (material "7628") (epsilon_r 4.4) (loss_tangent 0.02))
 (layer "B.Cu" (type "copper") (thickness 0.035))''',
}

PLOT = '''(pcbplotparams (layerselection 0x00000000_00000000_55555555_5755f5ff) (plot_on_all_layers_selection 0x00000000_00000000_00000000_00000000)
 (disableapertmacros no) (usegerberextensions yes) (usegerberattributes yes) (usegerberadvancedattributes yes)
 (creategerberjobfile yes) (dashed_line_dash_ratio 12) (dashed_line_gap_ratio 3) (svgprecision 4) (plotframeref no)
 (mode 1) (useauxorigin no) (pdf_front_fp_property_popups yes) (pdf_back_fp_property_popups yes) (pdf_metadata yes)
 (pdf_single_document no) (dxfpolygonmode yes) (dxfimperialunits no) (dxfusepcbnewfont yes) (psnegative no)
 (psa4output no) (plot_black_and_white yes) (sketchpadsonfab no) (plotpadnumbers no) (hidednponfab no)
 (sketchdnponfab yes) (crossoutdnponfab yes) (subtractmaskfromsilk yes) (outputformat 1) (mirror no) (drillshape 0)
 (scaleselection 1) (outputdirectory "exports/"))'''


def rotate(x, y, angle):
    """KiCad's rotation of a footprint's point: counter-clockwise on a page whose y points down."""
    a = math.radians(angle)
    return x * math.cos(a) + y * math.sin(a), -x * math.sin(a) + y * math.cos(a)


def flipToBack(node):
    for item in node:
        if not isinstance(item, list):
            continue
        if item[0] in ('at', 'start', 'end', 'center', 'mid', 'xy') and len(item) >= 3:
            item[2] = number(-float(item[2]))
            if item[0] == 'at' and len(item) > 3:
                item[3] = number(-float(item[3]))
        elif item[0] in ('layer', 'layers'):
            for index, value in enumerate(item[1:], 1):
                name = atom(value)
                if name.startswith('F.'):
                    item[index] = quote('B.' + name[2:])
                elif name.startswith('B.'):
                    item[index] = quote('F.' + name[2:])
        elif item[0] == 'effects':
            justify = child(item, 'justify')
            if justify is None:
                item.append(['justify', 'mirror'])
            elif 'mirror' not in justify:
                justify.append('mirror')
        else:
            flipToBack(item)


def refresh(node, key, path=''):
    """Stable uuids for everything inside a placed footprint."""
    for index, item in enumerate(node):
        if isinstance(item, list):
            if item[0] in ('uuid', 'tstamp') and path:
                item[0], item[1] = 'uuid', quote(getUuid(f'{key}:{path}:{index}'))
            else:
                refresh(item, key, f'{path}.{index}')


def circlePoints(center, radius, count=48):
    return [(center[0] + radius * math.cos(i * 2 * math.pi / count), center[1] + radius * math.sin(i * 2 * math.pi / count))
            for i in range(count)]


class Board:
    def __init__(self, circuit, schematic, layers=4, thickness=1.6, finish='ENIG', mask='Black', silk='White',
                 references='fab', inner_oz=0.5):
        self.circuit, self.schematic = circuit, schematic
        self.inner_oz = inner_oz          # the inner layers' copper weight: 0.5 (JLCPCB's standard) or 1.0
        self.layers, self.thickness, self.finish, self.mask, self.silk = layers, thickness, finish, mask, silk
        self.references = references      # 'fab': references on the fab layers only; 'silk': as the footprints have them
        self.places = {}                  # ref -> (side, x, y, angle)
        self.outline_points = []          # (x, y, fillet radius)
        self.cutouts = []
        self.pads = []                    # every pad, board mm (after load())
        self.items = []                   # text of zones, rule areas, graphics, in the order given
        self.copper = []                  # segments and vias from the router
        self.fields = {}                  # ref -> extra footprint fields (e.g. rotation offsets)
        self.plain = set()                 # parts whose footprint's own silkscreen is left off (DRC then warns that they
                                           # differ from the library; footprints.derived() makes a copy that does not)
        self._footprints = {}
        self._count = 0

    # ---- what a board script gives -------------------------------------------------------------------------
    def place(self, ref, x, y, angle=0, side='F'):
        if ref not in self.circuit.parts:
            raise ValueError(f'{ref} is not in the circuit')
        self.places[ref] = (side, float(x), float(y), float(angle))

    def outline(self, points):
        """The board's edge: corners (x, y, fillet radius), clockwise."""
        self.outline_points = [(float(x), float(y), float(r)) for x, y, r in points]

    def placeAt(self, ref, offset):
        """A point given in a part's footprint (its own axes, as drawn in the library), on the board."""
        side, x, y, angle = self.places[ref]
        dx, dy = rotate(offset[0], -offset[1] if side == 'B' else offset[1], angle)
        return x + dx, y + dy

    def _key(self, kind):
        self._count += 1
        return quote(getUuid(f'{self.circuit.name}:{kind}:{self._count}'))

    def _xy(self, point):
        return f'{number(point[0] + PAGE_ORIGIN[0])} {number(point[1] + PAGE_ORIGIN[1])}'

    def _pts(self, points):
        return ' '.join(f'(xy {self._xy(p)})' for p in points)

    def zone(self, net, layers, points, name, priority=0, clearance=0.25, min_thickness=0.25, solid=False,
             thermal_gap=0.3, thermal_bridge=0.4, island_removal=0, holes=()):
        """A filled zone. SOLID joins pads without thermal relief (planes that carry current into power parts).
        HOLES: polygons cut out of it. A zone with no net ('') is copper that belongs to nothing: give it
        ISLAND_REMOVAL 1 so its fill is kept."""
        layers = [layers] if isinstance(layers, str) else list(layers)
        layer_text = (f'(layer {quote(layers[0])})' if len(layers) == 1
                      else '(layers ' + ' '.join(quote(layer) for layer in layers) + ')')
        connect = f'(connect_pads yes (clearance {clearance}))' if solid else f'(connect_pads (clearance {clearance}))'
        self.items.append(
            f'(zone (net {quote(net)}) {layer_text} (uuid {self._key("zone")}) (name {quote(name)}) (hatch edge 0.5) '
            f'(priority {priority}) {connect} (min_thickness {min_thickness}) (filled_areas_thickness no) '
            f'(fill yes (thermal_gap {thermal_gap}) (thermal_bridge_width {thermal_bridge}) '
            f'(island_removal_mode {island_removal})) (polygon (pts {self._pts(points)}))'
            + ''.join(f' (polygon (pts {self._pts(hole)}))' for hole in holes) + ')')

    def ruleArea(self, points, layers, refused, name):
        """A rule area that refuses the kinds of items in REFUSED (tracks, vias, pads, copperpour, footprints)."""
        rules = ' '.join(f'({kind} {"not_allowed" if kind in refused else "allowed"})'
                         for kind in ('tracks', 'vias', 'pads', 'copperpour', 'footprints'))
        self.items.append(
            f'(zone (net "") (layers {" ".join(quote(layer) for layer in layers)}) (uuid {self._key("area")}) '
            f'(name {quote(name)}) (hatch edge 0.5) (connect_pads (clearance 0)) (min_thickness 0.25) '
            f'(filled_areas_thickness no) (keepout {rules}) (fill (thermal_gap 0.5) (thermal_bridge_width 0.5)) '
            f'(polygon (pts {self._pts(points)})))')

    def text(self, text, x, y, layer, size=1.0, thickness=0.15, angle=0, justify=None, knockout=False):
        parts = [j for j in ((justify or '').split()) if j]
        if layer.startswith('B.'):
            parts.append('mirror')
        justify_text = f' (justify {" ".join(parts)})' if parts else ''
        knock = ' knockout' if knockout else ''
        self.items.append(
            f'(gr_text {quote(text)} (at {self._xy((x, y))} {number(angle)}) (layer {quote(layer)}{knock}) '
            f'(uuid {self._key("text")}) (effects (font (size {size} {size}) (thickness {thickness})){justify_text}))')

    def line(self, a, b, layer, width=0.15):
        self.items.append(f'(gr_line (start {self._xy(a)}) (end {self._xy(b)}) (stroke (width {width}) (type solid)) '
                          f'(layer {quote(layer)}) (uuid {self._key("line")}))')

    def rect(self, a, b, layer, width=0.15):
        self.items.append(f'(gr_rect (start {self._xy(a)}) (end {self._xy(b)}) (stroke (width {width}) (type solid)) '
                          f'(fill no) (layer {quote(layer)}) (uuid {self._key("rect")}))')

    def polygon(self, points, layer, width=0.0, fill=True, net=None):
        net_text = f' (net {quote(net)})' if net else ''
        self.items.append(f'(gr_poly (pts {self._pts(points)}) (stroke (width {width}) (type solid)) '
                          f'(fill {"yes" if fill else "no"}) (layer {quote(layer)}){net_text} (uuid {self._key("poly")}))')

    def cutout(self, points):
        """A closed cut inside the board (a slot or window), as corners."""
        self.cutouts.append([(float(x), float(y)) for x, y in points])

    def segment(self, net, layer, a, b, width):
        self.copper.append(f'(segment (start {self._xy(a)}) (end {self._xy(b)}) (width {number(width)}) '
                           f'(layer {quote(layer)}) (net {quote(net)}) (uuid {self._key("seg")}))')

    def via(self, net, point, size=0.6, drill=0.3, layers=('F.Cu', 'B.Cu')):
        self.copper.append(f'(via (at {self._xy(point)}) (size {number(size)}) (drill {number(drill)}) '
                           f'(layers {quote(layers[0])} {quote(layers[1])}) (net {quote(net)}) (uuid {self._key("via")}))')

    # ---- footprints ------------------------------------------------------------------------------------------
    def _unconnected(self, part, pad_number):
        pins = {p['number']: p for p in self.circuit.library.pins(part['lib_id'])}
        name = pins[pad_number]['name'] if pad_number in pins else ''
        middle = f'{name}-' if name and name != '~' else ''
        return f'unconnected-({part["ref"]}-{middle}Pad{pad_number})'

    def _footprint(self, part):
        side, x, y, angle = self.places[part['ref']]
        ref = part['ref']
        node = self.circuit.library.footprint(part['footprint'])
        node[0] = 'footprint'
        node[1] = quote(part['footprint'])
        node[:] = [item for item in node if not (isinstance(item, list) and item[0] in
                   ('version', 'generator', 'generator_version', 'embedded_fonts', 'tedit'))]
        if ref in self.plain:
            node[:] = [item for item in node if not (
                isinstance(item, list) and item[0] in ('fp_line', 'fp_rect', 'fp_circle', 'fp_arc', 'fp_poly')
                and child(item, 'layer') is not None and atom(child(item, 'layer')[1]).endswith('.SilkS'))]
        texts = [item for item in node if isinstance(item, list) and item[0] in ('property', 'fp_text')]
        text_angles = [float(child(item, 'at')[3]) if len(child(item, 'at')) > 3 else 0.0 for item in texts]
        if side == 'B':
            flipToBack(node)
            setChild(node, 'layer', [quote('B.Cu')])
        for item, text_angle in zip(texts, text_angles):
            at = child(item, 'at')
            at[3:] = [number((((180 - text_angle) if side == 'B' else text_angle) + angle) % 360)]
        node.insert(3, ['at', number(x + PAGE_ORIGIN[0]), number(y + PAGE_ORIGIN[1]), number(angle)])
        setChild(node, 'uuid', [quote(getUuid(f'{self.circuit.name}:fp:{ref}'))])
        setChild(node, 'path', [quote(self.schematic.path(ref))])
        setChild(node, 'sheetname', [quote(f'/{part["sheet"]}/')])
        setChild(node, 'sheetfile', [quote(self.schematic.sheetFile(part['sheet']))])
        attr = child(node, 'attr')
        if attr is None:
            attr = ['attr']
            node.append(attr)
        for flag, wanted in (('exclude_from_bom', not part['bom']), ('exclude_from_pos_files', not part['pos'] or not part['bom']),
                             ('dnp', part['dnp'])):
            if wanted and flag not in attr:
                attr.append(flag)
        letter = 'B' if side == 'B' else 'F'
        values = {'Reference': ref, 'Value': part['value'], 'Datasheet': part['datasheet']}
        for prop in children(node, 'property'):
            key = atom(prop[1])
            if key in values:
                prop[2] = quote(values.pop(key))
            if key == 'Value' or (key == 'Reference' and self.references == 'fab'):
                # the footprint's own ${REFERENCE} text on the fab layer names the part on the assembly drawing
                setChild(prop, 'layer', [quote(letter + '.Fab')])
                setChild(prop, 'hide', ['yes'])
        extra = [('LCSC', part['lcsc']), ('MPN', part['mpn']), ('Manufacturer', part['maker']),
                 ('Fitted', part['fitted']), ('Note', part['note'])] + list(values.items())
        extra += list(self.fields.get(ref, {}).items())
        for key, value in extra:
            if value:
                node.append(['property', quote(key), quote(value), ['at', '0', '0', '0'], ['unlocked', 'yes'],
                             ['layer', quote(letter + '.Fab')], ['hide', 'yes'],
                             ['uuid', quote(getUuid(f'{self.circuit.name}:prop:{ref}:{key}'))],
                             ['effects', ['font', ['size', '1', '1'], ['thickness', '0.15']]]])
        pads = []
        for pad in children(node, 'pad'):
            pad_number = atom(pad[1])
            at = child(pad, 'at')
            pad_angle = float(at[3]) if len(at) > 3 else 0.0
            at[:] = ['at', at[1], at[2], number(pad_angle + angle)]
            net = ''
            if pad_number:
                if pad_number not in part['nets']:
                    raise SystemExit(f'{ref}: footprint pad {pad_number} has no net in the circuit')
                net = part['nets'][pad_number] or self._unconnected(part, pad_number)
                setChild(pad, 'net', [quote(net)])
            dx, dy = rotate(float(at[1]), float(at[2]), angle)
            size = child(pad, 'size')
            drill = child(pad, 'drill')
            drill_sizes = [float(v) for v in drill[1:] if not isinstance(v, list) and v != 'oval'] if drill else []
            ratio = child(pad, 'roundrect_rratio')
            pads.append(dict(ref=ref, pad=pad_number, net=net if not net.startswith('unconnected-') else '',
                             x=round(x + dx, 4), y=round(y + dy, 4), w=float(size[1]), h=float(size[2]),
                             angle=(pad_angle + angle) % 360, kind=pad[2], shape=pad[3],
                             layers=[atom(v) for v in child(pad, 'layers')[1:]],
                             drill=max(drill_sizes or [0]), drill_w=(drill_sizes or [0])[0],
                             drill_h=(drill_sizes or [0])[-1], side=side,
                             rratio=float(ratio[1]) if ratio else 0.25))
        refresh(node, f'{self.circuit.name}:{ref}')
        return write(node, 1), pads

    def load(self):
        """Read every placed part's footprint and work out where its pads are."""
        self.pads = []
        self._footprints = {}
        missing = [ref for ref, part in self.circuit.parts.items() if part['on_board'] and ref not in self.places]
        if missing:
            raise SystemExit(f'not placed: {", ".join(missing)}')
        for ref, part in self.circuit.parts.items():
            if not part['on_board']:
                continue
            text, pads = self._footprint(part)
            self._footprints[ref] = text
            self.pads += pads
        return self.pads

    def pad(self, name):
        """A pad by 'REF.PAD' ('REF.PAD#2' for the second pad of that number)."""
        ref, _, rest = name.partition('.')
        pad_number, _, nth = rest.partition('#')
        found = [p for p in self.pads if p['ref'] == ref and p['pad'] == pad_number]
        if not found:
            raise KeyError(name)
        return found[int(nth) - 1 if nth else 0]

    # ---- writing ---------------------------------------------------------------------------------------------
    def _outline(self):
        points, count, text = self.outline_points, len(self.outline_points), []
        corners = []
        for index, (x, y, r) in enumerate(points):
            px, py, _ = points[index - 1]
            nx, ny, _ = points[(index + 1) % count]
            a = ((px - x) / math.hypot(px - x, py - y), (py - y) / math.hypot(px - x, py - y))
            b = ((nx - x) / math.hypot(nx - x, ny - y), (ny - y) / math.hypot(nx - x, ny - y))
            if r <= 0:
                corners.append(((x, y), None, (x, y)))
                continue
            half = math.acos(max(-1.0, min(1.0, a[0] * b[0] + a[1] * b[1]))) / 2
            reach = r / math.tan(half)
            start, end = (x + a[0] * reach, y + a[1] * reach), (x + b[0] * reach, y + b[1] * reach)
            bis = (a[0] + b[0], a[1] + b[1])
            norm = math.hypot(*bis)
            center = (x + bis[0] / norm * r / math.sin(half), y + bis[1] / norm * r / math.sin(half))
            d = math.hypot(x - center[0], y - center[1])
            mid = (center[0] + (x - center[0]) / d * r, center[1] + (y - center[1]) / d * r)
            corners.append((start, mid, end))
        for index, (start, mid, end) in enumerate(corners):
            nxt = corners[(index + 1) % count][0]
            if mid is not None:
                text.append(f'(gr_arc (start {self._xy(start)}) (mid {self._xy(mid)}) (end {self._xy(end)}) '
                            f'(stroke (width 0.1) (type solid)) (layer "Edge.Cuts") (uuid {self._key("arc")}))')
            text.append(f'(gr_line (start {self._xy(end)}) (end {self._xy(nxt)}) (stroke (width 0.1) (type solid)) '
                        f'(layer "Edge.Cuts") (uuid {self._key("edge")}))')
        for cut in self.cutouts:
            text.append(f'(gr_poly (pts {self._pts(cut)}) (stroke (width 0.1) (type solid)) (fill no) '
                        f'(layer "Edge.Cuts") (uuid {self._key("cut")}))')
        return text

    def write(self):
        c = self.circuit
        folder = c.library.folder
        setup = (f'(setup (stackup (layer "F.SilkS" (type "Top Silk Screen") (color {quote(self.silk)})) '
                 f'(layer "F.Paste" (type "Top Solder Paste")) '
                 f'(layer "F.Mask" (type "Top Solder Mask") (color {quote(self.mask)}) (thickness 0.01)) '
                 f'{STACKUPS[self.layers].replace("(thickness 0.0152)", "(thickness 0.035)") if self.inner_oz >= 1.0 else STACKUPS[self.layers]} '
                 f'(layer "B.Mask" (type "Bottom Solder Mask") (color {quote(self.mask)}) (thickness 0.01)) '
                 f'(layer "B.Paste" (type "Bottom Solder Paste")) '
                 f'(layer "B.SilkS" (type "Bottom Silk Screen") (color {quote(self.silk)})) '
                 f'(copper_finish {quote(self.finish)}) (dielectric_constraints no)) '
                 f'(pad_to_mask_clearance 0) (allow_soldermask_bridges_in_footprints no) '
                 f'(tenting (front yes) (back yes)) {PLOT})')
        text = ['(kicad_pcb (version 20260206) (generator "boardgen") (generator_version "10.0")',
                f'(general (thickness {self.thickness}) (legacy_teardrops no)) (paper "A4")',
                f'(title_block (title {quote(c.title)}) (date {quote(c.date)}) (rev {quote(c.rev)}) '
                f'(company {quote(c.company)}))',
                f'(layers {LAYER_TABLE[self.layers]} {USER_LAYERS})', setup]
        text += [self._footprints[ref] for ref in c.parts if ref in self._footprints]
        text += self._outline()
        text += self.items
        text += self.copper
        (folder / (c.name + '.kicad_pcb')).write_text('\n'.join(text) + '\n)\n')
        exports = folder / 'exports'
        exports.mkdir(exist_ok=True)
        (exports / 'pads.json').write_text(json.dumps(self.pads, indent=0) + '\n')
        print(f'board: {len(self._footprints)} footprints, {len(self.pads)} pads, {len(self.copper)} tracks and vias')

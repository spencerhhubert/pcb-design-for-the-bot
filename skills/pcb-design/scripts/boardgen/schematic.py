"""Write a circuit's schematic: a root sheet with one sub-sheet per Circuit.sheet(), each drawn as titled groups of
parts. Every pin gets a short wire to a power symbol or a global label naming its net, so the nets are exactly the
circuit's and each sheet reads on its own. Parts are laid out by a shelf packer in the order they were added: the
order of add() calls is the order on the page. Reads KiCad's symbol libraries."""
import math
from pathlib import Path

from .circuit import POWER_SYMBOLS
from .libs import pinPoint, step
from .sexpr import getUuid, number, quote, write

GRID = 1.27
STUB = 2.54
CHAR = 1.05            # width of one label character at 1.27 mm text
PAPERS = [('A4', 297, 210), ('A3', 420, 297), ('A2', 594, 420), ('A1', 841, 594), ('A0', 1189, 841)]
MARGIN = dict(left=15.0, top=15.0, right=15.0, bottom=42.0)
PAD = 5.08             # room round a part's cell
HEADER = 5.08          # the line above a part with its reference and value


def snap(value):
    return round(round(value / GRID) * GRID, 4)


def font(size=1.27, justify=None, bold=False):
    thick = f' (thickness {size * 0.2:g}) (bold yes)' if bold else ''
    return f'(effects (font (size {size} {size}){thick}){f" (justify {justify})" if justify else ""})'


def prop(name, value, xy, hide=False, angle=0, justify=None):
    hidden = ' (hide yes)' if hide else ''
    return (f'(property {quote(name)} {quote(value)} (at {number(xy[0])} {number(xy[1])} {angle}){hidden} '
            f'{font(justify=justify)})')


def wire(a, b, key):
    return (f'(wire (pts (xy {number(a[0])} {number(a[1])}) (xy {number(b[0])} {number(b[1])})) '
            f'(stroke (width 0) (type default)) (uuid {quote(getUuid("wire:" + key))}))')


def globalLabel(net, xy, direction, key):
    angle = int(direction) % 360
    justify = {0: 'left', 90: 'left', 180: 'right', 270: 'right'}[angle]
    return (f'(global_label {quote(net)} (shape passive) (at {number(xy[0])} {number(xy[1])} {angle}) '
            f'(effects (font (size 1.27 1.27)) (justify {justify})) (uuid {quote(getUuid("label:" + key))}))')


class Cell:
    """One part as it will be drawn: its symbol's angle, and the box it and its labels need, relative to the
    symbol's origin (sheet axes: y down)."""

    def __init__(self, circuit, part):
        self.part = part
        library = circuit.library
        self.pins = [p for p in library.pins(part['lib_id'], part['unit'])]
        ends = [(p['x'], p['y']) for p in self.pins]
        vertical_pair = (len(ends) == 2 and abs(ends[0][0] - ends[1][0]) < 0.01)
        self.angle = 90 if vertical_pair else 0
        x0 = y0 = 1e9
        x1 = y1 = -1e9
        self.labels = []
        for pin in self.pins:
            net = part['nets'].get(pin['number'], '')
            point, outward = pinPoint((0.0, 0.0), self.angle, '', pin)
            inner = step(point, outward + 180, pin['length'])
            reach = STUB + ((len(net) * CHAR + 4.0) if net and net not in POWER_SYMBOLS else 5.0 if net else 0.0)
            tip = step(point, outward, reach)
            for x, y in (point, inner, tip):
                x0, x1, y0, y1 = min(x0, x), max(x1, x), min(y0, y), max(y1, y)
        if not self.pins:
            x0, x1, y0, y1 = -5.08, 5.08, -5.08, 5.08
        # a body drawn between pins on two sides is at least a pin pitch wider than its pins on the other axis
        self.box = (x0 - 2.54, y0 - 2.54, x1 + 2.54, y1 + 2.54)
        text = len(part['ref']) + len(part['value']) + 3
        self.width = max(self.box[2] - self.box[0], text * CHAR * 1.1) + PAD
        self.height = self.box[3] - self.box[1] + HEADER + PAD


def packGroup(cells, width):
    """Shelf-pack cells into rows no wider than WIDTH: [(cell, x, y)] relative to the group's corner, and the
    group's size."""
    placed, x, y, row_h, max_w = [], 0.0, 0.0, 0.0, 0.0
    for cell in cells:
        if x > 0 and x + cell.width > width:
            x, y, row_h = 0.0, y + row_h, 0.0
        placed.append((cell, x, y))
        x += cell.width
        row_h = max(row_h, cell.height)
        max_w = max(max_w, x)
    return placed, max_w, y + row_h


def wrapText(text, width):
    lines = []
    for paragraph in text.split('\n'):
        line = ''
        for word in paragraph.split():
            if line and (len(line) + 1 + len(word)) * CHAR > width:
                lines.append(line)
                line = word
            else:
                line = (line + ' ' + word).strip()
        lines.append(line)
    return lines


class Schematic:
    def __init__(self, circuit):
        self.circuit = circuit
        self.root_uuid = getUuid(f'{circuit.name}:root')
        self.used = set()

    def sheetUuid(self, title):
        return getUuid(f'{self.circuit.name}:sheet:{title}')

    def sheetFile(self, title):
        slug = ''.join(c if c.isalnum() else '-' for c in title.lower()).strip('-')
        while '--' in slug:
            slug = slug.replace('--', '-')
        return f'{self.circuit.name}-{slug}.kicad_sch'

    def symbolUuid(self, ref):
        return getUuid(f'{self.circuit.name}:sym:{ref}')

    def path(self, ref):
        """The part's place in the hierarchy, as its footprint names it."""
        part = self.circuit.parts[ref]
        return f'/{self.sheetUuid(part["sheet"])}/{self.symbolUuid(ref)}'

    def instance(self, lib_id, ref, value, xy, angle, sheet_title, pins, extra, part=None, texts=None):
        in_bom = 'yes' if (part is None or part['bom']) else 'no'
        on_board = 'yes' if (part is None or part['on_board']) else 'no'
        dnp = 'yes' if (part is not None and part['dnp']) else 'no'
        unit = part['unit'] if part else 1
        hidden = ref.startswith('#')
        (rx, ry, rj), (vx, vy, vj) = texts or ((xy[0], xy[1] - 3.81, None), (xy[0], xy[1] + 3.81, None))
        lines = [f'(symbol (lib_id {quote(lib_id)}) (at {number(xy[0])} {number(xy[1])} {angle}) (unit {unit})',
                 f'(exclude_from_sim no) (in_bom {in_bom}) (on_board {on_board}) (dnp {dnp}) '
                 f'(uuid {quote(self.symbolUuid(ref) if part else getUuid(f"{self.circuit.name}:{sheet_title}:{ref}"))})',
                 prop('Reference', ref, (rx, ry), hide=hidden, justify=rj),
                 prop('Value', value, (vx, vy), hide=hidden, justify=vj)]
        for name, text in extra:
            if text:
                lines.append(prop(name, text, xy, hide=True))
        for pin in pins:
            lines.append(f'(pin {quote(pin)} (uuid {quote(getUuid(f"{self.circuit.name}:pin:{sheet_title}:{ref}:{pin}"))}))')
        lines.append(f'(instances (project {quote(self.circuit.name)} '
                     f'(path {quote("/" + self.root_uuid + "/" + self.sheetUuid(sheet_title))} '
                     f'(reference {quote(ref)}) (unit {unit}))))')
        return '\n'.join(lines) + ')'

    def drawSheet(self, title, groups, page):
        circuit = self.circuit
        for paper, page_w, page_h in PAPERS:
            usable = page_w - MARGIN['left'] - MARGIN['right']
            layout, y = [], MARGIN['top']
            for group in groups:
                cells = [Cell(circuit, circuit.parts[ref]) for ref in group['refs']]
                note = wrapText(group['note'], usable - 10) if group['note'] else []
                top = 8.0 + 2.2 * len(note) + 2.0
                placed, w, h = packGroup(cells, usable - 6)
                layout.append((group, note, y, top, placed, max(w + 6, len(group['title']) * 2.0 + 10), h))
                y += top + h + 6.0
            if y <= page_h - MARGIN['bottom']:
                break
        else:
            raise SystemExit(f'sheet {title} does not fit on A0')
        body, power_count, ends = [], 0, {}
        for index, (group, note, gy, top, placed, gw, gh) in enumerate(layout):
            gx = MARGIN['left']
            key = f'{title}:{index}'
            body.append(f'(rectangle (start {number(gx)} {number(gy)}) (end {number(gx + gw)} {number(gy + top + gh)}) '
                        f'(stroke (width 0.254) (type dash)) (fill (type none)) (uuid {quote(getUuid("box:" + key))}))')
            body.append(f'(text {quote(group["title"])} (exclude_from_sim no) (at {number(gx + 2.54)} {number(gy + 5.08)} 0) '
                        f'{font(2.032, "left bottom", bold=True)} (uuid {quote(getUuid("title:" + key))}))')
            for line_index, line in enumerate(note):
                body.append(f'(text {quote(line)} (exclude_from_sim no) (at {number(gx + 2.54)} '
                            f'{number(gy + 8.4 + 2.2 * line_index)} 0) {font(1.27, "left bottom")} '
                            f'(uuid {quote(getUuid(f"note:{key}:{line_index}"))}))')
            for cell, cx, cy in placed:
                part = cell.part
                ref = part['ref']
                ox = snap(gx + 3 + cx + PAD / 2 - cell.box[0])
                oy = snap(gy + top + cy + HEADER + PAD / 2 - cell.box[1])
                left = ox + cell.box[0] + 2.54
                header_y = oy + cell.box[1] - 1.0
                texts = ((left, header_y, 'left'), (left + (len(ref) + 2) * CHAR * 1.15, header_y, 'left'))
                extra = [('Footprint', part['footprint']), ('Datasheet', part['datasheet']), ('LCSC', part['lcsc']),
                         ('MPN', part['mpn']), ('Manufacturer', part['maker']), ('Fitted', part['fitted']),
                         ('Note', part['note'])]
                self.used.add(part['lib_id'])
                body.append(self.instance(part['lib_id'], ref, part['value'], (ox, oy), cell.angle, title,
                                          sorted({p['number'] for p in circuit.library.pins(part['lib_id'])}),
                                          extra, part=part, texts=texts))
                seen = set()
                for pin in cell.pins:
                    pad = pin['number']
                    net = part['nets'].get(pad, '')
                    point, outward = pinPoint((ox, oy), cell.angle, '', pin)
                    pin_key = f'{title}:{ref}:{pad}:{len(seen)}'
                    seen.add(pin_key)
                    if not net:
                        if (ref, pad) in circuit.no_connect or pin['kind'] == 'no_connect':
                            body.append(f'(no_connect (at {number(point[0])} {number(point[1])}) '
                                        f'(uuid {quote(getUuid("nc:" + pin_key))}))')
                        elif pad not in part['nets']:
                            raise SystemExit(f'{ref}: symbol pin {pad} ({pin["name"]}) has no net; map it or set None')
                        continue
                    end = step(point, outward, STUB)
                    stacked = net in ends.get(point, ())      # pins drawn on top of each other share one wire
                    for xy in (point, end):
                        ends.setdefault(xy, set()).add(net)
                    if stacked:
                        continue
                    body.append(wire(point, end, pin_key))
                    if net in POWER_SYMBOLS:
                        power_count += 1
                        rotation = int((outward - (270 if net == 'GND' else 90)) % 360)
                        self.used.add(POWER_SYMBOLS[net])
                        body.append(self.instance(POWER_SYMBOLS[net], f'#PWR{page:02d}{power_count:03d}', net, end,
                                                  rotation, title, ['1'], []))
                    else:
                        body.append(globalLabel(net, end, outward, pin_key))
                missing = set(part['nets']) - {p['number'] for p in circuit.library.pins(part['lib_id'])}
                if missing:
                    raise SystemExit(f'{ref}: pads {sorted(missing)} are not pins of {part["lib_id"]}')
        clashes = [(xy, nets) for xy, nets in ends.items() if len(nets) > 1]
        if clashes:
            raise SystemExit(f'sheet {title}: two nets meet on the page: {clashes[:5]}')
        return paper, body

    def flags(self, title, nets, y, first=0):
        """A PWR_FLAG on each net in NETS, in a row, so ERC knows the net is driven. FIRST: the number of the
        first flag (flags are numbered through the whole schematic)."""
        body = []
        for index, net in enumerate(nets, first):
            x = snap(MARGIN['left'] + 10 + 30 * (index - first))
            self.used.add('power:PWR_FLAG')
            body.append(self.instance('power:PWR_FLAG', f'#FLG{index:03d}', 'PWR_FLAG', (x, y), 0, title,
                                      ['1'], []))
            end = (x, snap(y + STUB))
            body.append(wire((x, y), end, f'flag:{title}:{index}'))
            if net in POWER_SYMBOLS:
                self.used.add(POWER_SYMBOLS[net])
                body.append(self.instance(POWER_SYMBOLS[net], f'#PWR00{index:03d}', net, end,
                                          0 if net == 'GND' else 180, title, ['1'], []))
            else:
                body.append(globalLabel(net, end, 270, f'flag:{title}:{index}'))
        return body

    def header(self, uuid, paper, title, page):
        c = self.circuit
        return [f'(kicad_sch (version 20260306) (generator "boardgen") (generator_version "10.0")',
                f'(uuid {quote(uuid)}) (paper {quote(paper)})',
                f'(title_block (title {quote(c.title + ": " + title if title else c.title)}) (date {quote(c.date)}) '
                f'(rev {quote(c.rev)}) (company {quote(c.company)}) '
                f'(comment 1 "Generated from the board\'s circuit script: change that, then regenerate"))']

    def write(self, flag_nets=()):
        """Write the root sheet, the sub-sheets, the project's symbol library and its library tables."""
        circuit = self.circuit
        folder = circuit.library.folder
        folder.mkdir(parents=True, exist_ok=True)
        pages = []
        flagged = []
        for page, (title, groups) in enumerate(circuit.sheets.items(), 2):
            self.used = set()
            paper, body = self.drawSheet(title, groups, page)
            # each flag on the first sheet that has pins on its net: ERC counts a flag alone on a sheet as a pin
            # that goes nowhere
            here = {net for group in groups for ref in group['refs'] for net in circuit.parts[ref]['nets'].values()}
            mine = [net for net in flag_nets if net in here and net not in flagged]
            if mine:
                page_h = dict((name, h) for name, _, h in PAPERS)[paper]
                body += self.flags(title, mine, snap(page_h - 30.0), len(flagged))
                flagged += mine
            lib = ['(lib_symbols'] + [write(circuit.library.symbol(lib_id), 1) for lib_id in sorted(self.used)] + [')']
            text = self.header(getUuid(f'{circuit.name}:file:{title}'), paper, title, page) + lib + body
            text.append('(embedded_fonts no))')
            (folder / self.sheetFile(title)).write_text('\n'.join(text) + '\n')
            pages.append((title, page))
        root = self.header(self.root_uuid, 'A4', '', 1) + ['(lib_symbols)']
        for index, (title, page) in enumerate(pages):
            x, y = 30.48, snap(30.48 + 17.78 * index)
            root.append(
                f'(sheet (at {number(x)} {number(y)}) (size 60.96 10.16) (exclude_from_sim no) (in_bom yes) '
                f'(on_board yes) (dnp no) (stroke (width 0.1524) (type solid)) (fill (color 0 0 0 0.0000)) '
                f'(uuid {quote(self.sheetUuid(title))}) '
                f'(property "Sheetname" {quote(title)} (at {number(x)} {number(y - 0.7)} 0) '
                f'{font(1.27, "left bottom")}) '
                f'(property "Sheetfile" {quote(self.sheetFile(title))} (at {number(x)} {number(y + 10.9)} 0) '
                f'{font(1.27, "left top")}) '
                f'(instances (project {quote(circuit.name)} (path {quote("/" + self.root_uuid)} (page {quote(page)})))))')
        root.append('(sheet_instances (path "/" (page "1")))')
        root.append('(embedded_fonts no))')
        (folder / (circuit.name + '.kicad_sch')).write_text('\n'.join(root) + '\n')
        used = {part['lib_id'] for part in circuit.parts.values()}
        (folder / (circuit.library.name + '.kicad_sym')).write_text(circuit.library.symbolLibraryText(used))
        sym, fp = circuit.library.tables()
        (folder / 'sym-lib-table').write_text(sym)
        (folder / 'fp-lib-table').write_text(fp)
        stale = {self.sheetFile(title) for title in circuit.sheets} | {circuit.name + '.kicad_sch'}
        for path in folder.glob(circuit.name + '*.kicad_sch'):
            if path.name not in stale:
                path.unlink()
        print(f'schematic: {len(circuit.parts)} parts on {len(pages)} sheets')

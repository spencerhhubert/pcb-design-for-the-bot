"""KiCad's symbol and footprint libraries, and the symbols and footprints a project adds to them.

A symbol or footprint is named 'Library:Name'. A library named as the project's own (Circuit.library) comes from the
project: its symbols are box symbols described in Python (boxSymbol), its footprints are the .kicad_mod files in the
project's .pretty folder. Every other library is KiCad's, read from KiCad's installation (kicad.py finds it)."""
import copy
import difflib
import math
from pathlib import Path

from .kicad import KICAD_FOOTPRINTS, KICAD_SYMBOLS
from .sexpr import atom, child, children, parse, quote

PIN_PITCH = 2.54
_symbol_files = {}
_footprint_text = {}


def _kicadLibrary(name):
    if name not in _symbol_files:
        node = parse((KICAD_SYMBOLS / (name + '.kicad_sym')).read_text())
        _symbol_files[name] = {atom(item[1]): item for item in children(node, 'symbol')}
    return _symbol_files[name]


def _missing(kind, wanted, names):
    near = difflib.get_close_matches(wanted.split(':', 1)[-1], names, 5, 0.4)
    raise SystemExit(f'no {kind} {wanted}' + (f'; nearest: {", ".join(near)}' if near else ''))


def _flatten(symbols, name):
    """A library symbol with its parent's graphics and pins folded in (KiCad's 'extends')."""
    node = copy.deepcopy(symbols[name])
    parent = child(node, 'extends')
    if parent is None:
        return node
    base = _flatten(symbols, atom(parent[1]))
    base_name = atom(base[1])
    base[1] = quote(name)
    for unit in children(base, 'symbol'):
        unit[1] = quote(atom(unit[1]).replace(base_name, name, 1))
    own = {atom(item[1]): item for item in children(node, 'property')}
    for index, item in enumerate(base):
        if isinstance(item, list) and item[0] == 'property' and atom(item[1]) in own:
            base[index] = own.pop(atom(item[1]))
    position = max(i for i, item in enumerate(base) if isinstance(item, list) and item[0] == 'property')
    for item in own.values():
        position += 1
        base.insert(position, item)
    return base


def _pinText(kind, number, name, x, y, angle):
    return (f'(pin {kind} line (at {x:g} {y:g} {angle}) (length {PIN_PITCH}) '
            f'(name {quote(name)} (effects (font (size 1.016 1.016)))) '
            f'(number {quote(number)} (effects (font (size 1.016 1.016)))))')


def boxSymbol(name, pins, reference='U', description=''):
    """A box symbol: PINS is a list of (number, name, kind, side) with side 'L' or 'R', drawn top to bottom in the
    order given. A name of '' leaves a gap. The box is as wide as its longest names need."""
    left = [p for p in pins if p[3] == 'L']
    right = [p for p in pins if p[3] == 'R']
    rows = max(len(left), len(right), 1)
    longest_left = max([len(p[1]) for p in left] or [0])
    longest_right = max([len(p[1]) for p in right] or [0])
    half_w = PIN_PITCH * max(2, math.ceil(((longest_left + longest_right) * 0.95 + 3) / PIN_PITCH / 2))
    top = PIN_PITCH * (rows - 1) / 2 + PIN_PITCH
    top = PIN_PITCH * math.ceil(top / PIN_PITCH)
    texts = []
    for side, group in (('L', left), ('R', right)):
        for index, (number, pin_name, kind, _) in enumerate(group):
            if not pin_name and not number:
                continue
            y = top - PIN_PITCH * (index + 1)
            x = -(half_w + PIN_PITCH) if side == 'L' else half_w + PIN_PITCH
            texts.append(_pinText(kind, number, pin_name, x, y, 0 if side == 'L' else 180))
    bottom = top - PIN_PITCH * (rows + 1)
    props = ' '.join([
        f'(property "Reference" {quote(reference)} (at {-half_w:g} {top + 1.27:g} 0) '
        f'(effects (font (size 1.27 1.27)) (justify left)))',
        f'(property "Value" {quote(name)} (at {-half_w:g} {bottom - 1.27:g} 0) '
        f'(effects (font (size 1.27 1.27)) (justify left)))',
        '(property "Footprint" "" (at 0 0 0) (hide yes) (effects (font (size 1.27 1.27))))',
        '(property "Datasheet" "" (at 0 0 0) (hide yes) (effects (font (size 1.27 1.27))))',
        f'(property "Description" {quote(description)} (at 0 0 0) (hide yes) (effects (font (size 1.27 1.27))))'])
    return parse(
        f'(symbol {quote(name)} (pin_names (offset 1.016)) (exclude_from_sim no) (in_bom yes) (on_board yes) {props} '
        f'(symbol {quote(name + "_0_1")} (rectangle (start {-half_w:g} {top:g}) (end {half_w:g} {bottom:g}) '
        f'(stroke (width 0.254) (type default)) (fill (type background)))) '
        f'(symbol {quote(name + "_1_1")} {" ".join(texts)}))')


class Library:
    """One project's view of the libraries: KiCad's, plus its own symbols (NAME:...) and footprints (NAME.pretty)."""

    def __init__(self, name, folder):
        if (KICAD_SYMBOLS / (name + '.kicad_sym')).exists() or (KICAD_FOOTPRINTS / (name + '.pretty')).exists():
            raise SystemExit(f'KiCad has a library called {name}, which the project\'s own would hide: give the '
                             f'project\'s library another name')
        self.name = name
        self.folder = Path(folder)
        self.symbols = {}
        self._flat = {}

    def addSymbol(self, name, pins, reference='U', description=''):
        self.symbols[name] = boxSymbol(name, pins, reference, description)
        return f'{self.name}:{name}'

    def symbol(self, lib_id):
        if lib_id not in self._flat:
            library, name = lib_id.split(':', 1)
            if library == self.name:
                node = copy.deepcopy(self.symbols[name])
            else:
                if not (KICAD_SYMBOLS / (library + '.kicad_sym')).exists():
                    _missing('symbol library', library, [p.stem for p in KICAD_SYMBOLS.glob('*.kicad_sym')])
                if name not in _kicadLibrary(library):
                    _missing('symbol', lib_id, list(_kicadLibrary(library)))
                node = _flatten(_kicadLibrary(library), name)
            node[1] = quote(lib_id)
            self._flat[lib_id] = node
        return copy.deepcopy(self._flat[lib_id])

    def pins(self, lib_id, unit=None):
        """Every pin of a symbol: number, name, electrical kind, position and the angle pointing into the body.
        Pins of the units a part is not placed as are left out when UNIT is given (unit 0 is shared)."""
        found = []
        for body in children(self.symbol(lib_id), 'symbol'):
            unit_number = int(atom(body[1]).rsplit('_', 2)[-2])
            if unit is not None and unit_number not in (0, unit):
                continue
            for pin in children(body, 'pin'):
                at = child(pin, 'at')
                hidden = child(pin, 'hide') is not None and 'yes' in child(pin, 'hide')
                found.append(dict(number=atom(child(pin, 'number')[1]), name=atom(child(pin, 'name')[1]),
                                  kind=pin[1], x=float(at[1]), y=float(at[2]), angle=float(at[3]),
                                  unit=unit_number, hidden=hidden,
                                  length=float(child(pin, 'length')[1])))
        return found

    def units(self, lib_id):
        return sorted({int(atom(body[1]).rsplit('_', 2)[-2]) for body in children(self.symbol(lib_id), 'symbol')
                       if children(body, 'pin')} - {0}) or [1]

    def footprintPath(self, footprint):
        library, name = footprint.split(':', 1)
        folder = self.folder if library == self.name else KICAD_FOOTPRINTS
        return folder / (library + '.pretty') / (name + '.kicad_mod')

    def footprint(self, footprint):
        path = self.footprintPath(footprint)
        if not path.exists():
            _missing('footprint', footprint, [p.stem for p in path.parent.glob('*.kicad_mod')])
        if path not in _footprint_text:
            _footprint_text[path] = path.read_text()
        return parse(_footprint_text[path])

    def symbolLibraryText(self, used):
        """The project's own symbol library file, with the symbols in USED (lib ids)."""
        lines = ['(kicad_symbol_lib (version 20251024) (generator "boardgen") (generator_version "10.0")']
        from .sexpr import write
        for lib_id in sorted(i for i in used if i.startswith(self.name + ':')):
            node = self.symbol(lib_id)
            node[1] = quote(lib_id.split(':', 1)[1])
            lines.append(write(node, 1))
        return '\n'.join(lines) + '\n)\n'

    def tables(self):
        """(sym-lib-table, fp-lib-table) naming the project's own libraries."""
        sym = ('(sym_lib_table (version 7)\n  (lib (name "%s") (type "KiCad") (uri "${KIPRJMOD}/%s.kicad_sym") '
               '(options "") (descr "Project symbols")))\n' % (self.name, self.name))
        fp = ('(fp_lib_table (version 7)\n  (lib (name "%s") (type "KiCad") (uri "${KIPRJMOD}/%s.pretty") '
              '(options "") (descr "Project footprints")))\n' % (self.name, self.name))
        return sym, fp


def pinPoint(symbol_xy, angle, mirror, pin):
    """Where a pin's end is on the sheet, and the direction pointing away from the body (degrees, y up)."""
    x, y, toward_body = pin['x'], pin['y'], pin['angle']
    if mirror == 'y':
        x, toward_body = -x, 180 - toward_body
    rad = math.radians(angle)
    rx = x * math.cos(rad) - y * math.sin(rad)
    ry = x * math.sin(rad) + y * math.cos(rad)
    return (round(symbol_xy[0] + rx, 4), round(symbol_xy[1] - ry, 4)), (toward_body + angle + 180) % 360


def step(point, direction, distance):
    rad = math.radians(direction)
    return (round(point[0] + distance * math.cos(rad), 4), round(point[1] - distance * math.sin(rad), 4))

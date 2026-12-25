"""A board's circuit: every part and the net on each of its pads, grouped into the sheets and titled groups the
schematic is drawn in. Boards describe themselves by calling add() and passive(); the schematic and board writers
read the result."""
import re

from .libs import Library
from .passives import FOOTPRINTS, PASSIVES

POWER_SYMBOLS = {'GND': 'power:GND', '+5V': 'power:+5V', '+3V3': 'power:+3V3', '+24V': 'power:+24V'}


class Circuit:
    def __init__(self, name, title, rev, date, folder, library, company=''):
        self.name = name                    # the KiCad project's name: NAME.kicad_pro, .kicad_sch, .kicad_pcb
        self.title, self.rev, self.date, self.company = title, rev, date, company
        self.library = Library(library, folder)
        self.parts = {}
        self.sheets = {}                    # sheet title -> list of groups: dict(title, note, refs)
        self._group = None
        self.no_connect = set()             # (ref, pad) left open on purpose

    def sheet(self, title):
        self.sheets.setdefault(title, [])
        self._sheet = title
        self._group = None
        return self

    def group(self, title, note=''):
        self._group = dict(title=title, note=note, refs=[])
        self.sheets[self._sheet].append(self._group)
        return self

    def symbol(self, name, pins, reference='U', description=''):
        return self.library.addSymbol(name, pins, reference, description)

    def add(self, ref, lib_id, value, nets, footprint='', lcsc='', mpn='', maker='', datasheet='', height=None,
            note='', bom=True, on_board=True, dnp=False, fitted='', unit=1, pos=True):
        """One part. NETS maps each pad number to its net; a pad mapped to None is left open on purpose (a no-connect
        flag on the schematic). BOM False keeps it out of the bill of materials and the placement file (test pads,
        holes); DNP marks a footprint that is on the board but not fitted by the assembler; FITTED says who fits a
        DNP part and how."""
        if ref in self.parts:
            raise ValueError(f'{ref} is defined twice')
        if self._group is None:
            raise ValueError(f'{ref}: no group is open')
        clean = {}
        for pad, net in nets.items():
            if net is None:
                self.no_connect.add((ref, str(pad)))
            clean[str(pad)] = net or ''
        self.parts[ref] = dict(ref=ref, lib_id=lib_id, value=value, nets=clean, footprint=footprint, lcsc=lcsc,
                               mpn=mpn, maker=maker, datasheet=datasheet, height=height, note=note, bom=bom,
                               on_board=on_board, dnp=dnp, fitted=fitted, unit=unit, pos=pos,
                               sheet=self._sheet)
        self._group['refs'].append(ref)
        return self.parts[ref]

    def passive(self, ref, value, net1, net2, size='0603', note=''):
        """A resistor or capacitor from the table of stocked parts (passives.py): VALUE is its key there."""
        kind = re.match(r'[A-Z]+', ref).group(0)
        if kind not in ('R', 'C'):
            raise ValueError(f'{ref}: passive() makes resistors and capacitors')
        lcsc, mpn, maker = PASSIVES[(kind, value, size)]
        polarized = kind == 'C' and size.startswith('CP')
        lib_id = 'Device:R' if kind == 'R' else ('Device:C_Polarized' if polarized else 'Device:C')
        return self.add(ref, lib_id, value, {1: net1, 2: net2}, FOOTPRINTS[(kind, size)], lcsc, mpn, maker,
                        note=note)

    def testPoint(self, ref, net, footprint='TestPoint:TestPoint_Pad_D1.5mm'):
        return self.add(ref, 'Connector:TestPoint', net, {1: net}, footprint, bom=False, pos=False)

    def nets(self):
        """net -> [(ref, pad)], for the parts on the board."""
        found = {}
        for part in self.parts.values():
            if not part['on_board']:
                continue
            for pad, net in part['nets'].items():
                if net:
                    found.setdefault(net, []).append((part['ref'], pad))
        return found

    def check(self):
        """Nets with a single pad are almost always a typo in a net name."""
        problems = []
        for net, pads in sorted(self.nets().items()):
            if len(pads) < 2 and not net.startswith('TP_'):
                problems.append(f'net {net} has one pad: {pads[0][0]}.{pads[0][1]}')
        return problems

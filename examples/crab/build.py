"""The board on the cover: an STM32 with USB-C and its pins on a header, whose wires run round Claude's crab. The crab
is drawn in bare gold traces, one inside the other, and its eyes are two LEDs the firmware can blink. A 4-layer board
made with boardgen; build and check it as examples/usb-c-3v3/build.py says. Also needs shapely, for the outlines.

Positions are millimeters from the board's top left corner, x right and y down."""
import re
from pathlib import Path

from shapely.geometry import LineString, Polygon, box
from shapely.ops import unary_union

from boardgen.board import Board, circlePoints
from boardgen.circuit import Circuit
from boardgen.footprints import derived, writeLibrary
from boardgen.project import writeProject
from boardgen.router import Router
from boardgen.schematic import Schematic
from boardgen.sexpr import atom, child

ROOT = Path(__file__).resolve().parent
NAME, VERSION = 'crab', '1.0.0'
WIDTH, HEIGHT, MIDDLE = 100.0, 55.0, 27.5
HOLES = [(3.4, 3.4), (96.6, 3.4), (96.6, 51.6), (3.4, 51.6)]
HEAD = 2.8                             # room for an M2.5 screw's head round each hole
CHIP = (30.0, MIDDLE - 0.42)
PIN_X = 96.0                           # the header down the right edge
PIN_TOP = MIDDLE - 7.5 * 2.54
# The buses, innermost wire first, in the order the pins leave the chip (which is turned half round).
UPPER = [('PA0', 10), ('PA1', 11), ('PA2', 12), ('PA3', 13), ('PA4', 14), ('PA5', 15), ('PA6', 16), ('PA7', 17)]
LOWER = [('PF1', 6), ('PF0', 5), ('PB9', 46), ('PB8', 45), ('PB7', 43), ('PB6', 42), ('PB5', 41), ('PB4', 40)]
WIRE, PITCH, FIRST = 0.3, 0.55, 1.3    # the bus: track width, spacing, and the first track's distance from the crab
GOLD, STEP = 0.5, 0.85                 # the crab: track width and spacing

# The crab, in columns 2.5 mm wide and rows 5 mm tall: head, eyes, arms, body, legs.
CELL_W, CELL_H = 2.5, 5.0
CRAB_X, CRAB_Y = 43.0 - CELL_W, MIDDLE - 2.5 * CELL_H
ROWS = [(3, 15), (3, 15), (1, 17), (3, 15)]
LEGS, EYES = (4, 6, 11, 13), (5, 12)

def cell(column, row, columns=1):
    return box(CRAB_X + column * CELL_W, CRAB_Y + row * CELL_H,
               CRAB_X + (column + columns) * CELL_W, CRAB_Y + (row + 1) * CELL_H)


def outline():
    return unary_union([cell(a, row, b - a) for row, (a, b) in enumerate(ROWS)] + [cell(c, 4) for c in LEGS])


def grown(shape, distance, chamfer=0.7):
    """SHAPE grown (or shrunk) by DISTANCE, its corners cut at 45 degrees."""
    ring = shape.buffer(distance, join_style='mitre', mitre_limit=10)
    return [cut(list(part.exterior.coords)[:-1], chamfer) for part in getattr(ring, 'geoms', [ring]) if not part.is_empty]


def cut(points, chamfer):
    result = []
    for i, (x, y) in enumerate(points):
        for ox, oy in (points[i - 1], points[(i + 1) % len(points)]):
            length = abs(ox - x) + abs(oy - y)
            reach = min(chamfer, length / 2)
            result.append((round(x + (ox - x) / length * reach, 4), round(y + (oy - y) / length * reach, 4)))
    return result


def circuit():
    c = Circuit(NAME, 'Crab board', VERSION, '2026-12-25', ROOT, 'Crab')
    c.sheet('Power and USB')
    c.group('USB-C', 'A 5.1k on each CC pin asks the source for 5 V. The STM32F072 runs USB from its own oscillator, trimmed '
            'to the host, so there is no crystal, and has the D+ pull-up inside.\nU3 clamps D+, D- and VBUS.')
    c.add('J1', 'Connector:USB_C_Receptacle_USB2.0_16P', 'USB-C',
          {'A1': 'GND', 'A12': 'GND', 'B1': 'GND', 'B12': 'GND', 'SH': 'GND', 'A4': '+5V', 'A9': '+5V', 'B4': '+5V',
           'B9': '+5V', 'A5': 'CC1', 'B5': 'CC2', 'A6': 'USB_DP', 'B6': 'USB_DP', 'A7': 'USB_DM', 'B7': 'USB_DM',
           'A8': None, 'B8': None},
          'Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12', 'C165948', 'TYPE-C-31-M-12', 'Korean Hroparts Elec')
    c.passive('R1', '5.1k', 'CC1', 'GND')
    c.passive('R2', '5.1k', 'CC2', 'GND')
    c.add('U3', 'Power_Protection:USBLC6-2SC6', 'USBLC6-2SC6',
          {1: 'USB_DM', 6: 'USB_DM', 3: 'USB_DP', 4: 'USB_DP', 2: 'GND', 5: '+5V'}, 'Package_TO_SOT_SMD:SOT-23-6',
          'C7519', 'USBLC6-2SC6', 'STMicroelectronics')
    c.group('3.3 V')
    c.add('U2', 'Regulator_Linear:AP2112K-3.3', 'AP2112K-3.3', {1: '+5V', 2: 'GND', 3: 'EN', 4: None, 5: '+3V3'},
          'Package_TO_SOT_SMD:SOT-23-5', 'C51118', 'AP2112K-3.3TRG1', 'Diodes Incorporated')
    c.passive('R3', '100k', '+5V', 'EN')
    c.passive('C1', '4.7u 16V X5R', '+5V', 'GND')
    c.passive('C2', '4.7u 16V X5R', '+3V3', 'GND')
    c.sheet('Microcontroller')
    c.group('STM32F072', 'Hold BOOT while pressing RESET to load firmware over USB.')
    pins = {n: None for n in range(1, 49)}
    pins.update({1: '+3V3', 7: 'NRST', 8: 'GND', 9: '+3V3', 23: 'GND', 24: '+3V3', 32: 'USB_DM', 33: 'USB_DP',
                 34: 'SWDIO', 35: 'GND', 36: '+3V3', 37: 'SWCLK', 39: 'EYES', 44: 'BOOT0', 47: 'GND', 48: '+3V3'})
    pins.update({pin: net for net, pin in UPPER + LOWER})
    c.add('U1', 'MCU_ST_STM32F0:STM32F072CBTx', 'STM32F072CBT6', pins, 'Package_QFP:LQFP-48_7x7mm_P0.5mm', 'C81720',
          'STM32F072CBT6', 'STMicroelectronics')
    for ref in ('C3', 'C4', 'C5', 'C6'):
        c.passive(ref, '100n 50V X7R', '+3V3', 'GND')
    c.passive('C7', '100n 50V X7R', 'NRST', 'GND')
    c.passive('R4', '10k', 'BOOT0', 'GND')
    c.add('SW1', 'Switch:SW_Push', 'BOOT', {1: '+3V3', 2: 'BOOT0'}, 'Button_Switch_SMD:SW_SPST_TS-1088-xR020', 'C720477',
          'TS-1088-AR02016', 'XUNPU')
    c.add('SW2', 'Switch:SW_Push', 'RESET', {1: 'NRST', 2: 'GND'}, 'Button_Switch_SMD:SW_SPST_TS-1088-xR020', 'C720477',
          'TS-1088-AR02016', 'XUNPU')
    for index, net in enumerate(('SWDIO', 'SWCLK', 'GND', '+3V3', '+5V')):
        c.testPoint(f'TP{index + 1}', net)
    c.group('Eyes', 'PB3 pulls low to light both: about 2 mA each from 5 V. PB3 tolerates 5 V while it is off.')
    for eye, resistor, net in (('D1', 'R5', 'EYE_L'), ('D2', 'R6', 'EYE_R')):
        c.add(eye, 'Device:LED', 'white', {1: net, 2: '+5V'}, 'Crab:LED_0603', 'C2290', 'KT-0603W',
              'Hubei KENTO')
        c.passive(resistor, '1k', net, 'EYES')
    c.group('Header', 'Left open: solder what you like.')
    c.add('J2', 'Connector_Generic:Conn_01x16', 'pins',
          dict(enumerate([net for net, _ in [*reversed(UPPER), *LOWER]], 1)), 'Crab:Header_1x16', dnp=True,
          fitted='by hand, if wanted')
    for index in range(len(HOLES)):
        c.add(f'H{index + 1}', 'Mechanical:MountingHole_Pad', 'M2.5', {1: 'GND'}, 'Crab:Hole_M2.5_Pad',
              bom=False, pos=False)
    return c


def drawCrab(b, r):
    """The crab: ground traces one inside the other, bare gold, each joined to the ground plane by a via."""
    shape = outline().difference(unary_union([cell(c, 1) for c in EYES]))
    rings = []
    distance = GOLD / 2
    while True:
        inner = shape.buffer(-distance, join_style='mitre', mitre_limit=10)
        if inner.is_empty:
            break
        for part in getattr(inner, 'geoms', [inner]):
            for ring in [part.exterior, *part.interiors]:
                points = [p for p in Polygon(ring).simplify(0.01).exterior.coords][:-1]
                rings.append(cut(points, 0.6))
        distance += STEP
    for points in rings:
        closed = points + points[:1]
        r.track('GND', 'F.Cu', closed, GOLD)
        for a, z in zip(closed, closed[1:]):
            b.line(a, z, 'F.Mask', GOLD)
        a, z = max(zip(closed, closed[1:]), key=lambda leg: (abs(leg[0][0] - leg[1][0]), leg[0][1]))
        r.via('GND', (round((a[0] + z[0]) / 2, 3), a[1]))
    return rings


def drawBus(b, r, wires, sign):
    """One bus from the chip, round the crab, to the header. SIGN is -1 for the wires over it, 1 for those under it."""
    # The arms reach out along the wires, so each wire follows one line from the chip, round the body, to the header.
    crab = outline().union(box(20, CRAB_Y + 2 * CELL_H, 110, CRAB_Y + 3 * CELL_H))
    arm = MIDDLE + sign * CELL_H / 2
    left, right = 41.5, 83.9
    for index, (net, pin) in enumerate(wires):
        pad = b.pad(f'U1.{pin}')
        level = arm + sign * (FIRST + PITCH * index)
        # Out of the chip: sideways then up or down to the wire's level, or straight up or down then sideways.
        if pin <= 12:
            rank = index
            turn = (36.3 - 0.25 * rank) if sign < 0 else (36.6 - 0.25 * rank)
            start = [(pad['x'], pad['y']), (turn, pad['y']), (turn + abs(level - pad['y']), level)]
        else:
            start = [(pad['x'], pad['y']), (pad['x'], level - sign * 0.3), (pad['x'] + 0.3, level)]
        # Round the crab.
        ring = grown(crab, FIRST + PITCH * index)[0]
        half = box(left, MIDDLE - 60, right, MIDDLE) if sign < 0 else box(left, MIDDLE, right, MIDDLE + 60)
        path = LineString(ring + ring[:1]).intersection(half)
        pieces = [list(g.coords) for g in getattr(path, 'geoms', [path])]
        path = joined(pieces)
        if path[0][0] > path[-1][0]:
            path.reverse()
        # Fanned out to the header.
        end = PIN_TOP + 2.54 * (7 - index if sign < 0 else 8 + index)
        climb = (end - level) * sign
        turn = right + 0.1 + 0.5 * (7 - index) if climb > 0 else right + 0.1 + 0.6 * index
        r.track(net, 'F.Cu', start + path + [(turn, level), (turn + abs(end - level), end), (PIN_X, end)], WIRE)


def joined(pieces):
    """The pieces of a clipped ring, in order."""
    path = pieces.pop(0)
    while pieces:
        for piece in pieces:
            if piece[0] == path[-1]:
                path = path + piece[1:]
            elif piece[-1] == path[0]:
                path = piece + path[1:]
            else:
                continue
            pieces.remove(piece)
            break
        else:
            raise SystemExit('the bus is broken: its ring does not join up')
    return path


def board(c, schematic):
    b = Board(c, schematic, layers=4, finish='ENIG', mask='Black')
    b.outline([(0, 0, 3), (WIDTH, 0, 3), (WIDTH, HEIGHT, 3), (0, HEIGHT, 3)])
    b.place('J1', 3.65, MIDDLE, 270)
    b.place('U1', *CHIP, 180)
    b.place('U3', 13.6, MIDDLE, 0)
    b.place('R1', 12.6, MIDDLE - 5.2, 0)
    b.place('R2', 12.6, MIDDLE + 5.2, 0)
    b.place('U2', 14.0, 42.0, 0)
    b.place('C1', 9.6, 42.0, 270)
    b.place('R3', 13.6, 45.6, 180)
    b.place('C2', 18.0, 42.4, 270)
    b.place('C3', 26.6, 20.0, 180)
    b.place('C4', 22.6, 30.6, 270)
    b.place('C5', 41.2, MIDDLE - 0.8, 270)
    b.place('C6', 38.9, MIDDLE - 0.8, 270)
    b.place('SW1', 13.0, 7.0, 0)
    b.place('SW2', 23.0, 7.0, 0)
    b.place('R4', 13.0, 11.6, 0)
    b.place('C7', 23.0, 11.6, 0)
    b.place('R5', 24.0, 37.0, 180)
    b.place('R6', 24.0, 39.0, 180)
    for index, x in enumerate((24.0, 27.6, 31.2, 34.8, 38.4)):
        b.place(f'TP{index + 1}', x, 46.0, 0)
    for eye, column in (('D1', EYES[0]), ('D2', EYES[1])):
        middle = cell(column, 1).centroid
        b.place(eye, middle.x, middle.y, 90)
    b.place('J2', PIN_X, PIN_TOP, 0)
    for index, at in enumerate(HOLES):
        b.place(f'H{index + 1}', *at, 0)
    b.load()

    edge = [(0, 0), (WIDTH, 0), (WIDTH, HEIGHT), (0, HEIGHT)]
    for net, layer in (('GND', 'F.Cu'), ('GND', 'In1.Cu'), ('+3V3', 'In2.Cu'), ('GND', 'B.Cu')):
        b.zone(net, layer, edge, f'{net} {layer}')
    # The receptacle's end ground pads sit too close to their neighbors for two thermal spokes: joined solidly here.
    for y in (MIDDLE - 3.25, MIDDLE + 3.25):
        b.zone('GND', 'F.Cu', [(6.8, y - 0.6), (9.0, y - 0.6), (9.0, y + 0.6), (6.8, y + 0.6)], f'usb ground {y}',
               priority=1, solid=True)
    # No pour among the wires and the crab: they stand on their own.
    b.ruleArea(grown(outline(), FIRST + PITCH * 8, 1.0)[0], ['F.Cu'], ('copperpour',), 'crab')
    r = Router(b, {'signal': (0.2, 0.2), 'bus': (WIRE, 0.2), 'supply': (0.4, 0.2)}, via=(0.55, 0.3))
    for at in HOLES:
        b.ruleArea(circlePoints(at, HEAD), ['F.Cu', 'In1.Cu', 'In2.Cu', 'B.Cu'], ('tracks', 'vias'),
                   'screw head')
        r.keepOut(circlePoints(at, HEAD))

    drawBus(b, r, UPPER, -1)
    drawBus(b, r, LOWER, 1)
    rings = drawCrab(b, r)

    # Power pins straight to the planes: under the chip where the outside is taken.
    inward = {1: [(1.3, 0), (-1.4, 0)], 7: [(-1.4, 0)], 8: [(1.3, 0.3), (-1.4, 0)], 9: [(1.3, -0.3), (-1.4, 0)], 23: [(0, 1.4)],
              24: [(0, 1.4), (0, -1.4)], 35: [(1.4, 0)], 36: [(-1.4, 0), (1.4, 0)]}
    for pin, offsets in inward.items():
        net = c.parts['U1']['nets'][str(pin)]
        near = [(dx + a, dy + e) for dx, dy in offsets for a in (0, 0.3, -0.3, 0.6, -0.6) for e in (0, 0.3, -0.3)]
        r.drop(net, f'U1.{pin}', near, 0.2)
    for pin, aside in ((47, -0.25), (48, 0.05)):        # side by side: their vias need more room than the pins have
        net, pad = c.parts['U1']['nets'][str(pin)], f'U1.{pin}'
        r.track(net, 'F.Cu', [pad, (pad, 0, -0.95), (pad, aside, -1.5)], 0.2)
        r.via(net, (pad, aside, -1.5))
    around = [(1.1, 0), (0, 1.1), (-1.1, 0), (0, -1.1), (0.9, 0.9), (-0.9, 0.9), (0.9, -0.9), (-0.9, -0.9)]
    for ref, part in c.parts.items():
        if ref[0] not in 'CRUTS' or ref == 'U1':
            continue
        for pad, net in part['nets'].items():
            if net in ('GND', '+3V3'):
                r.drop(net, f'{ref}.{pad}', around + [(dx * 1.4, dy * 1.4) for dx, dy in around], 0.3)

    # The receptacle has each data line twice, interleaved: join D- behind the pads and D+ in front of them, and the
    # supply behind both.
    for net, a, z, side in (('USB_DM', 'J1.A7', 'J1.B7', -1.05), ('USB_DP', 'J1.A6', 'J1.B6', 1.05)):
        r.track(net, 'F.Cu', [a, (a, side, 0), (z, side, 0), z], 0.2)
    r.connect('+5V', 'J1.A4', 'J1.A9', cls='bus', layers=['F.Cu'])
    r.route('USB_DM', ['J1.B7', 'U3.1', 'U3.6', 'U1.32'])
    r.route('USB_DP', ['J1.B6', 'U3.3', 'U3.4', 'U1.33'])
    r.route('CC1')
    r.route('CC2')
    r.route('+5V', ['J1.A4', 'U3.5', 'C1.1', 'U2.1', 'R3.1', 'TP5.1', 'D1.2', 'D2.2'], cls='supply')
    for net in ('EN', 'BOOT0', 'NRST', 'SWDIO', 'SWCLK', 'EYES', 'EYE_L', 'EYE_R'):
        r.route(net)
    taken = grown(outline(), FIRST + PITCH * 8, 1.0)[0]
    xs, ys = [p[0] for p in taken], [p[1] for p in taken]
    print(f'crab: {len(rings)} rings; ground vias:', r.stitch('GND', 4.0, skip=[(min(xs), min(ys), max(xs), max(ys)),
                                                                               (22, 46.5, 80, 51),
                                                                               (97, 7, WIDTH, 48)]))

    for index, (net, _) in enumerate([*reversed(UPPER), *LOWER]):
        b.text(re.sub('^P', '', net), 98.4, PIN_TOP + 2.54 * index, 'F.SilkS', 1.0, 0.15)
    for name, ref in (('BOOT', 'SW1'), ('RESET', 'SW2')):
        b.text(name, b.places[ref][1], 3.6, 'F.SilkS', 1.0, 0.15)
    for index, name in enumerate(('DIO', 'CLK', 'GND', '3V3', '5V')):
        b.text(name, 24.0 + 3.6 * index, 48.6, 'F.SilkS', 1.0, 0.15)
    b.text('pcb-design-for-the-bot', 64.0, 48.8, 'F.SilkS', 1.6, 0.2)
    b.text('V' + VERSION, WIDTH / 2, MIDDLE, 'B.SilkS', 1.5, 0.22)
    b.write()


def withoutSilk(node):
    node[:] = [item for item in node if not (isinstance(item, list) and item[0].startswith('fp_')
                                             and atom((child(item, 'layer') or ['', ''])[1]).endswith('.SilkS'))]


def main():
    writeLibrary(ROOT, 'Crab', [
        derived('MountingHole.pretty/MountingHole_2.7mm_M2.5_Pad_Via.kicad_mod', 'Hole_M2.5_Pad', edit=withoutSilk),
        derived('LED_SMD.pretty/LED_0603_1608Metric.kicad_mod', 'LED_0603', edit=withoutSilk),
        derived('Connector_PinHeader_2.54mm.pretty/PinHeader_1x16_P2.54mm_Vertical.kicad_mod', 'Header_1x16',
                edit=withoutSilk)])
    c = circuit()
    for problem in c.check():
        print('circuit:', problem)
    schematic = Schematic(c)
    schematic.write(flag_nets=('+5V', 'GND'))
    writeProject(c, [dict(name='Default', clearance=0.2, track_width=0.2, via_diameter=0.55, via_drill=0.3)], [])
    board(c, schematic)


if __name__ == '__main__':
    main()

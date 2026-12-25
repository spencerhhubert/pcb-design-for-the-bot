"""A USB-C to 3.3 V breakout: 5 V in from any USB-C source, 5 V and 3.3 V out on a pin header. A small, complete
example of a board made with boardgen: circuit, placement, copper, silkscreen. Writes the KiCad project beside this
file. From the repository's root:

  export PYTHONPATH=skills/pcb-design/scripts
  python3 examples/usb-c-3v3/build.py
  python3 -m boardgen.checks examples/usb-c-3v3 usb-c-3v3 erc drc plot
  python3 -m boardgen.verify examples/usb-c-3v3 usb-c-3v3
  python3 -m boardgen.fab examples/usb-c-3v3 usb-c-3v3

Positions are millimeters from the board's top left corner, x right and y down."""
from pathlib import Path

from boardgen.board import Board, circlePoints
from boardgen.circuit import Circuit
from boardgen.footprints import plainHole, writeLibrary
from boardgen.project import writeProject
from boardgen.router import Router
from boardgen.schematic import Schematic

ROOT = Path(__file__).resolve().parent
NAME, VERSION = 'usb-c-3v3', '1.0.0'
WIDTH, HEIGHT = 36.0, 24.0
HOLES = [(3.4, 3.4), (32.6, 3.4), (32.6, 20.6), (3.4, 20.6)]
HEAD = 2.8                 # room for an M2.5 screw's head round each hole
USB = (3.65, 12.0)         # the receptacle's mouth lies on the left edge
HEADER = (32.6, 9.46)      # pin 1


def circuit():
    c = Circuit(NAME, 'USB-C to 3.3 V breakout', VERSION, '2026-12-25', ROOT, 'Breakout')
    c.sheet('Power')
    c.group('USB-C input',
            'Each CC pin has its own 5.1k to ground: that is what makes a USB-C source switch 5 V on. One resistor '
            'shared by both fails with e-marked cables.\n'
            'D+ and D- are left open: this board only takes power. VBUS carries 4.7 uF, under the 10 uF USB allows.')
    c.add('J1', 'Connector:USB_C_Receptacle_USB2.0_16P', 'USB-C',
          {'A1': 'GND', 'A12': 'GND', 'B1': 'GND', 'B12': 'GND', 'SH': 'GND',
           'A4': '+5V', 'A9': '+5V', 'B4': '+5V', 'B9': '+5V', 'A5': 'CC1', 'B5': 'CC2',
           'A6': None, 'A7': None, 'B6': None, 'B7': None, 'A8': None, 'B8': None},
          'Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12', 'C165948', 'TYPE-C-31-M-12', 'Korean Hroparts Elec')
    c.passive('R1', '5.1k', 'CC1', 'GND')
    c.passive('R2', '5.1k', 'CC2', 'GND')
    c.add('D1', 'Device:D_TVS', 'PESD5V0S1BA', {1: '+5V', 2: 'GND'}, 'Diode_SMD:D_SOD-323', 'C19224',
          'PESD5V0S1BA,115', 'Nexperia', note='ESD at the plug')
    c.group('3.3 V regulator',
            'AP2112K: 600 mA at most, but heat sets the limit here: (5 - 3.3) V x 200 mA is 0.34 W in a SOT-23-5.\n'
            'EN is pulled up to the input, so the output comes up with 5 V.')
    c.add('U1', 'Regulator_Linear:AP2112K-3.3', 'AP2112K-3.3', {1: '+5V', 2: 'GND', 3: 'EN', 4: None, 5: '+3V3'},
          'Package_TO_SOT_SMD:SOT-23-5', 'C51118', 'AP2112K-3.3TRG1', 'Diodes Incorporated',
          'https://www.diodes.com/assets/Datasheets/AP2112.pdf')
    c.passive('C1', '4.7u 16V X5R', '+5V', 'GND')
    c.passive('C2', '4.7u 16V X5R', '+3V3', 'GND')
    c.passive('R3', '100k', '+5V', 'EN')
    c.group('Output and light', 'D2 lights while 3.3 V is up, about 1.3 mA.')
    c.passive('R4', '1k', '+3V3', 'LED_A')
    c.add('D2', 'Device:LED', 'red', {1: 'GND', 2: 'LED_A'}, 'LED_SMD:LED_0603_1608Metric', 'C2286', 'KT-0603R',
          'Hubei KENTO')
    c.add('J2', 'Connector_Generic:Conn_01x03', 'power out', {1: '+3V3', 2: 'GND', 3: '+5V'},
          'Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical', 'C2937625', 'PZ254V-11-03P', 'XFCN')
    for index in range(len(HOLES)):
        c.add(f'H{index + 1}', 'Mechanical:MountingHole', 'M2.5', {}, 'Breakout:Hole_2.7mm_M2.5', bom=False, pos=False)
    return c


def board(c, schematic):
    b = Board(c, schematic, layers=2, finish='HAL lead-free', mask='Green')
    b.outline([(0, 0, 2), (WIDTH, 0, 2), (WIDTH, HEIGHT, 2), (0, HEIGHT, 2)])
    b.place('J1', *USB, 270)
    b.place('R1', 11.5, 9.2, 0)
    b.place('R2', 11.5, 14.8, 0)
    b.place('D1', 11.5, 6.6, 180)
    b.place('C1', 15.4, 9.2, 270)
    b.place('U1', 19.2, 10.6, 0)
    b.place('R3', 16.4, 14.8, 180)
    b.place('C2', 23.2, 11.0, 270)
    b.place('R4', 25.8, 14.8, 0)
    b.place('D2', 25.8, 17.4, 180)
    b.place('J2', *HEADER, 0)
    for index, at in enumerate(HOLES):
        b.place(f'H{index + 1}', *at, 0)
    b.load()
    edge = [(0, 0), (WIDTH, 0), (WIDTH, HEIGHT), (0, HEIGHT)]
    b.zone('GND', 'F.Cu', edge, 'ground front')
    b.zone('GND', 'B.Cu', edge, 'ground back')
    # The receptacle's end ground pads sit too close to their neighbors for two thermal spokes: joined solidly here.
    for y in (8.75, 15.25):
        b.zone('GND', 'F.Cu', [(6.8, y - 0.6), (9.0, y - 0.6), (9.0, y + 0.6), (6.8, y + 0.6)], f'usb ground {y}',
               priority=1, solid=True)
    r = Router(b, {'signal': (0.25, 0.2), 'supply': (0.4, 0.2), 'power': (0.6, 0.2)})
    for at in HOLES:
        b.ruleArea(circlePoints(at, HEAD), ['F.Cu', 'B.Cu'], ('tracks', 'vias', 'copperpour'), 'screw head')
        r.keepOut(circlePoints(at, HEAD))

    # Copper, most important first. The back is one ground plane: every track stays on the front, so nothing cuts it,
    # except where 5 V has to pass 3.3 V to reach the header.
    front = ['F.Cu']
    r.route('CC1', layers=front)
    r.route('CC2', layers=front)
    r.connect('+5V', 'J1.A4', 'J1.A9', cls='supply', layers=front)
    r.route('+5V', ['J1.A4', 'D1.1', 'C1.1', 'U1.1', 'R3.1'], cls='supply', layers=front)
    r.route('EN', layers=front)
    r.route('+3V3', ['U1.5', 'C2.1', 'J2.1', 'R4.1'], cls='power', layers=front)
    r.route('LED_A', layers=front)
    r.route('+5V', ['J2.3'], cls='power')
    for pad in ('C1.2', 'C2.2', 'U1.2', 'D1.2', 'D2.1', 'R1.2', 'R2.2'):
        r.drop('GND', pad, [(1.2, 0), (0, 1.2), (-1.2, 0), (0, -1.2), (1.0, 1.0), (-1.0, 1.0)], 0.4)
    print('ground vias:', r.stitch('GND', 4.0, skip=[(9, 20.5, 26, 23), (26, 8, 31, 16)]))

    for label, pad in (('3V3', 'J2.1'), ('GND', 'J2.2'), ('5V', 'J2.3')):
        b.text(label, HEADER[0] - 1.9, b.pad(pad)['y'], 'F.SilkS', 1.0, 0.15, justify='right')
    b.text('USB-C to 3.3 V', 17.5, 21.6, 'F.SilkS', 1.2, 0.18)
    b.text('V' + VERSION, WIDTH / 2, 12.0, 'B.SilkS', 1.5, 0.22)
    b.write()


def main():
    writeLibrary(ROOT, 'Breakout', [plainHole('Hole_2.7mm_M2.5', 2.7, HEAD, 'M2.5 clearance hole, no copper')])
    c = circuit()
    for problem in c.check():
        print('circuit:', problem)
    schematic = Schematic(c)
    schematic.write(flag_nets=('+5V', 'GND'))
    writeProject(c, [dict(name='Default', clearance=0.2, track_width=0.25, via_diameter=0.6, via_drill=0.3),
                     dict(name='Power', clearance=0.2, track_width=0.6, via_diameter=0.6, via_drill=0.3)],
                 [('+5V', 'Power'), ('+3V3', 'Power')])
    board(c, schematic)


if __name__ == '__main__':
    main()

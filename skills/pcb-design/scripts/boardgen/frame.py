"""A frame: a place and a turn on the board in which a group of parts is laid out and routed, so one layout can be
set down several times (several identical channels) or on several boards (the same power supply).

A block's layout gives points in its own millimeters (x right, y down, as on the board) and angles as it would for
a board; the frame turns and shifts them. The turn is a footprint's: counter-clockwise on a page whose y points
down, so a block set down at 90 has its own +y pointing toward the board's +x and its +x toward the board's top."""
import math


class Frame:
    def __init__(self, board, router=None, origin=(0.0, 0.0), angle=0, prefix=''):
        self.board, self.router = board, router
        self.origin, self.angle = (float(origin[0]), float(origin[1])), angle % 360
        self.prefix = prefix               # put before every reference the block names

    def ref(self, name):
        return self.prefix + name

    def at(self, x, y):
        """A point of the block, on the board."""
        a = math.radians(self.angle)
        return (round(self.origin[0] + x * math.cos(a) + y * math.sin(a), 4),
                round(self.origin[1] - x * math.sin(a) + y * math.cos(a), 4))

    def place(self, ref, x, y, angle=0, side='F'):
        self.board.place(self.ref(ref), *self.at(x, y), (angle + self.angle) % 360, side)

    def pad(self, name):
        """'REF.PAD' of the block as the board knows it."""
        ref, _, pad = name.partition('.')
        return f'{self.ref(ref)}.{pad}'

    def _point(self, spec):
        if isinstance(spec, str):
            return self.pad(spec)
        if isinstance(spec[0], str):          # ('REF.PAD', dx, dy): the offset is in the block's axes
            dx, dy = self.at(spec[1], spec[2])
            return (self.pad(spec[0]), dx - self.origin[0], dy - self.origin[1])
        return self.at(spec[0], spec[1])

    def track(self, net, layer, points, width, chamfer=0.0):
        return self.router.track(net, layer, [self._point(p) for p in points], width, chamfer)

    def via(self, net, point, size=None, drill=None):
        return self.router.via(net, self._point(point), size, drill)

    def drop(self, net, pad, offsets, width, size=None, drill=None):
        turned = []
        for dx, dy in offsets:
            x, y = self.at(dx, dy)
            turned.append((x - self.origin[0], y - self.origin[1]))
        return self.router.drop(net, self.pad(pad), turned, width, size, drill)

    def route(self, net, pads=None, **options):
        return self.router.route(net, [self.pad(p) for p in pads] if pads else None, **options)

    def connect(self, net, start, end, **options):
        def end_point(spec):
            if spec is None or isinstance(spec, str):
                return self.pad(spec) if spec else None
            return (self.at(*spec[0]), spec[1])
        return self.router.connect(net, end_point(start), end_point(end), **options)

    def polygon(self, points):
        return [self.at(x, y) for x, y in points]

    def box(self, x0, y0, x1, y1):
        """A rectangle of the block as a polygon on the board."""
        return self.polygon([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])

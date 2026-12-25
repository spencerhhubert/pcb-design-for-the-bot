"""Put copper on a board: tracks given point by point, and signal nets routed on a grid by a search that keeps each
track's clearance to every other net's copper.

The router knows every pad, every track and via it has laid, the board's edge and the areas it is told to keep out
of. For each routing class (a width and a clearance) and each outer copper layer it keeps a map of the grid: which
net has copper within reach of each cell. A cell is free for a net when no other net does. The search (A* over
cell, layer and heading) only turns 45 degrees at a time, so tracks come out octolinear with no square or acute
corners, prefers straight runs, and pays for each via. Nets are routed in the order the board script gives, so the
script decides which copper gets the short way; critical copper is given point by point first.

KiCad's DRC on the saved board is the judge; this only tries to hand it something clean. Needs numpy and numba
(the search is compiled the first time it runs, and cached)."""
import heapq
import math

import numpy as np
from numba import njit

SQRT2 = math.sqrt(2.0)
DIRS = [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)]
STEP_COST = [10, 14, 10, 14, 10, 14, 10, 14]
TURN_COST = 14
VIA_COST = 500
SEARCH_LIMIT = 12000000  # states a search may open before the net is called unroutable
EPS = 0.006            # added to every reach, against rounding at the limit


class Unroutable(Exception):
    pass


class Router:
    def __init__(self, board, classes, grid=0.05, via=(0.6, 0.3), edge_clearance=0.3, hole_clearance=0.3,
                 routing_layers=('F.Cu', 'B.Cu')):
        """CLASSES: name -> (track width, clearance). The first is the default."""
        self.board = board
        self.classes = dict(classes)
        self.g = grid
        self.via_size, self.via_drill = via
        self.edge_clearance, self.hole_clearance = edge_clearance, hole_clearance
        self.layers = list(routing_layers)
        xs = [p[0] for p in board.outline_points]
        ys = [p[1] for p in board.outline_points]
        self.x0, self.y0 = min(xs) - 1.0, min(ys) - 1.0
        self.W = int(round((max(xs) + 1.0 - self.x0) / grid)) + 1
        self.H = int(round((max(ys) + 1.0 - self.y0) / grid)) + 1
        self.net_ids = {'': 0}
        self.max_clearance = max(c for _, c in self.classes.values())
        # reaches: one per class (half width + clearance), and one for vias
        self.reach = {name: w / 2 + c + EPS for name, (w, c) in self.classes.items()}
        self.via_reach = self.via_size / 2 + self.max_clearance + EPS
        self.claim, self.multi = {}, {}
        for layer in self.layers:
            for key in list(self.classes) + ['via']:
                self.claim[(layer, key)] = np.zeros((self.H, self.W), dtype=np.int32)
                self.multi[(layer, key)] = np.zeros((self.H, self.W), dtype=bool)
        self.no_via = np.zeros((self.H, self.W), dtype=bool)
        self.tree = {}                 # net -> set of (ix, iy, layer index) on its copper's center lines
        self.done_pads = {}            # net -> set of pad indexes already joined
        self.segments = []             # (net, layer, a, b, width)
        self.vias = []                 # (net, (x, y))
        self.joined = set()            # pads that drop() or fan() gave a via
        self.detours = []              # legs of guide() that were searched, and what stood on their straight line
        self._blockOutside()
        for index, pad in enumerate(board.pads):
            self._claimPad(pad)

    # ---- the grid --------------------------------------------------------------------------------------------
    def cell(self, point):
        return int(round((point[0] - self.x0) / self.g)), int(round((point[1] - self.y0) / self.g))

    def point(self, ix, iy):
        return round(self.x0 + ix * self.g, 4), round(self.y0 + iy * self.g, 4)

    def netId(self, net):
        if net not in self.net_ids:
            self.net_ids[net] = len(self.net_ids)
        return self.net_ids[net]

    def _window(self, x0, y0, x1, y1):
        ix0 = max(0, int(math.floor((x0 - self.x0) / self.g)))
        iy0 = max(0, int(math.floor((y0 - self.y0) / self.g)))
        ix1 = min(self.W - 1, int(math.ceil((x1 - self.x0) / self.g)))
        iy1 = min(self.H - 1, int(math.ceil((y1 - self.y0) / self.g)))
        if ix1 < ix0 or iy1 < iy0:
            return None
        xs = self.x0 + np.arange(ix0, ix1 + 1) * self.g
        ys = self.y0 + np.arange(iy0, iy1 + 1) * self.g
        return ix0, iy0, ix1, iy1, xs[None, :], ys[:, None]

    def _mark(self, layer, key, window, mask, net_id):
        ix0, iy0, ix1, iy1 = window[:4]
        claim = self.claim[(layer, key)][iy0:iy1 + 1, ix0:ix1 + 1]
        multi = self.multi[(layer, key)][iy0:iy1 + 1, ix0:ix1 + 1]
        if net_id < 0:
            multi |= mask
            return
        multi |= mask & (claim != 0) & (claim != net_id)
        claim[mask & (claim == 0)] = net_id

    def _reaches(self, extra=0.0):
        return [(key, reach + extra) for key, reach in self.reach.items()] + [('via', self.via_reach + extra)]

    def _claimCapsule(self, layers, a, b, radius, net_id, extra=0.0):
        """Copper that is a line from A to B with RADIUS round it (a track, a via, a round or oval pad)."""
        for key, reach in self._reaches(extra):
            r = radius + reach
            window = self._window(min(a[0], b[0]) - r, min(a[1], b[1]) - r, max(a[0], b[0]) + r, max(a[1], b[1]) + r)
            if window is None:
                continue
            xs, ys = window[4], window[5]
            dx, dy = b[0] - a[0], b[1] - a[1]
            length = dx * dx + dy * dy
            if length == 0:
                dist2 = (xs - a[0]) ** 2 + (ys - a[1]) ** 2
            else:
                t = np.clip(((xs - a[0]) * dx + (ys - a[1]) * dy) / length, 0.0, 1.0)
                dist2 = (xs - (a[0] + t * dx)) ** 2 + (ys - (a[1] + t * dy)) ** 2
            mask = dist2 <= r * r
            for layer in layers:
                self._mark(layer, key, window, mask, net_id)

    def _claimBox(self, layers, center, w, h, angle, corner, net_id, extra=0.0):
        """Copper that is a W x H box turned ANGLE with CORNER radius (a rectangular or rounded pad)."""
        half = math.hypot(w, h) / 2
        ca, sa = math.cos(math.radians(angle)), math.sin(math.radians(angle))
        for key, reach in self._reaches(extra):
            r = reach
            window = self._window(center[0] - half - r, center[1] - half - r, center[0] + half + r, center[1] + half + r)
            if window is None:
                continue
            xs, ys = window[4] - center[0], window[5] - center[1]
            u = xs * ca - ys * sa
            v = xs * sa + ys * ca
            du = np.maximum(np.abs(u) - (w / 2 - corner), 0.0)
            dv = np.maximum(np.abs(v) - (h / 2 - corner), 0.0)
            mask = du * du + dv * dv <= (r + corner) ** 2
            for layer in layers:
                self._mark(layer, key, window, mask, net_id)

    def _padLayers(self, pad):
        if any(layer in ('*.Cu', 'F&B.Cu') for layer in pad['layers']):
            return list(self.layers)
        return [layer for layer in self.layers if layer in pad['layers']]

    def _claimPad(self, pad):
        layers = self._padLayers(pad)
        if pad['kind'] == 'np_thru_hole':
            radius = max(pad['drill_w'], pad['drill_h'], pad['w'], pad['h']) / 2
            self._claimCapsule(self.layers, (pad['x'], pad['y']), (pad['x'], pad['y']),
                               radius + self.hole_clearance - self.max_clearance, -1)
            self._noVia((pad['x'], pad['y']), radius + self.hole_clearance + self.via_size / 2)
            return
        if not layers:
            return
        net_id = self.netId(pad['net']) if pad['net'] else self.netId(f'~{pad["ref"]}.{pad["pad"]}')
        w, h = pad['w'], pad['h']
        if pad['shape'] in ('circle', 'oval'):
            corner = min(w, h) / 2
        elif pad['shape'] == 'roundrect':
            corner = min(w, h) * min(pad.get('rratio', 0.25), 0.5)
        else:
            corner = 0.0
        self._claimBox(layers, (pad['x'], pad['y']), w, h, -pad['angle'], corner, net_id)
        if pad['kind'] == 'thru_hole':
            # no via's hole closer to this pad's hole than the hole clearance, whatever the nets
            self._noVia((pad['x'], pad['y']), max(pad['drill_w'], pad['drill_h']) / 2 + self.hole_clearance
                        + self.via_drill / 2)
        if pad['kind'] == 'smd':
            window = self._window(pad['x'] - max(w, h), pad['y'] - max(w, h), pad['x'] + max(w, h), pad['y'] + max(w, h))
            if window is not None:
                ca, sa = math.cos(math.radians(-pad['angle'])), math.sin(math.radians(-pad['angle']))
                xs, ys = window[4] - pad['x'], window[5] - pad['y']
                u, v = xs * ca - ys * sa, xs * sa + ys * ca
                reach = self.via_size / 2 + 0.1
                mask = (np.abs(u) <= w / 2 + reach) & (np.abs(v) <= h / 2 + reach)
                ix0, iy0, ix1, iy1 = window[:4]
                self.no_via[iy0:iy1 + 1, ix0:ix1 + 1] |= mask

    def _noVia(self, center, radius):
        window = self._window(center[0] - radius, center[1] - radius, center[0] + radius, center[1] + radius)
        if window is None:
            return
        ix0, iy0, ix1, iy1, xs, ys = window
        self.no_via[iy0:iy1 + 1, ix0:ix1 + 1] |= (xs - center[0]) ** 2 + (ys - center[1]) ** 2 <= radius * radius

    def _blockOutside(self):
        """Nothing outside the outline, nor closer to it than the edge clearance."""
        points = [(x, y) for x, y, _ in self.board.outline_points]
        xs = (self.x0 + np.arange(self.W) * self.g)[None, :]
        ys = (self.y0 + np.arange(self.H) * self.g)[:, None]
        inside = np.zeros((self.H, self.W), dtype=bool)
        count = len(points)
        for index in range(count):
            (x1, y1), (x2, y2) = points[index], points[(index + 1) % count]
            if y1 == y2:
                continue
            crosses = ((y1 > ys) != (y2 > ys)) & (xs < x1 + (ys - y1) * (x2 - x1) / (y2 - y1))
            inside ^= crosses
        for key in self.multi:
            self.multi[key] |= ~inside
        self.no_via |= ~inside
        rings = [points] + [list(cut) for cut in self.board.cutouts]
        for ring in rings:
            for index in range(len(ring)):
                a, b = ring[index], ring[(index + 1) % len(ring)]
                self._claimCapsule(self.layers, a, b, self.edge_clearance - self.max_clearance, -1)

    def keepOut(self, points, layers=None, vias_only=False, margin=0.2):
        """Keep routed copper (or only vias) out of a polygon. The polygon is taken MARGIN wider all round, so the
        edge of a track whose middle is just outside stays out too."""
        xs = (self.x0 + np.arange(self.W) * self.g)[None, :]
        ys = (self.y0 + np.arange(self.H) * self.g)[:, None]
        inside = np.zeros((self.H, self.W), dtype=bool)
        count = len(points)
        for index in range(count):
            (x1, y1), (x2, y2) = points[index], points[(index + 1) % count]
            if y1 == y2:
                continue
            inside ^= ((y1 > ys) != (y2 > ys)) & (xs < x1 + (ys - y1) * (x2 - x1) / (y2 - y1))
        for _ in range(int(round(margin / self.g))):
            grown = inside.copy()
            grown[1:, :] |= inside[:-1, :]
            grown[:-1, :] |= inside[1:, :]
            grown[:, 1:] |= inside[:, :-1]
            grown[:, :-1] |= inside[:, 1:]
            inside = grown
        self.no_via |= inside
        if not vias_only:
            for (layer, key) in self.multi:
                if layers is None or layer in layers:
                    self.multi[(layer, key)] |= inside

    def claimArea(self, net, layer, points):
        """A poured area of NET (a zone the board draws): other nets' tracks stay out of it."""
        xs = (self.x0 + np.arange(self.W) * self.g)[None, :]
        ys = (self.y0 + np.arange(self.H) * self.g)[:, None]
        inside = np.zeros((self.H, self.W), dtype=bool)
        count = len(points)
        for index in range(count):
            (x1, y1), (x2, y2) = points[index], points[(index + 1) % count]
            if y1 == y2:
                continue
            inside ^= ((y1 > ys) != (y2 > ys)) & (xs < x1 + (ys - y1) * (x2 - x1) / (y2 - y1))
        net_id = self.netId(net)
        for key in list(self.classes) + ['via']:
            claim, multi = self.claim[(layer, key)], self.multi[(layer, key)]
            multi |= inside & (claim != 0) & (claim != net_id)
            claim[inside & (claim == 0)] = net_id

    # ---- copper given point by point -------------------------------------------------------------------------
    def resolve(self, spec):
        """A point: (x, y), or 'REF.PAD', or ('REF.PAD', dx, dy)."""
        if isinstance(spec, str):
            pad = self.board.pad(spec)
            return pad['x'], pad['y']
        if isinstance(spec[0], str):
            pad = self.board.pad(spec[0])
            return pad['x'] + spec[1], pad['y'] + spec[2]
        return float(spec[0]), float(spec[1])

    def track(self, net, layer, points, width, chamfer=0.0):
        """A track through POINTS at one width. Square corners are cut by CHAMFER where both legs allow it."""
        resolved = [self.resolve(p) for p in points]
        if chamfer:
            resolved = chamfered(resolved, chamfer)
        for a, b in zip(resolved, resolved[1:]):
            if math.hypot(b[0] - a[0], b[1] - a[1]) > 1e-6:
                self._lay(net, layer, a, b, width)
        return resolved

    def _lay(self, net, layer, a, b, width):
        self.board.segment(net, layer, a, b, width)
        self.segments.append((net, layer, a, b, width))
        if layer in self.layers:
            self._claimCapsule([layer], a, b, width / 2, self.netId(net))
            li = self.layers.index(layer)
            tree = self.tree.setdefault(net, set())
            steps = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) / self.g))
            for index in range(steps + 1):
                t = index / steps
                ix, iy = self.cell((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
                tree.add((ix, iy, li))

    def via(self, net, point, size=None, drill=None):
        point = self.resolve(point)
        size, drill = size or self.via_size, drill or self.via_drill
        self.board.via(net, point, size, drill)
        self.vias.append((net, point))
        self._claimCapsule(self.layers, point, point, size / 2, self.netId(net))
        self._noVia(point, size / 2 + self.via_size / 2 + 0.2)
        ix, iy = self.cell(point)
        tree = self.tree.setdefault(net, set())
        for li in range(len(self.layers)):
            tree.add((ix, iy, li))
        return point

    def viaFree(self, net, point, size=None):
        """Whether a via of NET fits at POINT."""
        size = size or self.via_size
        ix, iy = self.cell(point)
        if not (0 <= ix < self.W and 0 <= iy < self.H) or self.no_via[iy, ix]:
            return False
        net_id = self.netId(net)
        for layer in self.layers:
            claim, multi = self.claim[(layer, 'via')], self.multi[(layer, 'via')]
            if multi[iy, ix] or claim[iy, ix] not in (0, net_id):
                return False
        return True

    def drop(self, net, pad_name, offsets, width, size=None, drill=None):
        """Join a pad to an inner plane: a via at the first of OFFSETS (dx, dy from the pad) that fits, and a
        track to it on the pad's layer. Returns the via's point, or raises."""
        pad = self.board.pad(pad_name)
        layer = 'B.Cu' if pad['side'] == 'B' and pad['kind'] == 'smd' else 'F.Cu'
        for dx, dy in offsets:
            point = (round(pad['x'] + dx, 4), round(pad['y'] + dy, 4))
            if self.viaFree(net, point, size) and self._clearLine(net, layer, (pad['x'], pad['y']), point, width):
                self.track(net, layer, [(pad['x'], pad['y']), point], width)
                self.via(net, point, size, drill)
                self.joined.add(pad_name)
                return point
        raise Unroutable(f'{pad_name}: no room for a {net} via at any of {offsets}')

    def fan(self, net, pad_name, count, width, reach=3.6, step=0.35, size=None, drill=None):
        """Up to COUNT vias of NET beside a wide pad, the nearest that fit first, each joined to the pad by a
        straight track square to the pad's edge. Returns the vias' points (fewer than COUNT if no more fit)."""
        pad = self.board.pad(pad_name)
        layer = 'B.Cu' if pad['side'] == 'B' and pad['kind'] == 'smd' else 'F.Cu'
        w, h = (pad['h'], pad['w']) if round(pad['angle']) % 180 == 90 else (pad['w'], pad['h'])
        inset = min(width / 2, w / 2, h / 2)
        candidates = []
        steps = int(reach / step)
        for k in range(1, steps + 1):
            out = k * step
            for j in range(-int(w / 2 / step), int(w / 2 / step) + 1):          # above and below
                dx = j * step
                if abs(dx) <= w / 2 - inset + 1e-9:
                    candidates += [(out, (dx, 0.0), (dx, h / 2 + out)), (out, (dx, 0.0), (dx, -h / 2 - out))]
            for j in range(-int(h / 2 / step), int(h / 2 / step) + 1):          # left and right
                dy = j * step
                if abs(dy) <= h / 2 - inset + 1e-9:
                    candidates += [(out, (0.0, dy), (w / 2 + out, dy)), (out, (0.0, dy), (-w / 2 - out, dy))]
        candidates.sort(key=lambda item: item[0])
        placed = []
        for _, foot, spot in candidates:
            if len(placed) >= count:
                break
            a = (round(pad['x'] + foot[0], 4), round(pad['y'] + foot[1], 4))
            point = (round(pad['x'] + spot[0], 4), round(pad['y'] + spot[1], 4))
            if self.viaFree(net, point, size) and self._clearLine(net, layer, a, point, width):
                self.track(net, layer, [a, point], width)
                self.via(net, point, size, drill)
                placed.append(point)
        if placed:
            self.joined.add(pad_name)
        return placed

    def _clearLine(self, net, layer, a, b, width, cls=None):
        key = cls or self._classFor(width)
        claim, multi = self.claim[(layer, key)], self.multi[(layer, key)]
        net_id = self.netId(net)
        steps = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) / (self.g / 2)))
        for index in range(steps + 1):
            t = index / steps
            ix, iy = self.cell((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
            if not (0 <= ix < self.W and 0 <= iy < self.H) or multi[iy, ix] or claim[iy, ix] not in (0, net_id):
                return False
        return True

    def _classFor(self, width):
        best = None
        for name, (w, _) in self.classes.items():
            if w >= width - 1e-9 and (best is None or w < self.classes[best][0]):
                best = name
        if best is None:
            best = max(self.classes, key=lambda name: self.classes[name][0])
        return best

    # ---- the search -------------------------------------------------------------------------------------------
    def _blocked(self, net, key, box):
        """For NET routed in class KEY, within BOX: where a track may not go on each layer, and where a via may."""
        net_id = self.netId(net)
        x_lo, y_lo, x_hi, y_hi = box
        window = (slice(y_lo, y_hi + 1), slice(x_lo, x_hi + 1))
        maps = []
        for layer in self.layers:
            claim, multi = self.claim[(layer, key)][window], self.multi[(layer, key)][window]
            maps.append(np.ascontiguousarray(multi | ((claim != 0) & (claim != net_id))).astype(np.uint8))
        via_ok = ~self.no_via[window]
        for layer in self.layers:
            claim, multi = self.claim[(layer, 'via')][window], self.multi[(layer, 'via')][window]
            via_ok &= ~(multi | ((claim != 0) & (claim != net_id)))
        return maps, np.ascontiguousarray(via_ok).astype(np.uint8)

    def _search(self, net, key, sources, target, target_layers, allow_layers, box, via_cost, bias, greed=1.0):
        x_lo, y_lo, x_hi, y_hi = box
        maps, via_ok = self._blocked(net, key, box)
        local = np.array([(ix - x_lo, iy - y_lo, li) for ix, iy, li in sources
                          if li in allow_layers and x_lo <= ix <= x_hi and y_lo <= iy <= y_hi], dtype=np.int32)
        if len(local) == 0:
            return None
        bias_table = np.zeros((2, 8), dtype=np.int32)
        if bias:
            bias_table[:, :] = np.array(bias, dtype=np.int32)
        path = _astar(maps[0], maps[1], via_ok, local, target[0] - x_lo, target[1] - y_lo,
                      0 in target_layers, 1 in target_layers, 0 in allow_layers, 1 in allow_layers,
                      via_cost, TURN_COST, bias_table, SEARCH_LIMIT, int(round(greed * 16)))
        if len(path) == 0:
            return None
        return [(int(x) + x_lo, int(y) + y_lo, int(li)) for x, y, li in path]

    def _padCells(self, pad):
        ix, iy = self.cell((pad['x'], pad['y']))
        return [(ix, iy, self.layers.index(layer)) for layer in self._padLayers(pad)]

    def connect(self, net, start, end, cls=None, layers=None, via_cost=VIA_COST, margin=6.0, bias=None,
                greed=1.0):
        """Route NET from START to END (pad names or points with a layer: ((x, y), 'F.Cu')), searching within
        MARGIN mm of the box round them. START may be None to start from the net's copper already laid. GREED
        above 1 makes a long search quicker at the price of a path that may be a little longer than the best."""
        cls = cls or next(iter(self.classes))
        width = self.classes[cls][0]
        allow = [self.layers.index(layer) for layer in (layers or self.layers)]
        end_pad = self.board.pad(end) if isinstance(end, str) else None
        if end_pad is not None:
            target = self.cell((end_pad['x'], end_pad['y']))
            target_layers = [self.layers.index(layer) for layer in self._padLayers(end_pad)]
            end_point = (end_pad['x'], end_pad['y'])
        else:
            target = self.cell(end[0])
            target_layers = [self.layers.index(end[1])]
            end_point = (float(end[0][0]), float(end[0][1]))
        if start is None:
            sources = list(self.tree.get(net, ()))
            start_point = None
        elif isinstance(start, str):
            start_pad = self.board.pad(start)
            sources = self._padCells(start_pad)
            start_point = (start_pad['x'], start_pad['y'])
        else:
            sources = [(*self.cell(start[0]), self.layers.index(start[1]))]
            start_point = (float(start[0][0]), float(start[0][1]))
        if not sources:
            raise Unroutable(f'{net}: nothing to start from')
        # Search near the straight line first: from the source nearest the target, within MARGIN; then wider.
        nearest = min(sources, key=lambda s: abs(s[0] - target[0]) + abs(s[1] - target[1]))
        path = None
        for reach in (margin, margin * 3, 1000.0):
            m = int(reach / self.g)
            box = (max(0, min(nearest[0], target[0]) - m), max(0, min(nearest[1], target[1]) - m),
                   min(self.W - 1, max(nearest[0], target[0]) + m), min(self.H - 1, max(nearest[1], target[1]) + m))
            path = self._search(net, cls, sources, target, target_layers, allow, box, via_cost, bias, greed)
            if path is not None or (box[0] == 0 and box[1] == 0 and box[2] == self.W - 1 and box[3] == self.H - 1):
                break
        if path is None:
            raise Unroutable(f'{net}: no way from {start} to {end}')
        self._layPath(net, path, width, start_point, end_point)
        return path

    def _layPath(self, net, path, width, start_point, end_point):
        points = [(self.point(ix, iy), li) for ix, iy, li in path]
        runs, run = [], [points[0]]
        for item in points[1:]:
            if item[1] != run[-1][1]:
                runs.append(run)
                self.via(net, run[-1][0])
                run = [(run[-1][0], item[1])]
            if item[0] != run[-1][0]:
                run.append(item)
        runs.append(run)
        for index, run in enumerate(runs):
            layer = self.layers[run[0][1]]
            line = [p for p, _ in run]
            if index == 0 and start_point is not None and line[0] != start_point:
                line.insert(0, start_point)
            if index == len(runs) - 1 and end_point is not None and line[-1] != end_point:
                line.append(end_point)
            line = simplified(line)
            for a, b in zip(line, line[1:]):
                if math.hypot(b[0] - a[0], b[1] - a[1]) > 1e-6:
                    self._lay(net, layer, a, b, width)

    def why(self, net, a, b, layer, cls=None):
        """What stands in NET's way on the straight line from A to B on LAYER: the first blocked spot and whose
        copper is near it. For working out why a route failed."""
        cls = cls or next(iter(self.classes))
        claim, multi = self.claim[(layer, cls)], self.multi[(layer, cls)]
        net_id = self.netId(net)
        names = {index: name for name, index in self.net_ids.items()}
        steps = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) / (self.g / 2)))
        for index in range(steps + 1):
            t = index / steps
            point = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
            ix, iy = self.cell(point)
            if multi[iy, ix] or claim[iy, ix] not in (0, net_id):
                return (f'{net} on {layer}: blocked at ({point[0]:.2f}, {point[1]:.2f}) by '
                        f'{names.get(int(claim[iy, ix]), "?")}{" and others or a keep-out" if multi[iy, ix] else ""}')
        return f'{net} on {layer}: the straight line from {a} to {b} is free'

    def guide(self, net, stops, cls=None, layers=None, via_cost=VIA_COST, margin=3.0, greed=1.0):
        """Route NET through STOPS in order: pad names, or points with a layer ((x, y), 'B.Cu'). Each leg is searched
        on its own, close to the straight line, so the stops shape the run."""
        cls = cls or next(iter(self.classes))
        width = self.classes[cls][0]
        previous = stops[0]
        for stop in stops[1:]:
            # A leg between two points of one layer that is straight (level, upright or at 45 degrees) and free
            # is laid as it stands; anything else is searched.
            straight = False
            if not isinstance(previous, str) and not isinstance(stop, str) and previous[1] == stop[1]:
                (ax, ay), (bx, by) = previous[0], stop[0]
                dx, dy = abs(bx - ax), abs(by - ay)
                if (dx < 1e-6 or dy < 1e-6 or abs(dx - dy) < 1e-6) and (dx > 1e-6 or dy > 1e-6):
                    straight = self._clearLine(net, stop[1], (ax, ay), (bx, by), width, cls)
            if straight:
                self.track(net, stop[1], [previous[0], stop[0]], width)
            else:
                if not isinstance(previous, str) and not isinstance(stop, str) and previous[1] == stop[1]:
                    self.detours.append(self.why(net, previous[0], stop[0], stop[1], cls))
                self.connect(net, previous, stop, cls, layers, via_cost, margin, greed=greed)
            previous = stop
        for stop in (stops[0], stops[-1]):
            if isinstance(stop, str):
                self.tree.setdefault(net, set()).update(self._padCells(self.board.pad(stop)))

    def _padNames(self, net):
        """Every pad of NET by name, the second of one number as 'SW1.1#2'."""
        names, seen = [], {}
        for pad in self.board.pads:
            name = f'{pad["ref"]}.{pad["pad"]}'
            seen[name] = seen.get(name, 0) + 1
            if pad['net'] == net:
                names.append(name if seen[name] == 1 else f'{name}#{seen[name]}')
        return names

    def route(self, net, pads=None, cls=None, layers=None, via_cost=VIA_COST, margin=6.0, bias=None, start=None,
              greed=1.0):
        """Join every pad of NET (or the PADS named, in a good order) to the net's copper, nearest first."""
        names = pads or self._padNames(net)
        names = list(dict.fromkeys(names))
        todo = [(name, self.board.pad(name)) for name in names]
        if not todo:
            raise Unroutable(f'{net}: no pads')
        if not self.tree.get(net):
            first = start or todo[0][0]
            pad = self.board.pad(first)
            self.tree.setdefault(net, set()).update(self._padCells(pad))
            todo = [item for item in todo if item[0] != first]
        failures = []
        while todo:
            tree = list(self.tree[net])
            sample = tree[::max(1, len(tree) // 400)]

            def distance(item):
                cx, cy = self.cell((item[1]['x'], item[1]['y']))
                return min(abs(cx - ix) + abs(cy - iy) for ix, iy, _ in sample)
            todo.sort(key=distance)
            name, pad = todo.pop(0)
            if any(cell in self.tree[net] for cell in self._padCells(pad)) and distance((name, pad)) == 0:
                continue
            try:
                self.connect(net, None, name, cls, layers, via_cost, margin, bias, greed)
                self.tree[net].update(self._padCells(pad))
            except Unroutable as problem:
                failures.append(str(problem))
        if failures:
            raise Unroutable('; '.join(failures))

    # ---- ground stitching ------------------------------------------------------------------------------------
    def stitch(self, net, pitch, margin=0.25, skip=()):
        """Vias of NET on a grid, wherever one fits with MARGIN to spare and outside the SKIP boxes (x0, y0, x1, y1)."""
        count = 0
        xs = [p[0] for p in self.board.outline_points]
        ys = [p[1] for p in self.board.outline_points]
        y = min(ys) + pitch / 2
        while y < max(ys):
            x = min(xs) + pitch / 2
            while x < max(xs):
                near = [(x + dx, y + dy) for dx in (-margin, 0, margin) for dy in (-margin, 0, margin)]
                if all(self.viaFree(net, p) for p in near) and not any(a <= x <= c and b <= y <= d for a, b, c, d in skip):
                    self.via(net, (round(x, 3), round(y, 3)))
                    count += 1
                x += pitch
            y += pitch
        return count


def chamfered(points, size):
    """POINTS with every square corner between two straight runs cut to two 45 degree bends."""
    result = [points[0]]
    for before, at, after in zip(points, points[1:], points[2:]):
        a = (at[0] - before[0], at[1] - before[1])
        b = (after[0] - at[0], after[1] - at[1])
        la, lb = math.hypot(*a), math.hypot(*b)
        square = la and lb and abs(a[0] * b[0] + a[1] * b[1]) < 1e-6 and (abs(a[0]) < 1e-6 or abs(a[1]) < 1e-6)
        if square and la >= 2 * size and lb >= 2 * size:
            result.append((round(at[0] - a[0] / la * size, 4), round(at[1] - a[1] / la * size, 4)))
            result.append((round(at[0] + b[0] / lb * size, 4), round(at[1] + b[1] / lb * size, 4)))
        else:
            result.append(at)
    result.append(points[-1])
    return result


def simplified(points):
    """POINTS without the middle ones of straight runs."""
    result = [points[0]]
    for point in points[1:]:
        if len(result) >= 2:
            a, b = result[-2], result[-1]
            cross = (b[0] - a[0]) * (point[1] - b[1]) - (b[1] - a[1]) * (point[0] - b[0])
            dot = (b[0] - a[0]) * (point[0] - b[0]) + (b[1] - a[1]) * (point[1] - b[1])
            if abs(cross) < 1e-9 and dot > 0:
                result[-1] = point
                continue
        if point != result[-1]:
            result.append(point)
    return result


@njit(cache=True)
def _astar(blocked0, blocked1, via_ok, sources, tx, ty, target0, target1, allow0, allow1, via_cost, turn_cost, bias,
           limit, greed16):
    """A* over (cell, layer, heading) in a box. BLOCKED0/1: uint8[rows, cols], 1 where the track may not go on each
    layer; VIA_OK: 1 where a via may go. SOURCES: int32[n, 3] of (x, y, layer). Heading 8 means none yet (a start or
    just through a via). Gives up after LIMIT states. Returns int32[n, 3], start to target, or an empty array."""
    rows, cols = blocked0.shape
    dx = np.array([1, 1, 0, -1, -1, -1, 0, 1], dtype=np.int32)
    dy = np.array([0, 1, 1, 1, 0, -1, -1, -1], dtype=np.int32)
    step = np.array([10, 14, 10, 14, 10, 14, 10, 14], dtype=np.int32)
    big = 2147483647
    cost_of = np.full(rows * cols * 18, big, dtype=np.int32)
    came = np.full(rows * cols * 18, 255, dtype=np.uint8)   # 0..8: heading before a step; 9..17: before a via; 254: start
    heap = [(0, 0, 0)]
    heap.pop()
    for index in range(sources.shape[0]):
        x, y, layer = sources[index, 0], sources[index, 1], sources[index, 2]
        state = ((y * cols + x) * 2 + layer) * 9 + 8
        cost_of[state] = 0
        came[state] = 254
        ax, ay = abs(tx - x), abs(ty - y)
        h = (10 * max(ax, ay) + 4 * min(ax, ay)) * greed16 // 16
        heapq.heappush(heap, (h, h, state))
    goal = -1
    popped = 0
    while len(heap) > 0:
        f, h, state = heapq.heappop(heap)
        cost = cost_of[state]
        if f - h > cost:
            continue
        popped += 1
        if popped > limit:
            break
        d = state % 9
        rest = state // 9
        layer = rest % 2
        pos = rest // 2
        x = pos % cols
        y = pos // cols
        if x == tx and y == ty and ((layer == 0 and target0) or (layer == 1 and target1)):
            goal = state
            break
        for k in range(8):
            if d == 8:
                nd = k
            elif k == 0:
                nd = d
            elif k == 1:
                nd = (d + 1) % 8
            elif k == 2:
                nd = (d + 7) % 8
            else:
                break
            nx = x + dx[nd]
            ny = y + dy[nd]
            if nx < 0 or nx >= cols or ny < 0 or ny >= rows:
                continue
            is_blocked = blocked0[ny, nx] if layer == 0 else blocked1[ny, nx]
            if is_blocked and not (nx == tx and ny == ty):
                continue
            ncost = cost + step[nd] + bias[layer, nd]
            if d != 8 and nd != d:
                ncost += turn_cost
            nstate = ((ny * cols + nx) * 2 + layer) * 9 + nd
            if ncost < cost_of[nstate]:
                cost_of[nstate] = ncost
                came[nstate] = d
                ax, ay = abs(tx - nx), abs(ty - ny)
                nh = (10 * max(ax, ay) + 4 * min(ax, ay)) * greed16 // 16
                heapq.heappush(heap, (ncost + nh, nh, nstate))
        if allow0 and allow1 and via_ok[y, x]:
            other = 1 - layer
            other_blocked = blocked0[y, x] if other == 0 else blocked1[y, x]
            if not other_blocked:
                ncost = cost + via_cost
                nstate = (pos * 2 + other) * 9 + 8
                if ncost < cost_of[nstate]:
                    cost_of[nstate] = ncost
                    came[nstate] = 9 + d
                    ax, ay = abs(tx - x), abs(ty - y)
                    nh = (10 * max(ax, ay) + 4 * min(ax, ay)) * greed16 // 16
                    heapq.heappush(heap, (ncost + nh, nh, nstate))
    if goal < 0:
        return np.zeros((0, 3), dtype=np.int32)
    count = 0
    state = goal
    while True:
        count += 1
        code = came[state]
        if code == 254:
            break
        d = state % 9
        rest = state // 9
        layer = rest % 2
        pos = rest // 2
        if code >= 9:
            state = (pos * 2 + (1 - layer)) * 9 + (code - 9)
        else:
            x = pos % cols - dx[d]
            y = pos // cols - dy[d]
            state = ((y * cols + x) * 2 + layer) * 9 + code
    path = np.zeros((count, 3), dtype=np.int32)
    state = goal
    index = count - 1
    while True:
        rest = state // 9
        layer = rest % 2
        pos = rest // 2
        path[index, 0] = pos % cols
        path[index, 1] = pos // cols
        path[index, 2] = layer
        index -= 1
        code = came[state]
        if code == 254:
            break
        d = state % 9
        if code >= 9:
            state = (pos * 2 + (1 - layer)) * 9 + (code - 9)
        else:
            x = pos % cols - dx[d]
            y = pos // cols - dy[d]
            state = ((y * cols + x) * 2 + layer) * 9 + code
    return path

"""Print what a layout needs to know about footprints: each one's courtyard and body boxes and its pads, in the
footprint's own axes (mm, y down, as drawn in the library).

usage: python3 -m boardgen.fpinfo Library:Name [Library:Name ...] [--folder PROJECT] [--library NAME]"""
import sys
from pathlib import Path

from .libs import Library
from .sexpr import atom, child, children


def box(node, layer):
    xs, ys = [], []
    for kind in ('fp_line', 'fp_rect', 'fp_poly', 'fp_circle', 'fp_arc'):
        for item in children(node, kind):
            if atom(child(item, 'layer')[1]) != layer:
                continue
            if kind == 'fp_circle':
                center, end = child(item, 'center'), child(item, 'end')
                r = ((float(end[1]) - float(center[1])) ** 2 + (float(end[2]) - float(center[2])) ** 2) ** 0.5
                xs += [float(center[1]) - r, float(center[1]) + r]
                ys += [float(center[2]) - r, float(center[2]) + r]
                continue
            for key in ('start', 'end', 'mid'):
                point = child(item, key)
                if point is not None:
                    xs.append(float(point[1]))
                    ys.append(float(point[2]))
            pts = child(item, 'pts')
            if pts is not None:
                for xy in children(pts, 'xy'):
                    xs.append(float(xy[1]))
                    ys.append(float(xy[2]))
    if not xs:
        return None
    return round(min(xs), 3), round(min(ys), 3), round(max(xs), 3), round(max(ys), 3)


def describe(library, footprint, pads=True):
    node = library.footprint(footprint)
    print(footprint)
    for layer in ('F.CrtYd', 'F.Fab', 'B.CrtYd'):
        found = box(node, layer)
        if found:
            print(f'  {layer:8} x {found[0]} .. {found[2]}   y {found[1]} .. {found[3]}   '
                  f'({found[2] - found[0]:.2f} x {found[3] - found[1]:.2f})')
    rows = []
    for pad in children(node, 'pad'):
        at, size, drill = child(pad, 'at'), child(pad, 'size'), child(pad, 'drill')
        drill_text = ' drill ' + ' '.join(str(v) for v in drill[1:] if not isinstance(v, list)) if drill else ''
        rows.append(f'{atom(pad[1]) or "-"}:{pad[2][:3]} ({float(at[1]):g}, {float(at[2]):g}) '
                    f'{float(size[1]):g}x{float(size[2]):g}{drill_text}')
    if pads:
        if len(rows) > 16:
            print('  pads:', '; '.join(rows[:8]), '...', '; '.join(rows[-6:]), f'[{len(rows)} pads]')
        else:
            print('  pads:', '; '.join(rows))
    models = [atom(m[1]) for m in children(node, 'model')]
    if models:
        print('  model:', models[0])


def main():
    args = sys.argv[1:]
    folder, name = Path('.'), 'Project'
    if '--folder' in args:
        folder = Path(args.pop(args.index('--folder') + 1))
        args.remove('--folder')
    if '--library' in args:
        name = args.pop(args.index('--library') + 1)
        args.remove('--library')
    library = Library(name, folder)
    for footprint in args:
        try:
            describe(library, footprint)
        except FileNotFoundError:
            print(footprint, 'NOT FOUND')


if __name__ == '__main__':
    main()

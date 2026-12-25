"""Run KiCad's checks on a generated project and print what they found, shortest useful form first.

usage: python3 -m boardgen.checks FOLDER NAME [erc] [drc] [plot] [zoom=X0,Y0,X1,Y1 ...]
  erc   the schematic's electrical rules
  drc   the board's design rules, with zones refilled and saved, and schematic parity
  plot  a picture of each copper layer, of both sides and of each schematic sheet, into FOLDER/exports/
  zoom  a close picture of one region (board mm) from the last plot: the front and back copper side by side, the
        back seen through the board (not mirrored), so a point is at the same place in both
Exit status 1 when a check has errors or unconnected items."""
import json
import sys
from collections import Counter
from pathlib import Path

from .board import PAGE_ORIGIN
from .kicad import kicadCli


def erc(folder, name):
    out = folder / 'exports' / f'{name}.erc.json'
    kicadCli(['sch', 'erc', '--severity-all', '--format', 'json', '--output', str(out), f'{name}.kicad_sch'],
             folder, check=False)
    report = json.loads(out.read_text())
    found = [v for sheet in report.get('sheets', []) for v in sheet.get('violations', [])]
    counts = Counter((v['severity'], v['type']) for v in found)
    print(f'ERC: {sum(1 for v in found if v["severity"] == "error")} errors, '
          f'{sum(1 for v in found if v["severity"] == "warning")} warnings')
    for (severity, kind), count in sorted(counts.items()):
        examples = [v for v in found if v['type'] == kind][:4]
        print(f'  {severity} {kind} x{count}')
        for v in examples:
            items = '; '.join(i.get('description', '') for i in v.get('items', []))[:170]
            print(f'      {v.get("description", "")[:90]} | {items}')
    return sum(1 for v in found if v['severity'] == 'error')


def drc(folder, name, limit=6):
    out = folder / 'exports' / f'{name}.drc.json'
    result = kicadCli(['pcb', 'drc', '--refill-zones', '--save-board', '--schematic-parity',
                  '--all-track-errors', '--format', 'json', '--severity-all', '--output', str(out),
                  f'{name}.kicad_pcb'], folder, check=False)
    if not out.exists():
        print(result.stdout, result.stderr)
        return 1
    report = json.loads(out.read_text())
    violations = report.get('violations', [])
    unconnected = report.get('unconnected_items', [])
    parity = report.get('schematic_parity', [])
    errors = sum(1 for v in violations if v['severity'] == 'error')
    print(f'DRC: {errors} errors, {len(violations) - errors} warnings, {len(unconnected)} unconnected, '
          f'{len(parity)} parity')
    for title, group in (('violation', violations), ('unconnected', unconnected), ('parity', parity)):
        counts = Counter((v['severity'], v['type']) for v in group)
        for (severity, kind), count in sorted(counts.items()):
            print(f'  {title} {severity} {kind} x{count}')
            for v in [v for v in group if v['type'] == kind and v['severity'] == severity][:limit]:
                items = '; '.join(f'{i.get("description", "")} @({i.get("pos", {}).get("x", 0) - PAGE_ORIGIN[0]:.2f},'
                                  f'{i.get("pos", {}).get("y", 0) - PAGE_ORIGIN[1]:.2f})' for i in v.get('items', []))[:230]
                print(f'      {v.get("description", "")[:70]} | {items}')
    return errors + len(unconnected) + sum(1 for v in parity if v['severity'] == 'error')


def plot(folder, name, layers):
    """One picture per copper layer, one of each side with its courtyards and outlines, and one of each side's
    print over its bare pads (the back ones mirrored: as seen from that side)."""
    import cairosvg
    exports = folder / 'exports'
    sets = {'front': 'F.Cu,F.SilkS,F.CrtYd,F.Fab,Edge.Cuts', 'back': 'B.Cu,B.SilkS,B.CrtYd,B.Fab,Edge.Cuts'}
    sets.update({'silk-front': 'F.SilkS,F.Mask,Edge.Cuts', 'silk-back': 'B.SilkS,B.Mask,Edge.Cuts'})   # print and bare pads
    for layer in layers:
        sets[layer.replace('.', '_').lower()] = f'{layer},Edge.Cuts'
    for key, layer_list in sets.items():
        svg = exports / f'plot-{key}.svg'
        args = ['pcb', 'export', 'svg', '--layers', layer_list, '--mode-single',
                '--exclude-drawing-sheet', '--page-size-mode', '2', '--output', str(svg), f'{name}.kicad_pcb']
        if key.endswith('back'):
            args.insert(3, '--mirror')
        result = kicadCli(args, folder, check=False)
        if not svg.exists():
            print(result.stdout, result.stderr)
            continue
        cairosvg.svg2png(url=str(svg), write_to=str(exports / f'plot-{key}.png'), output_width=2400,
                         background_color='white')
    sheets = exports / 'sheets'
    kicadCli(['sch', 'export', 'svg', '--exclude-drawing-sheet', '--output', str(sheets), f'{name}.kicad_sch'], folder,
             check=False)
    for svg in sorted(sheets.glob('*.svg')):
        cairosvg.svg2png(url=str(svg), write_to=str(exports / f'plot-sheet-{svg.stem}.png'), output_width=2400,
                         background_color='white')
    print('plots:', ', '.join(sorted(p.name for p in exports.glob('plot-*.png'))))


def zoom(folder, name, region, scale=40):
    """Close pictures of REGION (x0, y0, x1, y1 in board mm): the front copper, the back copper seen through the
    board (not mirrored, so a point is at the same place in both), the inner supply layer, and the front with its
    courtyards and outlines. Into FOLDER/exports/zoom-<region>-<layer>.png."""
    import re
    import cairosvg
    exports = folder / 'exports'
    x0, y0, x1, y1 = region
    sets = {'f': 'F.Cu,Edge.Cuts', 'b': 'B.Cu,Edge.Cuts', 'in2': 'In2.Cu,Edge.Cuts',
            'front': 'F.Cu,F.SilkS,F.CrtYd,F.Fab,Edge.Cuts'}
    made = []
    for key, layer_list in sets.items():
        svg = exports / f'page-{key}.svg'
        if not svg.exists() or svg.stat().st_mtime < (folder / f'{name}.kicad_pcb').stat().st_mtime:
            kicadCli(['pcb', 'export', 'svg', '--layers', layer_list, '--mode-single',
                 '--exclude-drawing-sheet', '--page-size-mode', '0', '--output', str(svg), f'{name}.kicad_pcb'], folder, check=False)
        if not svg.exists():
            continue
        text = svg.read_text()
        box = re.search(r'viewBox="[^"]*"', text)
        view = f'viewBox="{PAGE_ORIGIN[0] + x0:.4f} {PAGE_ORIGIN[1] + y0:.4f} {x1 - x0:.4f} {y1 - y0:.4f}"'
        text = text[:box.start()] + view + text[box.end():]
        head = text.index('<svg')
        tail = text.index('>', head)
        tag = re.sub(r'\s(width|height)="[^"]*"', '', text[head:tail])
        text = text[:head] + tag + text[tail:]
        out = exports / f'zoom-{x0:g}-{y0:g}-{x1:g}-{y1:g}-{key}.png'
        cairosvg.svg2png(bytestring=text.encode(), write_to=str(out), output_width=int((x1 - x0) * scale),
                         output_height=int((y1 - y0) * scale), background_color='white')
        made.append(out.name)
    print('zoom:', ', '.join(made))


def main():
    folder, name = Path(sys.argv[1]).resolve(), sys.argv[2]
    (folder / 'exports').mkdir(exist_ok=True)
    wanted = sys.argv[3:] or ['erc', 'drc']
    failed = 0
    if 'erc' in wanted:
        failed += erc(folder, name)
    if 'drc' in wanted:
        failed += drc(folder, name)
    if 'plot' in wanted:
        text = (folder / f'{name}.kicad_pcb').read_text()
        layers = ['F.Cu', 'B.Cu'] + (['In1.Cu', 'In2.Cu'] if '"In1.Cu"' in text else [])
        plot(folder, name, layers)
    for word in wanted:
        if word.startswith('zoom='):
            zoom(folder, name, [float(v) for v in word[5:].split(',')])
    sys.exit(1 if failed else 0)


if __name__ == '__main__':
    main()

"""Find parts JLCPCB can place: LCSC number, class, stock, price, part number, package, description. Basic parts (no
feeder fee) first, then by stock. Check the datasheet before using one: a search does not know your circuit.

usage: python3 -m boardgen.find "SOT-23 N-channel logic level" [--count 15]"""
import sys

from .fab import search


def main():
    args = sys.argv[1:]
    count = int(args.pop(args.index('--count') + 1)) if '--count' in args else 15
    words = ' '.join(a for a in args if a != '--count')
    if not words:
        sys.exit(__doc__)
    found = search(words, 50)
    if found == 'failed':
        sys.exit('JLCPCB did not answer; try again later')
    if not found:
        sys.exit('nothing found: try fewer words, or the maker\'s part number')
    found.sort(key=lambda p: (p.get('componentLibraryType') != 'base', -(p.get('stockCount') or 0)))
    for part in found[:count]:
        prices = part.get('componentPrices') or [{}]
        kind = 'basic' if part.get('componentLibraryType') == 'base' else 'extended'
        print(f'{part.get("componentCode", ""):<11}{kind:<9}{part.get("stockCount") or 0:>10}  '
              f'${prices[0].get("productPrice", "?")}  {part.get("componentModelEn", "")}  '
              f'{part.get("componentSpecificationEn", "")}  {part.get("describe", "")[:110]}')


if __name__ == '__main__':
    main()

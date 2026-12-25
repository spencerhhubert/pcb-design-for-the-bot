"""Check that every relative link in the Markdown files leads to a file, and every #anchor to a heading.
usage: python3 docs/check_links.py (from the repository's root)"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def anchors(path):
    found = set()
    for heading in re.findall(r'^#+ (.+)$', path.read_text(), re.M):
        text = re.sub(r'\[([^\]]*)\]\([^)]*\)', r'\1', heading).lower()
        found.add(re.sub(r'[^\w\- ]', '', text).strip().replace(' ', '-'))
    return found


bad = []
for page in sorted(ROOT.rglob('*.md')):
    text = re.sub(r'```.*?```', '', page.read_text(), flags=re.S)
    for link in re.findall(r'\]\(([^)\s]+)\)', text):
        if re.match(r'[a-z]+:', link):
            continue
        name, _, anchor = link.partition('#')
        target = (page.parent / name).resolve() if name else page
        if not target.exists():
            bad.append(f'{page.relative_to(ROOT)}: {link}')
        elif anchor and target.suffix == '.md' and anchor not in anchors(target):
            bad.append(f'{page.relative_to(ROOT)}: {link} (no such heading)')
print('\n'.join(bad) or 'every link leads somewhere')
sys.exit(1 if bad else 0)

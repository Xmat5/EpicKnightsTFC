import collections
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from common import NEW, OPEN_HELMS, dump, load, open_helm_pairs, walk

JARS = sys.argv[1]
PROJ = sys.argv[2]
OUT = os.path.join(PROJ, 'src', 'generated', 'resources')
EK = 'magistuarmory'
AD = 'magistuarmoryaddon'
SOURCES = [os.path.join(OUT, 'data'), os.path.join(OUT, 'datapacks', 'addon', 'data')]
PACKS = {
    EK: (os.path.join(OUT, 'datapacks', 'open_helms'), 'Epic Knights TFC: Epic Knights: Open Helms support'),
    AD: (os.path.join(OUT, 'datapacks', 'open_helms_addon'), 'Epic Knights TFC: Epic Knights: Open Helms with Addon support'),
}
KINDS = ('tfc/item_heat', 'tfc/item_size', 'tfc/item_damage_resistance', 'recipe/heating')
HEAD_TAGS = [
    os.path.join(JARS, 'ek', 'data', 'minecraft', 'tags', 'item', 'head_armor.json'),
    os.path.join(JARS, 'addon', 'data', 'minecraft', 'tags', 'item', 'head_armor.json'),
    os.path.join(OUT, 'data', 'minecraft', 'tags', 'item', 'head_armor.json'),
    os.path.join(OUT, 'datapacks', 'addon', 'data', 'minecraft', 'tags', 'item', 'head_armor.json'),
]


def entries(ingredient):
    return ingredient if isinstance(ingredient, list) else [ingredient]


def tag_values(path):
    if not os.path.exists(path):
        return set()
    return {v if isinstance(v, str) else v['id'] for v in load(path).get('values', [])}


def main():
    pairs = open_helm_pairs(JARS)
    opened = dict(pairs)
    for root, _ in PACKS.values():
        if os.path.isdir(root):
            shutil.rmtree(root)
    covered = collections.defaultdict(set)
    written = collections.Counter()
    for src in SOURCES:
        for kind in KINDS:
            for rel, path in walk(os.path.join(src, NEW, kind)):
                d = load(path)
                if kind.startswith('recipe/') and d.get('type') != 'tfc:heating':
                    continue
                found = collections.defaultdict(list)
                for e in entries(d.get('ingredient')):
                    item = e.get('item') if isinstance(e, dict) else None
                    if item in opened:
                        found[item.split(':')[0]].append(item)
                for ns, closed in found.items():
                    out = {k: v for k, v in d.items() if k != 'neoforge:conditions'}
                    items = [{'item': opened[c]} for c in closed]
                    out['ingredient'] = items[0] if len(items) == 1 else items
                    dump(os.path.join(PACKS[ns][0], 'data', NEW, kind, 'open_helms', rel), out)
                    written[kind] += 1
                    for c in closed:
                        covered[c].add(kind)
    head = set()
    for p in HEAD_TAGS:
        head |= tag_values(p)
    for ns, (root, name) in PACKS.items():
        values = sorted(o for c, o in pairs if c.split(':')[0] == ns and c in head)
        if values:
            dump(os.path.join(root, 'data', 'minecraft', 'tags', 'item', 'head_armor.json'), {'replace': False, 'values': values})
            written['head_armor'] += len(values)
        dump(os.path.join(root, 'pack.mcmeta'), {'pack': {'pack_format': 48, 'description': name}})
    missing = []
    for c, o in pairs:
        kinds = covered.get(c, set())
        if 'tfc/item_damage_resistance' not in kinds or c not in head:
            missing.append('%s -> %s: %s' % (c, o, ', '.join(sorted(kinds)) or 'no TFC data'))
    for line in missing:
        print('  incomplete: ' + line)
    print('open_helms: %d pairs, %s' % (len(pairs), dict(written)))


if __name__ == '__main__':
    main()

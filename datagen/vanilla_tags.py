import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from common import ALL_METAL_PREFIXES, NEW, dump, load, walk

JARS = sys.argv[1]
PROJ = sys.argv[2]
OUT = os.path.join(PROJ, 'src', 'generated', 'resources')
MAIN = os.path.join(OUT, 'data')

SLOTS = {'HELMET': 'head_armor', 'CHESTPLATE': 'chest_armor', 'LEGGINGS': 'leg_armor', 'BOOTS': 'foot_armor'}
ARMOR_KINDS = ('addMedievalArmorItem', 'addKnightItem', 'addDyeableMedievalArmorItem', 'addJoustingItem')
WEARABLE_KINDS = ('addWearableArmorDecorationItem', 'addDyeableWearableArmorDecorationItem')
WEAPON_TAGS = ('swords', 'enchantable/weapon')
SOURCES = [('ek', 'magistuarmory'), ('al', 'antiquelegacy')]

vanilla = {}
for jar, ns in SOURCES:
    root = os.path.join(JARS, jar, 'data', 'minecraft', 'tags', 'item')
    for rel, p in walk(root):
        for v in load(p)['values']:
            vanilla.setdefault(v if isinstance(v, str) else v['id'], set()).add(rel[:-5])
known = {}
for jar, ns in SOURCES:
    for k in load(os.path.join(JARS, jar, 'assets', ns, 'lang', 'en_us.json')):
        m = re.match(r'item\.%s\.([a-z0-9_]+)$' % ns, k)
        if m:
            known.setdefault(m.group(1), '%s:%s' % (ns, m.group(1)))


def strip_all(name):
    changed = True
    while changed:
        changed = False
        for m in sorted(ALL_METAL_PREFIXES, key=len, reverse=True):
            if name.startswith(m + '_'):
                name = name[len(m) + 1:]
                changed = True
                break
    return name


def counterpart(name):
    base = strip_all(name)
    for cand in (base, 'steel_' + base, 'iron_' + base, 'bronze_' + base, 'fabric_' + base):
        if cand in known:
            return known[cand]
    return None


java = ''
for dp, dn, fn in os.walk(os.path.join(PROJ, 'src', 'main', 'java')):
    for f in sorted(fn):
        if f.endswith('.java'):
            with open(os.path.join(dp, f), encoding='utf-8') as fh:
                java += fh.read() + '\n'
regs = []
for m in re.finditer(r'INSTANCE\.(add[A-Za-z]+)\("([a-z0-9_]+)"([^;]*);', java):
    kind, name, rest = m.groups()
    t = re.search(r'ArmorItem\.Type\.([A-Z]+)', rest)
    regs.append((kind, name, t.group(1) if t else None))

add = {}
report = []
unresolved = []
for kind, name, slot in regs:
    item = NEW + ':' + name
    if kind in ARMOR_KINDS and slot in SLOTS:
        add.setdefault(SLOTS[slot], set()).add(item)
        report.append('%s <- java %s: %s' % (item, slot, SLOTS[slot]))
    elif kind in WEARABLE_KINDS:
        cp = counterpart(name)
        tags = sorted(t for t in vanilla.get(cp, ()) if t.endswith('_armor'))
        for t in tags:
            add.setdefault(t, set()).add(item)
        report.append('%s <- %s: %s' % (item, cp, ', '.join(tags) or 'none'))
        if cp is None:
            unresolved.append(item)
    if kind.startswith('addDyeable'):
        add.setdefault('dyeable', set()).add(item)
        report.append('%s <- java %s: dyeable' % (item, kind))

for rel, p in walk(os.path.join(MAIN, NEW, 'tags', 'item', 'weapons')):
    members = [v if isinstance(v, str) else v['id'] for v in load(p)['values']]
    tags = set()
    for m in members:
        if not m.startswith(NEW + ':'):
            tags |= {t for t in vanilla.get(m, ()) if t in WEAPON_TAGS}
    for m in members:
        if m.startswith(NEW + ':') and tags:
            for t in tags:
                add.setdefault(t, set()).add(m)
            report.append('%s <- weapons/%s: %s' % (m, rel[:-5], ', '.join(sorted(tags))))
for kind, name, slot in regs:
    if kind in ('addMedievalWeaponItem', 'addLanceItem') and NEW + ':' + name not in add.get('swords', ()):
        unresolved.append(NEW + ':' + name)

for t, items in sorted(add.items()):
    p = os.path.join(MAIN, 'minecraft', 'tags', 'item', t + '.json')
    d = load(p) if os.path.exists(p) else {'replace': False, 'values': []}
    have = {v if isinstance(v, str) else v['id'] for v in d['values']}
    d['values'] += [{'id': v, 'required': False} for v in sorted(items) if v not in have]
    dump(p, d)

with open(os.path.join(PROJ, 'build', 'vanilla-tags.txt'), 'w', encoding='utf-8', newline='\n') as f:
    f.write('\n'.join(report + ['UNRESOLVED ' + u for u in unresolved]) + '\n')
print('vanilla tags:', {t: len(v) for t, v in sorted(add.items())}, 'unresolved', unresolved)

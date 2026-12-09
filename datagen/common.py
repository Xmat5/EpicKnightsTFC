import json
import os
import re
import subprocess

OLD = 'knightsofterrafirma'
NEW = 'epicknightstfc'

TFC_METALS = ['bismuth_bronze', 'black_bronze', 'black_steel', 'blue_steel', 'red_steel']
ALL_METAL_PREFIXES = ['bismuth_bronze', 'black_bronze', 'black_steel', 'blue_steel', 'red_steel', 'wrought_iron', 'cast_iron', 'rose_gold', 'sterling_silver', 'bronze', 'copper', 'steel', 'iron', 'tin', 'silver', 'gold', 'diamond', 'netherite', 'wood', 'stone', 'brass', 'zinc', 'bismuth', 'nickel', 'lead']


ARMOR_MODS = {
    'magistuarmory': ('ek', 'com.magistuarmory.item.armor.ArmorTypes', 'com.magistuarmory.item.ModItems'),
    'antiquelegacy': ('al', 'com.magistuarmory.antiquelegacy.item.armor.AddonArmorTypes', 'com.magistuarmory.antiquelegacy.item.AddonItems'),
    'magistuarmoryaddon': ('addon', 'com.magistuarmory.addon.item.armor.AddonArmorTypes', 'com.magistuarmory.addon.item.AddonItems'),
}
SLOT_TAGS = {'HELMET': 'head', 'CHESTPLATE': 'chest', 'LEGGINGS': 'leg', 'BOOTS': 'foot'}
OPEN_HELMS = 'epicknights_open_helms'
OPEN_HELMS_TOGGLE = 'kameker.ek_open_helms_nf.HelmetToggleHandler'


def javap(root, cls):
    try:
        out = subprocess.run(['javap', '-c', '-p', '-constants', '-cp', root, cls], capture_output=True, text=True)
    except FileNotFoundError:
        raise SystemExit('javap (from a JDK) must be on PATH')
    if out.returncode:
        raise SystemExit('javap failed on %s: %s' % (cls, out.stderr.strip()))
    return out.stdout


def parse_mod(jars, ns):
    jar, types_cls, items_cls = ARMOR_MODS[ns]
    root = os.path.join(jars, jar)
    txt = javap(root, types_cls)
    names = {}
    strs = []
    for line in txt[txt.index('static {};'):].splitlines():
        s = re.search(r'// String (\S+)', line)
        if s:
            strs.append(s.group(1))
        p = re.search(r'putstatic\s+#\d+\s+// Field (\w+):Lcom/magistuarmory/item/armor/ArmorType;', line)
        if p:
            cand = [x for x in strs if x not in (ns, 'default') and ':' not in x and '/' not in x]
            names[p.group(1)] = cand[0] if cand else None
            strs = []
    items = {}
    cur = {}
    for line in javap(root, items_cls).splitlines():
        s = re.search(r'// String ([a-z0-9_]+)$', line.strip())
        if s and s.group(1) != ns:
            cur = {'name': s.group(1)}
            continue
        t = re.search(r'Field [\w/]*ArmorTypes\.(\w+):Lcom/magistuarmory/item/armor/ArmorType;', line)
        if t and cur:
            cur['type'] = names.get(t.group(1))
        sl = re.search(r'Field net/minecraft/world/item/ArmorItem\$Type\.(\w+):', line)
        if sl and cur:
            cur['slot'] = sl.group(1)
        m = re.search(r'Method (add\w+):', line)
        if m and cur.get('name'):
            items[cur['name']] = {'method': m.group(1), 'type': cur.get('type'), 'slot': cur.get('slot')}
            cur = {}
    return items


def open_helm_pairs(jars):
    root = os.path.join(jars, 'openhelms')
    if not os.path.isdir(root):
        raise SystemExit('extract the Epic Knights: Open Helms jar to %s' % root)
    txt = javap(root, OPEN_HELMS_TOGGLE)
    body = txt[txt.index('createToggleTargets()'):]
    body = body[:body.index('\n\n')]
    pairs = []
    strs = []
    for line in body.splitlines():
        s = re.search(r'// String (\S+)', line)
        if s:
            strs.append(s.group(1))
        elif re.search(r'Method pair:', line):
            closed, opened = strs[-2:]
            if ':' not in closed or ':' in opened:
                raise SystemExit('unexpected Open Helms pair: %s %s' % (closed, opened))
            if closed.split(':')[0] in ARMOR_MODS:
                pairs.append((closed, OPEN_HELMS + ':' + opened))
            strs = []
    if not pairs:
        raise SystemExit('no helmet pairs found in ' + OPEN_HELMS_TOGGLE)
    return pairs


def load(path):
    with open(path, encoding='utf-8-sig') as f:
        return json.load(f)


def try_load(path):
    try:
        return load(path), None
    except Exception as e:
        return None, str(e)


def dump(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(obj, f, indent=2, ensure_ascii=False)
        f.write('\n')


def walk(root, ext='.json'):
    if not os.path.isdir(root):
        return
    for dp, dn, fn in os.walk(root):
        dn.sort()
        for f in sorted(fn):
            if f.endswith(ext):
                p = os.path.join(dp, f)
                yield os.path.relpath(p, root).replace(os.sep, '/'), p


def strip_metal(name):
    for m in ALL_METAL_PREFIXES:
        if name.startswith(m + '_'):
            return m, name[len(m) + 1:]
    return None, name


class Registry:
    def __init__(self, jars):
        self.jars = jars
        self.items = {}
        self.tags = {}
        self.recipes = {}
        self.weapon_attributes = {}
        for jar, ns in (('ek', 'magistuarmory'), ('al', 'antiquelegacy'), ('addon', 'magistuarmoryaddon'), ('tfc', 'tfc'), ('mc', 'minecraft')):
            self._items(jar, ns)
        for jar in ('ek', 'al', 'addon', 'tfc', 'mc', 'neo', 'bc'):
            self._tags(jar)
            self._recipes(jar)
            self._weapon_attributes(jar)

    def _items(self, jar, ns):
        s = self.items.setdefault(ns, set())
        lang = os.path.join(self.jars, jar, 'assets', ns, 'lang', 'en_us.json')
        if os.path.exists(lang):
            for k in load(lang):
                m = re.match(r'(?:item|block)\.%s\.([a-z0-9_/.]+)$' % re.escape(ns), k)
                if m:
                    s.add(m.group(1))
        for rel, p in walk(os.path.join(self.jars, jar, 'assets', ns, 'models', 'item')):
            s.add(rel[:-5])

    def _tags(self, jar):
        base = os.path.join(self.jars, jar, 'data')
        if not os.path.isdir(base):
            return
        for ns in os.listdir(base):
            for kind in ('item', 'items'):
                for rel, p in walk(os.path.join(base, ns, 'tags', kind)):
                    d, err = try_load(p)
                    if d is None:
                        continue
                    self.tags.setdefault('%s:%s' % (ns, rel[:-5]), []).extend(d.get('values', []))

    def _recipes(self, jar):
        base = os.path.join(self.jars, jar, 'data')
        if not os.path.isdir(base):
            return
        for ns in os.listdir(base):
            for rel, p in walk(os.path.join(base, ns, 'recipe')):
                d, err = try_load(p)
                self.recipes['%s:%s' % (ns, rel[:-5])] = (jar, d)

    def _weapon_attributes(self, jar):
        base = os.path.join(self.jars, jar, 'data')
        if not os.path.isdir(base):
            return
        for ns in os.listdir(base):
            for rel, p in walk(os.path.join(base, ns, 'weapon_attributes')):
                self.weapon_attributes['%s:%s' % (ns, rel[:-5])] = p

    def has_item(self, rid, extra=None):
        ns, path = rid.split(':', 1)
        if extra and rid in extra:
            return True
        if ns == 'minecraft' and path == 'air':
            return True
        return path in self.items.get(ns, ())

    def has_tag(self, tid, extra=None):
        if extra and tid in extra:
            return True
        return tid in self.tags

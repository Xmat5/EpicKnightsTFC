import collections
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from common import Registry, load, walk, ALL_METAL_PREFIXES

JARS = sys.argv[1]
PROJ = sys.argv[2]
OUT = os.path.join(PROJ, 'src', 'generated', 'resources')
ROOTS = [OUT, os.path.join(OUT, 'datapacks', 'addon')]

MODS = [('magistuarmory', 'ek', 'Epic Knights 10.17'), ('antiquelegacy', 'al', 'Antique Legacy 1.14'), ('magistuarmoryaddon', 'addon', 'Epic Knights: Addon 2.5')]

NATURAL = {
    'minecraft:feather', 'minecraft:leather', 'minecraft:goat_horn', 'minecraft:stick', 'minecraft:black_dye', 'minecraft:white_dye',
    'minecraft:red_dye', 'minecraft:green_dye', 'minecraft:brown_dye', 'minecraft:blue_dye', 'minecraft:yellow_dye', 'minecraft:bone',
    'minecraft:string', 'antiquelegacy:weathered_eagle_standard', 'minecraft:cyan_dye',
}

reg = Registry(JARS)
rules = load(os.path.join(PROJ, 'build', 'rules-decisions.json'))
decisions = dict(rules['decisions'])
addon_path = os.path.join(PROJ, 'build', 'addon-decisions.json')
if os.path.exists(addon_path):
    decisions.update(load(addon_path)['decisions'])


def result_id(d):
    r = d.get('result') if isinstance(d, dict) else None
    if r is None and isinstance(d, dict):
        r = d.get('output_item') or d.get('result_item')
    if isinstance(r, str):
        return r
    if isinstance(r, dict):
        st = r.get('stack', r)
        return st.get('id') or st.get('item') if isinstance(st, dict) else None
    return None


def ingredients(x, acc):
    if isinstance(x, list):
        for e in x:
            ingredients(e, acc)
    elif isinstance(x, dict):
        if 'item' in x:
            acc.add(x['item'])
        if 'tag' in x:
            acc.add('#' + x['tag'])
        for k in ('children', 'ingredient', 'base', 'addition', 'template', 'first_input', 'second_input', 'input_item', 'ingredients'):
            if k in x:
                ingredients(x[k], acc)
        if 'key' in x:
            ingredients(list(x['key'].values()), acc)
    return acc


def is_off(d):
    return d.get('neoforge:conditions') == [{'type': 'neoforge:false'}]


active = []
for root in ROOTS:
    for rel, p in walk(os.path.join(root, 'data')):
        parts = rel.split('/')
        if len(parts) > 2 and parts[1] == 'recipe':
            d = load(p)
            if not is_off(d):
                active.append(('%s:%s' % (parts[0], '/'.join(parts[2:])[:-5]), d))
overridden = {k for k, d in active}
for key, (jar, d) in reg.recipes.items():
    if d is None or key in overridden:
        continue
    if key in decisions and decisions[key]['status'] == 'off':
        continue
    if jar in ('ek', 'al', 'addon') and key.split(':')[0] in ('magistuarmory', 'antiquelegacy', 'magistuarmoryaddon') and key not in decisions:
        continue
    active.append((key, d))

made = collections.defaultdict(list)
for key, d in active:
    r = result_id(d)
    if r:
        made[r].append(key)


def tag_members(tag, seen=None):
    seen = seen or set()
    if tag in seen:
        return set()
    seen.add(tag)
    out = set()
    vals = list(reg.tags.get(tag, []))
    for root in ROOTS:
        ns, path = tag.split(':', 1)
        p = os.path.join(root, 'data', ns, 'tags', 'item', path + '.json')
        if os.path.exists(p):
            vals += load(p).get('values', [])
    for v in vals:
        v = v['id'] if isinstance(v, dict) else v
        if v.startswith('#'):
            out |= tag_members(v[1:], seen)
        else:
            out.add(v)
    return out


def obtainable(i):
    if i in NATURAL or i in made:
        return True
    ns = i.split(':')[0]
    return ns in ('tfc',) and i in {'tfc:' + x for x in reg.items.get('tfc', ())}


def lang_items(jar, ns):
    p = os.path.join(JARS, jar, 'assets', ns, 'lang', 'en_us.json')
    out = set()
    if os.path.exists(p):
        for k in load(p):
            m = re.match(r'item\.%s\.([a-z0-9_]+)$' % ns, k)
            if m:
                out.add('%s:%s' % (ns, m.group(1)))
    return out


def group_key(item):
    name = item.split(':')[1]
    for m in ALL_METAL_PREFIXES:
        if name.startswith(m + '_'):
            return m
    return 'other'


def main():
    lines = ['# Recipe audit', '',
             'Every Epic Knights, Antique Legacy and Epic Knights: Addon recipe, and what Epic Knights TFC does with it.', '',
             '- **off**: turned off. Metal gear is made the TFC way, or the item is not obtainable, as in the original.',
             '- **kept**: left as the mod ships it.',
             '- **replaced**: turned off and made another way by this mod, or overridden with a TFC version.', '']
    review = []
    for ns, jar, title in MODS:
        keys = sorted(k for k, (j, d) in reg.recipes.items() if j == jar and k.split(':')[0] in ('magistuarmory', 'antiquelegacy', 'magistuarmoryaddon'))
        if not keys:
            continue
        counts = collections.Counter(decisions.get(k, {'status': 'REVIEW'})['status'] for k in keys)
        lines += ['## %s (%d recipes: %s)' % (title, len(keys), ', '.join('%d %s' % (counts[s], s) for s in ('off', 'kept', 'replaced', 'REVIEW') if counts[s])), '']
        for status in ('replaced', 'kept', 'off', 'REVIEW'):
            by_reason = collections.defaultdict(list)
            for k in keys:
                dec = decisions.get(k, {'status': 'REVIEW', 'reason': 'no decision'})
                if dec['status'] == status:
                    by_reason[dec['reason']].append(k)
            if not by_reason:
                continue
            lines += ['### %s' % status.capitalize(), '']
            for reason, ks in sorted(by_reason.items(), key=lambda x: -len(x[1])):
                lines.append('- **%s** (%d): %s' % (reason[0].upper() + reason[1:], len(ks), ', '.join('`%s`' % k for k in ks)))
            lines.append('')
    for key, src in active:
        ns = key.split(':')[0]
        if ns in ('tfc', 'minecraft', 'c'):
            continue
        if ns in ('magistuarmory', 'antiquelegacy', 'magistuarmoryaddon') and key not in overridden and decisions.get(key, {}).get('status') != 'kept':
            continue
        for i in sorted(ingredients(src, set())):
            if i.startswith('#'):
                members = tag_members(i[1:])
                if members and not any(obtainable(m) for m in members):
                    review.append(('tag `%s`, and none of its items has a recipe here' % i, key))
            elif not obtainable(i):
                review.append(('`%s`, which has no recipe here' % i, key))
    lines += ['## Items with no recipe', '',
              'These items have no active recipe in a pack with this mod. Most are metals TFC does not have or that the original also left out (wood, stone, gold, diamond, netherite, tin, silver gear). Listed for review, not as errors. Loot, villager trades and other non-recipe sources are not checked.', '']
    for ns, jar, title in MODS:
        items = sorted(i for i in lang_items(jar, ns) if i not in made)
        if not items:
            continue
        groups = collections.defaultdict(list)
        for i in items:
            groups[group_key(i)].append(i.split(':')[1])
        lines += ['### %s (%d)' % (title, len(items)), '']
        for g in sorted(groups, key=lambda x: (x == 'other', x)):
            lines.append('- **%s** (%d): %s' % (g, len(groups[g]), ', '.join(groups[g])))
        lines.append('')
    if review:
        lines += ['## Ingredients to check', '', 'Kept or replaced recipes that use an ingredient with no recipe here. Natural drops (feathers, leather, dyes and so on) are already left out.', '']
        grouped = collections.defaultdict(set)
        for what, key in review:
            grouped[what].add(key)
        for what in sorted(grouped):
            ks = sorted(grouped[what])
            lines.append('- %s (%d recipe%s): %s' % (what[0].upper() + what[1:], len(ks), '' if len(ks) == 1 else 's', ', '.join('`%s`' % k for k in ks)))
        lines.append('')
    os.makedirs(os.path.join(PROJ, 'docs'), exist_ok=True)
    with open(os.path.join(PROJ, 'docs', 'recipe-audit.md'), 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(lines))
    print('audit written; review items:', len(set(review)))
    counts = collections.Counter(w for w, k in set(review))
    for w, n in sorted(counts.items()):
        print('   %4d  %s' % (n, w))


if __name__ == '__main__':
    main()

import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from common import NEW, Registry, dump, load, walk

JARS = sys.argv[1]
PROJ = sys.argv[2]
OUT = os.path.join(PROJ, 'src', 'generated', 'resources')
DATA = os.path.join(OUT, 'data')

reg = Registry(JARS)
decisions = {}
added = []

WEAPON_ROUTES = [
    {
        'target': 'magistuarmory:messer_sword',
        'part': NEW + ':iron_messer_sword_blade',
        'part_name': 'Wrought Iron Messer Blade',
        'from_weapon': 'magistuarmory:iron_shortsword',
        'from_part': NEW + ':iron_short_sword_blade',
        'paths': [('short_sword_blade', 'messer_sword_blade'), ('shortsword_blade', 'messer_sword_blade'), ('shortsword', 'messer_sword')],
        'why': 'closest original weapon: the short sword (a one-handed blade on a hilt)',
    },
    {
        'target': 'magistuarmory:barbedclub',
        'part': NEW + ':steel_barbed_club_head',
        'part_name': '§eSteel Barbed Club Head',
        'from_weapon': 'magistuarmory:steel_morgenstern',
        'from_part': NEW + ':steel_morningstar_head',
        'paths': [('morningstar_head', 'barbed_club_head'), ('morningstar', 'barbed_club')],
        'why': 'closest original weapon: the morningstar (a spiked head on a handle)',
    },
    {
        'target': 'magistuarmory:pitchfork',
        'part': NEW + ':steel_pitchfork_head',
        'part_name': '§eSteel Pitchfork Head',
        'from_weapon': 'magistuarmory:steel_ranseur',
        'from_part': NEW + ':steel_ranseur_head',
        'paths': [('ranseur_head', 'pitchfork_head'), ('ranseur', 'pitchfork')],
        'why': 'closest original weapon: the ranseur (a pronged head on a pole)',
    },
]

ARMOR_ROUTES = [
    {'recipe': 'magistuarmory:crusader_chestplate', 'base_key': 'c', 'data_from': 'magistuarmory:platemail_chestplate', 'paths': [('platemail/chestplate', 'crusader/chestplate')]},
    {'recipe': 'magistuarmory:wingedhussar_chestplate', 'base_key': 'c', 'data_from': 'magistuarmory:halfarmor_chestplate', 'paths': [('half_armor/chestplate', 'winged_hussar/chestplate')], 'swap': {'minecraft:rabbit_hide': 'tfc:small_raw_hide'}},
    {'recipe': 'magistuarmory:face_helmet', 'base_key': 's', 'data_from': None, 'paths': []},
]

ROUTE_PLACEHOLDERS = [
    {'target': 'iron_messer_sword_blade', 'source': 'epicknightstfc:item/iron_kopis_blade', 'mode': 'copy', 'note': 'no messer blade exists in any metal; closest shape is the kopis blade, a curved single-edged blade'},
    {'target': 'steel_barbed_club_head', 'source': 'epicknightstfc:item/steel_morningstar_head', 'mode': 'copy', 'note': 'no barbed club head exists in any metal; closest shape is the morningstar head'},
    {'target': 'steel_pitchfork_head', 'source': 'epicknightstfc:item/iron_retiarius_head', 'mode': 'recolour', 'to': 'steel', 'note': 'no pitchfork head exists in any metal; recoloured from the iron retiarius head, the closest shape (a pronged fork)'},
]


def decide(key, status, reason):
    decisions[key] = {'status': status, 'reason': reason}


def disable(key, reason, status='off'):
    ns, path = key.split(':', 1)
    dump(os.path.join(DATA, ns, 'recipe', path + '.json'), {'neoforge:conditions': [{'type': 'neoforge:false'}]})
    decide(key, status, reason)


def all_generated():
    for rel, p in walk(DATA):
        yield rel, p


def produced_ids():
    s = set()
    for rel, p in all_generated():
        parts = rel.split('/')
        if parts[1] != 'recipe':
            continue
        d = load(p)
        r = d.get('result')
        if isinstance(r, dict):
            st = r.get('stack', r)
            if isinstance(st, dict) and 'id' in st:
                s.add(st['id'])
    return s


def is_disabled_file(p):
    return load(p).get('neoforge:conditions') == [{'type': 'neoforge:false'}]


def generated_override(key):
    ns, path = key.split(':', 1)
    p = os.path.join(DATA, ns, 'recipe', path + '.json')
    return p if os.path.exists(p) else None


def result_id(d):
    r = d.get('result') if isinstance(d, dict) else None
    if isinstance(r, str):
        return r
    if isinstance(r, dict):
        return r.get('id') or r.get('item')
    return None


def sub_path(rel, paths):
    out = rel
    for a, b in paths:
        if a in out:
            out = out.replace(a, b)
            break
    return out


def clone_data(mapping, paths, with_recipes, label):
    made = []
    for rel, p in list(all_generated()):
        parts = rel.split('/')
        if parts[0] != NEW or parts[1] not in ('recipe', 'tfc'):
            continue
        d = load(p)
        text = json.dumps(d)
        hit = [o for o in mapping if '"%s"' % o in text]
        if not hit:
            continue
        typ = d.get('type', '')
        if parts[1] == 'recipe':
            if typ == 'tfc:heating':
                ing = d.get('ingredient', {})
                if ing.get('item') not in mapping:
                    continue
            elif with_recipes and typ in ('tfc:anvil', 'tfc:advanced_shaped_crafting', 'tfc:welding', 'minecraft:crafting_shaped'):
                st = d['result'].get('stack', d['result'])
                if st.get('id') not in mapping:
                    continue
            else:
                continue
        else:
            ing = d.get('ingredient')
            if not isinstance(ing, dict) or ing.get('item') not in mapping:
                continue
        new_text = text
        for o, n in mapping.items():
            new_text = new_text.replace('"%s"' % o, '"%s"' % n)
        new_rel = sub_path(rel, paths)
        if new_rel == rel:
            raise SystemExit('route %s: no path substitution for %s' % (label, rel))
        dst = os.path.join(DATA, new_rel)
        if os.path.exists(dst):
            raise SystemExit('route %s: %s already exists' % (label, new_rel))
        dump(dst, json.loads(new_text))
        made.append(new_rel)
    return made


def append_to_tags(src, new):
    for rel, p in list(all_generated()):
        parts = rel.split('/')
        if len(parts) < 4 or parts[1] != 'tags' or parts[2] != 'item':
            continue
        d = load(p)
        if src in d.get('values', []) and new not in d['values']:
            d['values'].append(new)
            dump(p, d)
            added.append('tag %s:%s += %s' % (parts[0], '/'.join(parts[3:])[:-5], new))


def add_part_assets(part_id, name):
    path = part_id.split(':', 1)[1]
    dump(os.path.join(OUT, 'assets', NEW, 'models', 'item', path + '.json'), {'parent': 'item/generated', 'textures': {'layer0': '%s:item/%s' % (NEW, path)}})
    lang = os.path.join(OUT, 'assets', NEW, 'lang', 'en_us.json')
    d = load(lang)
    d['item.%s.%s' % (NEW, path)] = name
    dump(lang, d)


def template_names():
    path = os.path.join(OUT, 'assets', NEW, 'lang', 'en_us.json')
    d = load(path)
    for k in list(d):
        m = re.match(r'%s\.([a-z_]+)_gilding_template\.ingredients$' % NEW, k)
        key = 'item.%s.%s_gilding_template' % (NEW, m.group(1)) if m else None
        if key and key not in d:
            d[key] = '%s Gilding Template' % m.group(1).replace('_', ' ').title()
            added.append('lang %s' % key)
    dump(path, d)


def weapon_routes():
    for r in WEAPON_ROUTES:
        mapping = {r['from_weapon']: r['target'], r['from_part']: r['part']}
        made = clone_data(mapping, r['paths'], True, r['target'])
        for kind in ('/anvil/', '/crafting/', '/heating/', '/item_heat/', '/item_size/'):
            if not any(kind in m for m in made):
                raise SystemExit('route %s: nothing cloned for %s' % (r['target'], kind))
        append_to_tags(r['from_weapon'], r['target'])
        add_part_assets(r['part'], r['part_name'])
        disable(r['target'], 'made from raw metal on the crafting table; now a forged %s on a hilt or pole (%s)' % (r['part'].split(':')[1], r['why']), 'replaced')
        added.extend('%s (route for %s)' % (m, r['target']) for m in made)


def armor_routes():
    for r in ARMOR_ROUTES:
        jar, src = reg.recipes[r['recipe']]
        pattern = src['pattern']
        row = next(i for i, line in enumerate(pattern) if r['base_key'] in line)
        col = pattern[row].index(r['base_key'])
        key = {}
        for k, v in src['key'].items():
            if isinstance(v, dict) and v.get('item') in r.get('swap', {}):
                v = {'item': r['swap'][v['item']]}
            key[k] = v
        res = result_id(src)
        recipe = {
            'type': 'tfc:advanced_shaped_crafting',
            'pattern': pattern,
            'key': key,
            'result': {'modifiers': [{'type': 'tfc:copy_forging_bonus'}], 'stack': {'count': 1, 'id': res}},
            'input_row': row,
            'input_column': col,
        }
        name = res.split(':')[1]
        rel = '%s/recipe/crafting/armor/upgrades/%s.json' % (NEW, name)
        dump(os.path.join(DATA, rel), recipe)
        added.append(rel)
        swaps = ', '.join('%s for %s' % (b, a) for a, b in r.get('swap', {}).items())
        reason = 'same shape as a TFC advanced recipe that keeps the forging bonus of the %s' % key[r['base_key']]['item'].split(':')[1]
        if swaps:
            reason += '; uses %s' % swaps
        if r['data_from']:
            made = clone_data({r['data_from']: res}, r['paths'], False, res)
            added.extend('%s (melting, heat and size for %s)' % (m, res) for m in made)
            reason += '; melting, heat and size copied from the %s' % r['data_from'].split(':')[1]
        disable(r['recipe'], reason, 'replaced')


def brigandine_data():
    item = 'magistuarmory:brigandine_chestplate'
    base = os.path.join(DATA, NEW)
    dump(os.path.join(base, 'recipe', 'heating', 'armor', 'brigandine', 'chestplate.json'), {'type': 'tfc:heating', 'ingredient': {'item': item}, 'result_fluid': {'amount': 200, 'id': 'tfc:metal/steel'}, 'temperature': 1540.0})
    plate = load(os.path.join(base, 'tfc', 'item_heat', 'steel_plate.json'))
    dump(os.path.join(base, 'tfc', 'item_heat', 'armor', 'brigandine', 'chestplate.json'), {'ingredient': {'item': item}, 'heat_capacity': round(plate['heat_capacity'] * 2, 3), 'forging_temperature': plate['forging_temperature'], 'welding_temperature': plate['welding_temperature']})
    size = load(os.path.join(base, 'tfc', 'item_size', 'lamellar', 'chestplate.json'))
    dump(os.path.join(base, 'tfc', 'item_size', 'brigandine', 'chestplate.json'), {'ingredient': {'item': item}, 'size': size['size'], 'weight': size['weight']})
    added.append('brigandine chestplate: melts into 200 mB steel (its 2 steel plates), heat from 2 steel plates, size from the lamellar chestplate')


def missing_part_routes():
    for metal in ('bronze', 'bismuth_bronze', 'black_bronze'):
        for armor in ('bell_cuirass', 'muscle_cuirass'):
            for part, tag in (('upper_part', 'c:sheets/%s' % metal), ('lower_part', 'c:double_sheets/%s' % metal)):
                item = '%s:%s_%s_%s' % (NEW, metal, armor, part)
                rel = '%s/recipe/anvil/armor/antique_%s/%s_%s_%s_anvil.json' % (NEW, metal, metal, armor, part)
                dump(os.path.join(DATA, rel), {'type': 'tfc:anvil', 'ingredient': {'tag': tag}, 'result': {'count': 1, 'id': item}, 'tier': 2, 'rules': ['hit_last', 'hit_second_last', 'upset_third_last'], 'apply_bonus': True})
                added.append('%s (the original has no recipe for %s, so its cuirass could not be made)' % (rel, item))


WELD_ROUTES = [
    {'recipe': 'magistuarmory:cuirassier_helmet', 'first': NEW + ':halfarmor_helmet_unfinished', 'second': 'tfc:metal/double_ingot/steel', 'data_from': 'magistuarmory:barbute', 'paths': [('half_armor/barbute', 'cuirassier/helmet')], 'why': 'welded like the barbute (unfinished half armor helmet), with a steel double ingot in place of the sheet so the two recipes differ'},
    {'recipe': 'magistuarmory:cuirassier_chestplate', 'first': NEW + ':halfarmor_chestplate_unfinished', 'second': 'tfc:metal/sheet/steel', 'data_from': 'magistuarmory:halfarmor_chestplate', 'paths': [('half_armor/chestplate', 'cuirassier/chestplate')], 'why': 'welded like the half armor chestplate (unfinished half armor chestplate), with a steel sheet in place of the shoulder pads'},
]


def weld_routes():
    for r in WELD_ROUTES:
        res = r['recipe']
        name = res.split(':')[1]
        rel = '%s/recipe/welding/armor/cuirassier/%s.json' % (NEW, name.replace('cuirassier_', ''))
        dump(os.path.join(DATA, rel), {'type': 'tfc:welding', 'first_input': {'item': r['first']}, 'second_input': {'item': r['second']}, 'tier': 4, 'result': {'count': 1, 'id': res}, 'bonus': 'copy_worst'})
        added.append(rel)
        made = clone_data({r['data_from']: res}, r['paths'], False, res)
        added.extend('%s (melting, heat and size for %s)' % (m, res) for m in made)
        disable(res, 'turned off by the original with no other way to make it; now %s; melting, heat and size copied from the %s' % (r['why'], r['data_from'].split(':')[1]), 'replaced')


KEEP = [
    (r'^magistuarmory:(heraldry_recipes|decoration_remove_recipes|armor_decoration_recipes)$', 'heraldry and decoration add/remove handling'),
    (r'^magistuarmory:(gilding|darkening)_template(_copy)?$', 'template, kept as in the original'),
    (r'^magistuarmory:(hilt|pole|blacksmith_hammer)$', 'kept as in the original'),
    (r'^magistuarmory:(noble_sword|ceremonial_boots|ceremonial_chestplate|ceremonialarmet)$', 'gilding on the smithing table, the same route the original uses for its own gilded armor (template plus a TFC ingot on a TFC-made base); the base keeps its forging bonus'),
    (r'^magistuarmory:brigandine_cheatplate$', 'made from anvil-forged steel plates and leather, like the original\'s crusader boots; melting, heat and size data added'),
    (r'^magistuarmory:lamellar_(rows|chestplate)$', 'made from anvil-forged small steel plates, the route the original already uses (it ships melting and heat data for both)'),
    (r'^magistuarmory:cuirassier_(boots|leggings)$', 'leather and cloth armor, no metal'),
    (r'^magistuarmory:.*(decoration|plume).*$', 'decoration'),
]


def rule_pass():
    produced = produced_ids()
    for key, (jar, d) in sorted(reg.recipes.items()):
        ns = key.split(':')[0]
        if jar not in ('ek', 'al') or ns not in ('magistuarmory', 'antiquelegacy'):
            continue
        if key in decisions:
            continue
        p = generated_override(key)
        if p:
            if is_disabled_file(p):
                decide(key, 'off', 'turned off by the original')
            else:
                decide(key, 'replaced', 'the original\'s TFC version of this recipe')
            continue
        if d is None:
            decide(key, 'kept', 'unreadable in the jar, left alone')
            continue
        t = d.get('type', '')
        res = result_id(d) or ''
        text = json.dumps(d)
        name = key.split(':', 1)[1]
        if 'netherite_upgrade_smithing_template' in text or 'minecraft:netherite_ingot' in text:
            if res.endswith('flamebladedsword') and not res.startswith('magistuarmory:netherite'):
                route = 'the original\'s forged blade route' if res in produced else 'none (no %s weapon has a TFC route)' % res.split(':')[1].split('_')[0]
                disable(key, 'vanilla smithing with blaze powder and a netherite template; TFC route: %s' % route)
            elif 'maximilan' in name or 'maximilian' in name:
                disable(key, 'vanilla smithing with blaze powder and a netherite template; TFC route: the original\'s welded Maximilian parts')
            else:
                disable(key, 'netherite smithing')
            continue
        if t in ('minecraft:blasting', 'minecraft:smelting'):
            disable(key, 'makes metal in a vanilla furnace instead of the TFC way')
            continue
        if name in ('steel_ingot_to_steel_nuggets', 'steel_nuggets_to_steel_ingot'):
            disable(key, 'Epic Knights steel ingot and nugget crafting; steel comes from TFC')
            continue
        if res in produced:
            disable(key, 'has a TFC route in this mod')
            continue
        kept = False
        for pat, why in KEEP:
            if re.match(pat, key):
                decide(key, 'kept', why)
                kept = True
                break
        if not kept:
            decide(key, 'REVIEW', 'no rule matched')


def write_placeholders():
    path = os.path.join(PROJ, 'datagen', 'placeholders.json')
    d = load(path) if os.path.exists(path) else []
    d = [x for x in d if x['target'] not in {r['target'] for r in ROUTE_PLACEHOLDERS}] + ROUTE_PLACEHOLDERS
    dump(path, d)


def main():
    weapon_routes()
    armor_routes()
    brigandine_data()
    missing_part_routes()
    weld_routes()
    rule_pass()
    template_names()
    write_placeholders()
    dump(os.path.join(PROJ, 'build', 'rules-decisions.json'), {'decisions': decisions, 'added': added})
    counts = {}
    for v in decisions.values():
        counts[v['status']] = counts.get(v['status'], 0) + 1
    print('decisions', counts, 'added files', len(added))
    for k, v in sorted(decisions.items()):
        if v['status'] == 'REVIEW':
            print('REVIEW', k)


if __name__ == '__main__':
    main()

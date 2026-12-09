import collections
import json
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from common import OLD, NEW, Registry, dump, load, try_load, walk, strip_metal

ORIG = sys.argv[1]
JARS = sys.argv[2]
PROJ = sys.argv[3]
OUT = os.path.join(PROJ, 'src', 'generated', 'resources')
PACK = os.path.join(OUT, 'resourcepacks', 'overrides')
GATED_ROOTS = {'magistuarmoryaddon': os.path.join(OUT, 'datapacks', 'addon')}
REMOVED = 'platinum'
PATTERN_SOURCES = (('ek', 'magistuarmory'), ('al', 'antiquelegacy'))

TAG_RENAMES = {
    'forge:string': 'c:strings',
    'forge:leather': 'c:leathers',
    'forge:feathers': 'c:feathers',
    'forge:rods/wooden': 'c:rods/wooden',
}

ID_RENAMES = {
    'antiquelegacy:bronze_scale_thorax': 'antiquelegacy:scale_thorax',
    'magistuarmory:two-headed_eagle_pattern': 'magistuarmory:two_headed_eagle_pattern',
}

DEAD_ITEMS = {
    NEW + ':black_steel_steel_chainmail',
    NEW + ':black_steel_steel_ring',
    NEW + ':iron_celtic_sword_hilt',
}

DROPPED_TAGS = {'tfc:flowers'}

TAG_VALUE_RENAMES = {'#tfc:makes_%s_dye' % c: '#minecraft:flowers' for c in ('white', 'light_gray', 'red', 'orange', 'yellow', 'lime', 'green', 'blue', 'light_blue', 'purple', 'magenta', 'pink')}

TFC_DIRS = {'item_heats': 'item_heat', 'item_sizes': 'item_size', 'item_damage_resistances': 'item_damage_resistance'}
RESIST_EXTRA = {
    'crusader.json': ['magistuarmory:crusader_boots'],
    'cuirass.json': ['magistuarmory:cuirassier_leggings', 'magistuarmory:cuirassier_boots'],
    'platemail_armor.json': ['magistuarmory:platemail_boots'],
    'bronze_armor.json': ['antiquelegacy:scythian_attic_helmet', 'antiquelegacy:weathered_corinthian_helmet'],
    'bismuth_bronze_armor.json': ['epicknightstfc:bismuth_bronze_officer_squamata', 'epicknightstfc:bismuth_bronze_scythian_attic_helmet'],
    'black_bronze_armor.json': ['epicknightstfc:black_bronze_officer_squamata', 'epicknightstfc:black_bronze_scythian_attic_helmet'],
}

BC_WEAPONS = {
    'ahlspiess': 'magistuarmory:iron_ahlspiess',
    'bastard_sword': 'magistuarmory:iron_bastardsword',
    'claymore': 'magistuarmory:iron_claymore',
    'concave_edged_halberd': 'magistuarmory:iron_concavehalberd',
    'estoc': 'magistuarmory:iron_estoc',
    'flail': 'magistuarmory:iron_chainmorgenstern',
    'flame_bladed_sword': 'magistuarmory:iron_flamebladedsword',
    'giant_lance': 'magistuarmory:iron_chivalrylance',
    'guisarme': 'magistuarmory:iron_guisarme',
    'heavy_mace': 'magistuarmory:iron_heavymace',
    'heavy_war_hammer': 'magistuarmory:iron_heavywarhammer',
    'katzbalger': 'magistuarmory:iron_katzbalger',
    'lochaber_axe': 'magistuarmory:iron_lochaberaxe',
    'lucerne_hammer': 'magistuarmory:iron_lucernhammer',
    'morningstar': 'magistuarmory:iron_morgenstern',
    'pike': 'magistuarmory:iron_pike',
    'ranseur': 'magistuarmory:iron_ranseur',
    'short_sword': 'magistuarmory:iron_shortsword',
    'stiletto': 'magistuarmory:iron_stylet',
    'zweihander': 'magistuarmory:iron_zweihander',
}
for w in ('antique_dagger', 'antique_spear', 'antique_sword', 'celtic_sword', 'doru', 'early_spatha', 'gladiator_sword', 'gladius', 'kopis', 'republic_gladius', 'retiarius', 'rhomphaia', 'sarissa', 'sica', 'single_edged_sword', 'spatha', 'triarii_spear', 'xiphos'):
    BC_WEAPONS[w] = 'antiquelegacy:iron_' + w

reg = Registry(JARS)
notes = collections.defaultdict(list)
refs_items = collections.defaultdict(set)
refs_tags = collections.defaultdict(set)
produced = collections.defaultdict(set)
written = {}
our_items = set()
cur = {'items': set(), 'tags': set()}


def note(kind, msg):
    notes[kind].append(msg)


def begin():
    cur['items'] = set()
    cur['tags'] = set()


def gate_of_ref(ref):
    if ref.startswith('magistuarmoryaddon:'):
        return 'magistuarmoryaddon'
    return None


def gate():
    gates = {g for g in (gate_of_ref(r) for r in cur['items'] | cur['tags']) if g}
    if len(gates) > 1:
        note('multi-gate', str(sorted(gates)))
    return sorted(gates)[0] if gates else None


def conv_id(i, where):
    i = ID_RENAMES.get(i, i)
    if i.startswith(OLD + ':'):
        i = NEW + ':' + i[len(OLD) + 1:]
    refs_items[i].add(where)
    cur['items'].add(i)
    return i


def conv_tag(t, where):
    t = TAG_RENAMES.get(t, t)
    ns, path = t.split(':', 1)
    if ns == 'forge':
        t = 'c:' + path
    elif ns == OLD:
        t = NEW + ':' + path
    refs_tags[t].add(where)
    cur['tags'].add(t)
    return t


def conv_ing(x, where):
    if isinstance(x, list):
        return [conv_ing(e, where) for e in x]
    out = {}
    for k, v in x.items():
        if k == 'item':
            out['item'] = conv_id(v, where)
        elif k == 'tag':
            out['tag'] = conv_tag(v, where)
        else:
            note('ingredient-unknown-key', '%s: %s' % (where, x))
            out[k] = v
    return out


def conv_stack(x, where):
    if 'item' not in x:
        note('result-shape', '%s: %s' % (where, x))
        return x
    nbt = x.get('nbt')
    if nbt not in (None, {}, ''):
        note('result-nbt', '%s: %s' % (where, x))
    i = conv_id(x['item'], where)
    produced[i].add(where)
    return {'count': x.get('count', 1), 'id': i}


def conv_provider(x, where):
    if 'stack' in x or 'modifiers' in x:
        mods = [{'type': m} if isinstance(m, str) else m for m in x.get('modifiers', [])]
        st = conv_stack(x['stack'], where) if 'stack' in x else None
        if not mods:
            return st
        out = {'modifiers': mods}
        if st is not None:
            out['stack'] = st
        return out
    return conv_stack(x, where)


def conv_fluid_out(x):
    return {'amount': x['amount'], 'id': x['fluid']}


def disabled():
    return {'neoforge:conditions': [{'type': 'neoforge:false'}]}


def is_disable(d):
    c = d.get('conditions')
    return isinstance(c, list) and len(c) == 1 and c[0].get('type') == 'forge:false' and len([k for k in d if k != '__comment__']) == 1


def extra_keys(d, known, where):
    for k in d:
        if k not in known and k != '__comment__':
            note('unhandled-key', '%s: %s' % (where, k))


def conv_recipe(d, where):
    t = d.get('type')
    o = {}
    if t == 'tfc:anvil':
        extra_keys(d, ('type', 'input', 'result', 'tier', 'rules', 'apply_forging_bonus'), where)
        o['type'] = t
        o['ingredient'] = conv_ing(d['input'], where)
        o['result'] = conv_provider(d['result'], where)
        if 'tier' in d:
            o['tier'] = d['tier']
        o['rules'] = d['rules']
        if d.get('apply_forging_bonus'):
            o['apply_bonus'] = True
    elif t == 'tfc:heating':
        extra_keys(d, ('type', 'ingredient', 'result_fluid', 'result_item', 'temperature', 'use_durability'), where)
        o['type'] = t
        o['ingredient'] = conv_ing(d['ingredient'], where)
        if 'result_fluid' in d:
            o['result_fluid'] = conv_fluid_out(d['result_fluid'])
        if 'result_item' in d:
            o['result_item'] = conv_provider(d['result_item'], where)
        o['temperature'] = float(d['temperature'])
        if d.get('use_durability'):
            o['use_durability'] = True
    elif t in ('tfc:welding', OLD + ':welding'):
        extra_keys(d, ('type', 'first_input', 'second_input', 'tier', 'result', 'combine_forging_bonus'), where)
        o['type'] = 'tfc:welding'
        o['first_input'] = conv_ing(d['first_input'], where)
        o['second_input'] = conv_ing(d['second_input'], where)
        if 'tier' in d:
            o['tier'] = d['tier']
        o['result'] = conv_provider(d['result'], where)
        if d.get('combine_forging_bonus'):
            o['bonus'] = 'copy_best' if t == OLD + ':welding' else 'copy_worst'
    elif t == 'tfc:advanced_shaped_crafting':
        extra_keys(d, ('type', 'pattern', 'key', 'result', 'input_row', 'input_column'), where)
        o['type'] = t
        o['pattern'] = d['pattern']
        o['key'] = {k: conv_ing(v, where) for k, v in d['key'].items()}
        o['result'] = conv_provider(d['result'], where)
        for k in ('input_row', 'input_column'):
            if k in d:
                o[k] = d[k]
    elif t == 'minecraft:crafting_shaped':
        extra_keys(d, ('type', 'pattern', 'key', 'result', 'group', 'category'), where)
        o['type'] = t
        o['category'] = d.get('category', 'misc')
        o['pattern'] = d['pattern']
        o['key'] = {k: conv_ing(v, where) for k, v in d['key'].items()}
        o['result'] = conv_stack(d['result'], where)
    elif t == 'minecraft:crafting_shapeless':
        extra_keys(d, ('type', 'ingredients', 'result', 'group', 'category'), where)
        o['type'] = t
        o['category'] = d.get('category', 'misc')
        o['ingredients'] = [conv_ing(v, where) for v in d['ingredients']]
        o['result'] = conv_stack(d['result'], where)
    elif t == 'tfc:damage_inputs_shapeless_crafting':
        inner = d['recipe']
        o['type'] = 'minecraft:crafting_shapeless'
        o['category'] = 'misc'
        o['ingredients'] = [conv_ing(v, where) for v in inner['ingredients']]
        o['result'] = conv_stack(inner['result'], where)
        note('damage-inputs-to-shapeless', '%s (inputs are not damageable, so a plain shapeless recipe behaves the same)' % where)
    elif t == 'minecraft:smithing_transform':
        extra_keys(d, ('type', 'template', 'base', 'addition', 'result'), where)
        o['type'] = t
        o['template'] = conv_ing(d['template'], where)
        o['base'] = conv_ing(d['base'], where)
        o['addition'] = conv_ing(d['addition'], where)
        o['result'] = conv_stack(d['result'], where)
    elif t == 'tfc:sewing':
        extra_keys(d, ('type', 'stitches', 'squares', 'result'), where)
        o['type'] = t
        st = d['stitches']
        sq = d['squares']
        if len(st) != 45 or len(sq) != 32:
            note('sewing-size', where)
        o['stitches'] = [''.join('#' if st[r * 9 + c] else ' ' for c in range(9)) for r in range(5)]
        o['squares'] = [''.join({0: 'B', 1: 'W', -1: ' '}[sq[r * 8 + c]] for c in range(8)) for r in range(4)]
        o['result'] = conv_stack(d['result'], where)
    elif t == 'tfc:barrel_sealed':
        extra_keys(d, ('type', 'input_item', 'input_fluid', 'output_item', 'output_fluid', 'duration'), where)
        o['type'] = t
        if 'input_item' in d:
            ii = d['input_item']
            ing = conv_ing(ii['ingredient'], where)
            if isinstance(ing, list):
                ing = {'type': 'neoforge:compound', 'children': ing}
            o['input_item'] = dict(ing, count=ii.get('count', 1))
        if 'input_fluid' in d:
            o['input_fluid'] = {'amount': d['input_fluid']['amount'], 'fluid': d['input_fluid']['ingredient']}
        if 'output_item' in d:
            o['output_item'] = conv_provider(d['output_item'], where)
        if 'output_fluid' in d:
            o['output_fluid'] = conv_fluid_out(d['output_fluid'])
        o['duration'] = d['duration']
    elif t == 'tfc:knapping':
        extra_keys(d, ('type', 'knapping_type', 'pattern', 'outside_slot_required', 'result'), where)
        o['type'] = t
        o['knapping_type'] = d['knapping_type']
        rows = d['pattern']
        width = max(len(r) for r in rows)
        if any(len(r) != width for r in rows):
            note('knapping-padded', '%s (empty rows padded to full width; these failed to load in the original)' % where)
        o['pattern'] = [r.ljust(width) for r in rows]
        if len(rows) != 5 or width != 5 or 'outside_slot_required' in d:
            o['default_on'] = d.get('outside_slot_required', True)
        o['result'] = conv_stack(d['result'], where)
    else:
        note('unknown-recipe-type', '%s: %s' % (where, t))
        return None
    return o


def root_for(g):
    return GATED_ROOTS[g] if g else OUT


def emit(root, rel, obj, src):
    path = os.path.join(root, rel)
    if path in written:
        if obj == disabled() and load(path) == obj:
            return
        note('duplicate-output', '%s from %s and %s' % (rel, written[path], src))
    written[path] = src
    dump(path, obj)


def dead_refs():
    return sorted(cur['items'] & DEAD_ITEMS)


def port_recipes():
    base = os.path.join(ORIG, 'data')
    for ns in sorted(os.listdir(base)):
        for rel, p in walk(os.path.join(base, ns, 'recipes')):
            where = '%s:%s' % (ns, rel[:-5])
            d, err = try_load(p)
            if d is None:
                note('unparsed', '%s: %s' % (where, err))
                continue
            tns = NEW if ns == OLD else ns
            if REMOVED in rel:
                note('dropped-platinum', where)
                continue
            begin()
            if is_disable(d):
                if tns == NEW:
                    note('own-disable', where)
                    continue
                for target in map_disable(ns, rel[:-5], where):
                    emit(OUT, 'data/%s/recipe/%s.json' % (tns, target), disabled(), where)
                continue
            o = conv_recipe(d, where)
            if o is None:
                continue
            if dead_refs():
                note('dropped-dead-item', '%s uses %s, which the original never registered' % (where, ', '.join(dead_refs())))
                continue
            g = gate()
            if g:
                o = dict({'neoforge:conditions': [{'type': 'neoforge:mod_loaded', 'modid': g}]}, **o)
            emit(root_for(g), 'data/%s/recipe/%s' % (tns, rel), o, where)


ek1011 = {}


def load_ek1011():
    for rel, p in walk(os.path.join(JARS, 'ek1011', 'data', 'magistuarmory', 'recipes')):
        d, err = try_load(p)
        ek1011[rel[:-5]] = d


def result_of(d):
    if not isinstance(d, dict):
        return None
    r = d.get('result')
    if isinstance(r, str):
        return r
    if isinstance(r, dict):
        return r.get('item') or r.get('id')
    return None


def map_disable(ns, name, where):
    if '%s:%s' % (ns, name) in reg.recipes:
        return [name]
    old = ek1011.get(name) if ns == 'magistuarmory' else None
    res = result_of(old)
    if res:
        hits = sorted(k.split(':', 1)[1] for k, (jar, d) in reg.recipes.items() if k.startswith(ns + ':') and result_of(d) == res)
        if hits:
            note('disable-renamed', '%s -> %s' % (where, ', '.join(hits)))
            return hits
    for alt in (name + '_smithing',):
        if alt != name and '%s:%s' % (ns, alt) in reg.recipes:
            note('disable-renamed', '%s -> %s (the original\'s file name never matched a recipe, so it was not turned off there)' % (where, alt))
            return [alt]
    note('disable-dropped', '%s (no recipe for this item in the 1.21.1 jar)' % where)
    return []


def port_tfc_data():
    base = os.path.join(ORIG, 'data', OLD, 'tfc')
    for old_dir, new_dir in TFC_DIRS.items():
        for rel, p in walk(os.path.join(base, old_dir)):
            where = 'tfc/%s/%s' % (old_dir, rel)
            if REMOVED in rel:
                note('dropped-platinum', where)
                continue
            d, err = try_load(p)
            if d is None:
                note('unparsed', '%s: %s' % (where, err))
                continue
            begin()
            o = {}
            for k, v in d.items():
                if k == '__comment__':
                    continue
                if k == 'ingredient':
                    o[k] = conv_ing(v, where)
                elif k in ('heat_capacity', 'forging_temperature', 'welding_temperature', 'piercing', 'slashing', 'crushing'):
                    o[k] = float(v)
                else:
                    o[k] = v
            extra = RESIST_EXTRA.get(rel, []) if new_dir == 'item_damage_resistance' else []
            if extra:
                ing = o['ingredient'] if isinstance(o['ingredient'], list) else [o['ingredient']]
                o['ingredient'] = ing + conv_ing([{'item': i} for i in extra], where)
                note('resist-added', '%s: %s, pieces of this set the original left without resistance' % (where, ', '.join(extra)))
            if any(i in dead_refs() for i in extra):
                raise SystemExit('resistance addition not registered: %s' % ', '.join(i for i in extra if i in dead_refs()))
            if dead_refs():
                note('dropped-dead-item', '%s uses %s, which the original never registered' % (where, ', '.join(dead_refs())))
                continue
            emit(root_for(gate()), 'data/%s/tfc/%s/%s' % (NEW, new_dir, rel), o, where)


def conv_tag_value(v, where):
    if isinstance(v, dict):
        return {'id': conv_tag_value(v['id'], where), 'required': v.get('required', True)}
    v = TAG_VALUE_RENAMES.get(v, v)
    if v.startswith('#'):
        return '#' + conv_tag(v[1:], where)
    return conv_id(v, where)


def value_ref(v):
    v = v['id'] if isinstance(v, dict) else v
    return v[1:] if v.startswith('#') else v


def port_tags():
    base = os.path.join(ORIG, 'data')
    for ns in sorted(os.listdir(base)):
        for rel, p in walk(os.path.join(base, ns, 'tags', 'items')):
            where = '#%s:%s' % (ns, rel[:-5])
            d, err = try_load(p)
            if d is None:
                note('unparsed', '%s: %s' % (where, err))
                continue
            name = conv_tag('%s:%s' % (ns, rel[:-5]), 'tag-file')
            refs_tags[name].discard('tag-file')
            if not refs_tags[name]:
                del refs_tags[name]
            if name in DROPPED_TAGS:
                note('tag-dropped', '%s (TFC 4.2 has no such tag and nothing reads it)' % where)
                continue
            tns, tpath = name.split(':', 1)
            replace = bool(d.get('replace', False))
            if replace and tns != NEW:
                note('tag-replace-dropped', '%s (replace:true would wipe the entries other mods add; written as replace:false)' % where)
                replace = False
            begin()
            buckets = collections.defaultdict(list)
            seen = set()
            for v in d.get('values', []):
                cv = conv_tag_value(v, where)
                key = json.dumps(cv, sort_keys=True)
                if key in seen:
                    continue
                seen.add(key)
                if value_ref(cv) in DEAD_ITEMS:
                    note('dropped-dead-item', '%s entry %s' % (where, value_ref(cv)))
                    continue
                buckets[gate_of_ref(value_ref(cv))].append(cv)
            for g, values in buckets.items():
                emit(root_for(g), 'data/%s/tags/item/%s.json' % (tns, tpath), {'replace': replace if not g else False, 'values': values}, where)


def port_weapon_attributes():
    for rel, p in walk(os.path.join(ORIG, 'data', OLD, 'weapon_attributes')):
        name = rel[:-5]
        metal, rest = strip_metal(name)
        while rest not in BC_WEAPONS and metal:
            metal, rest = strip_metal(rest)
        parent = BC_WEAPONS.get(rest)
        if not parent:
            note('bc-unmapped', name)
            continue
        if parent not in reg.weapon_attributes:
            note('bc-missing-parent', '%s -> %s' % (name, parent))
        emit(OUT, 'data/%s/weapon_attributes/%s' % (NEW, rel), {'parent': parent}, 'bc:' + name)


def rename_text(s):
    return s.replace(OLD + ':', NEW + ':').replace('item.' + OLD + '.', 'item.' + NEW + '.').replace('itemGroup.' + OLD, 'itemGroup.' + NEW)


def rename_key(k):
    k = rename_text(k)
    return NEW + k[len(OLD):] if k.startswith(OLD + '.') else k


def port_assets():
    base = os.path.join(ORIG, 'assets')
    patterns = {}
    for ns in sorted(os.listdir(base)):
        src = os.path.join(base, ns)
        for dp, dn, fn in os.walk(src):
            for f in sorted(fn):
                p = os.path.join(dp, f)
                rel = os.path.relpath(p, src).replace(os.sep, '/')
                if REMOVED in rel:
                    note('dropped-platinum', '%s/%s' % (ns, rel))
                    continue
                if ns == OLD and rel.startswith('textures/entity/') and rel.count('/') == 3 and f.endswith('.png'):
                    patterns.setdefault(rel.split('/')[2], []).append(f)
                    continue
                if ns == OLD:
                    dst = os.path.join(OUT, 'assets', NEW, rel)
                elif ns == 'minecraft':
                    dst = os.path.join(OUT, 'assets', 'minecraft', rel)
                else:
                    dst = os.path.join(PACK, 'assets', ns, rel)
                    if rel.startswith('textures/') and f.endswith('.png'):
                        jar = {'magistuarmory': 'ek', 'antiquelegacy': 'al', 'tfc': 'tfc'}.get(ns)
                        if jar and not os.path.exists(os.path.join(JARS, jar, 'assets', ns, rel)):
                            note('override-unused', '%s:%s' % (ns, rel))
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                if f.endswith('.json') or f.endswith('.mcmeta'):
                    d, err = try_load(p)
                    if d is None:
                        note('unparsed', '%s/%s: %s' % (ns, rel, err))
                        continue
                    if ns == OLD and rel.startswith('lang/'):
                        obj = {rename_key(k): v for k, v in d.items() if REMOVED not in k}
                    else:
                        obj = json.loads(rename_text(json.dumps(d)))
                    dump(dst, obj)
                else:
                    shutil.copyfile(p, dst)
    alias_shield_patterns(patterns)
    dump(os.path.join(PACK, 'pack.mcmeta'), {'pack': {'pack_format': 34, 'description': 'Epic Knights TFC Resources'}})
    for g, root in GATED_ROOTS.items():
        if os.path.isdir(root):
            dump(os.path.join(root, 'pack.mcmeta'), {'pack': {'pack_format': 48, 'description': 'Epic Knights TFC: %s support' % g}})


def alias_shield_patterns(dropped):
    path = os.path.join(OUT, 'assets', 'minecraft', 'atlases', 'shield_patterns.json')
    shapes = []
    sources = []
    for src in load(path)['sources']:
        if src.get('type') == 'directory':
            shape = src['source'].split('/', 1)[1]
            if shape not in shapes:
                shapes.append(shape)
        else:
            sources.append(src)
    for shape in shapes:
        for jar, ns in PATTERN_SOURCES:
            folder = os.path.join(JARS, jar, 'assets', ns, 'textures', 'entity', shape)
            if os.path.isdir(folder):
                break
        else:
            raise SystemExit('no Epic Knights or Antique Legacy pattern folder for shield shape ' + shape)
        names = sorted(f[:-4] for f in os.listdir(folder) if f.endswith('.png'))
        for n in names:
            sprite = n.replace('-', '_') if n.replace('-', '_') not in names else n
            sources.append({'type': 'single', 'resource': '%s:entity/%s/%s' % (ns, shape, n), 'sprite': '%s:entity/%s/%s' % (NEW, shape, sprite)})
        note('pattern-aliased', '%s: %d patterns read from %s (%d copies not shipped)' % (shape, len(names), ns, len(dropped.get(shape, []))))
    for shape in sorted(set(dropped) - set(shapes)):
        note('pattern-unused', '%s: %d copies not shipped, no shield of ours has this shape' % (shape, len(dropped[shape])))
    dump(path, {'sources': sources})


def collect_our_items():
    lang = load(os.path.join(ORIG, 'assets', OLD, 'lang', 'en_us.json'))
    for k in lang:
        if k.startswith('item.%s.' % OLD):
            our_items.add('%s:%s' % (NEW, k.split('.', 2)[2]))
    for rel, p in walk(os.path.join(ORIG, 'assets', OLD, 'models', 'item')):
        our_items.add('%s:%s' % (NEW, rel[:-5]))
    our_items.difference_update(DEAD_ITEMS)
    our_items.difference_update({i for i in our_items if REMOVED in i})


def generated_tags():
    s = set()
    for root in [OUT] + list(GATED_ROOTS.values()):
        for rel, p in walk(os.path.join(root, 'data')):
            parts = rel.split('/')
            if len(parts) > 3 and parts[1] == 'tags' and parts[2] == 'item':
                s.add('%s:%s' % (parts[0], '/'.join(parts[3:])[:-5]))
    return s


def validate():
    gen_tags = generated_tags()
    for i, w in sorted(refs_items.items()):
        if i in our_items or reg.has_item(i) or i in DEAD_ITEMS:
            continue
        if gate_of_ref(i):
            continue
        note('missing-item', '%s (used by %d files, e.g. %s)' % (i, len(w), sorted(w)[0]))
    for t, w in sorted(refs_tags.items()):
        if reg.has_tag(t, gen_tags) or gate_of_ref(t):
            continue
        note('missing-tag', '#%s (used by %d files, e.g. %s)' % (t, len(w), sorted(w)[0]))


def write_report():
    report = os.path.join(PROJ, 'build', 'datagen-report.txt')
    os.makedirs(os.path.dirname(report), exist_ok=True)
    with open(report, 'w', encoding='utf-8') as f:
        for kind in sorted(notes):
            f.write('== %s (%d)\n' % (kind, len(notes[kind])))
            for m in notes[kind]:
                f.write('  %s\n' % m)
    state = os.path.join(PROJ, 'build', 'datagen-state.json')
    with open(state, 'w', encoding='utf-8') as f:
        json.dump({'our_items': sorted(our_items), 'produced': {k: sorted(v) for k, v in produced.items()}}, f, indent=1)


def main():
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    load_ek1011()
    collect_our_items()
    port_recipes()
    port_tfc_data()
    port_tags()
    port_weapon_attributes()
    port_assets()
    validate()
    write_report()
    print('files written:', len(written))
    for kind in sorted(notes):
        print('%-28s %d' % (kind, len(notes[kind])))


if __name__ == '__main__':
    main()

import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from common import NEW, SLOT_TAGS, Registry, dump, load, parse_mod, walk

JARS = sys.argv[1]
PROJ = sys.argv[2]
OUT = os.path.join(PROJ, 'src', 'generated', 'resources')
MAIN = os.path.join(OUT, 'data')
ROOT = os.path.join(OUT, 'datapacks', 'addon')
DATA = os.path.join(ROOT, 'data')
ASSETS = os.path.join(OUT, 'assets', NEW)
AD = 'magistuarmoryaddon'
EK = 'magistuarmory'
COND = [{'type': 'neoforge:mod_loaded', 'modid': AD}]
STEEL = 'tfc:metal/steel'

WEAPON_MAP = {
    'steel_arming_sword_type_xiii': 'steel_shortsword',
    'steel_arming_sword_type_xiv': 'steel_shortsword',
    'steel_arming_sword_type_xv': 'steel_shortsword',
    'steel_saxon_sword': 'steel_shortsword',
    'steel_short_seax': 'steel_shortsword',
    'steel_cutlass': 'steel_katzbalger',
    'steel_cavalry_sabre': 'steel_katzbalger',
    'steel_sabre': 'steel_katzbalger',
    'steel_falchion': 'steel_katzbalger',
    'steel_messer_sword': 'steel_katzbalger',
    'steel_maciejowski_messer': 'steel_katzbalger',
    'steel_scimitar': 'steel_katzbalger',
    'steel_longsword': 'steel_bastardsword',
    'steel_feder': 'steel_bastardsword',
    'steel_long_seax': 'steel_bastardsword',
    'steel_rapier': 'steel_estoc',
    'steel_sidesword': 'steel_estoc',
    'steel_executioners_sword': 'steel_claymore',
    'steel_king_sword': 'steel_claymore',
    'steel_grand_falchion': 'steel_claymore',
    'steel_two_handed_messer': 'steel_claymore',
    'steel_german_greatsword': 'steel_zweihander',
    'steel_dagger': 'steel_stylet',
    'steel_bollock_dagger': 'steel_stylet',
    'steel_rondel_dagger': 'steel_stylet',
    'steel_parrying_dagger': 'steel_stylet',
    'steel_swordbreaker': 'steel_stylet',
    'steel_sickle': 'steel_stylet',
    'steel_battleaxe': 'steel_lochaberaxe',
    'steel_francisca_axe': 'steel_lochaberaxe',
    'steel_war_axe': 'steel_lochaberaxe',
    'steel_broadaxe': 'steel_lochaberaxe',
    'steel_daneaxe': 'steel_lochaberaxe',
    'steel_gallowglass_axe': 'steel_lochaberaxe',
    'steel_voulge': 'steel_lochaberaxe',
    'steel_crow_beak': 'steel_lucernhammer',
    'steel_hammer_spear': 'steel_lucernhammer',
    'steel_war_hammer': 'steel_heavywarhammer',
    'steel_round_mace': 'steel_heavymace',
    'steel_bar_mace': 'steel_morgenstern',
    'steel_two_handed_evening_star': 'steel_morgenstern',
    'steel_billhook': 'steel_guisarme',
    'steel_welsh_guisarme': 'steel_guisarme',
    'steel_fauchard': 'steel_guisarme',
    'steel_french_halberd': 'steel_concavehalberd',
    'steel_swiss_halberd': 'steel_concavehalberd',
    'steel_english_poleaxe': 'steel_concavehalberd',
    'steel_italian_poleaxe': 'steel_concavehalberd',
    'steel_scythe': 'steel_concavehalberd',
    'steel_glaive': 'steel_ahlspiess',
    'steel_boar_spear': 'steel_ranseur',
    'steel_partisan': 'steel_ranseur',
    'steel_short_spear': 'steel_pike',
    'steel_lance': 'steel_pike',
    'steel_goedendag': 'steel_pike',
    'steel_military_fork': 'pitchfork',
}

WEAPON_WHY = {
    'steel_shortsword': 'one-handed straight sword',
    'steel_katzbalger': 'one-handed cutting sword; its blade is bent on the anvil',
    'steel_bastardsword': 'hand-and-a-half sword',
    'steel_estoc': 'long thrusting sword',
    'steel_claymore': 'large two-handed sword',
    'steel_zweihander': 'two-handed greatsword',
    'steel_stylet': 'dagger or short blade',
    'steel_lochaberaxe': 'axe blade',
    'steel_lucernhammer': 'hammer head with a beak or spike',
    'steel_heavywarhammer': 'war hammer',
    'steel_heavymace': 'flanged or round mace',
    'steel_morgenstern': 'spiked head',
    'steel_guisarme': 'hooked polearm blade',
    'steel_concavehalberd': 'halberd or poleaxe head',
    'steel_ahlspiess': 'long blade on a pole',
    'steel_ranseur': 'spear head with side lugs',
    'steel_pike': 'plain spear point',
    'pitchfork': 'forked head',
}

RESIST = {
    'knight_armor': 'articulated_chestplate avant_boots avant_chestplate avant_leggings british_armet close_helmet closed_barbute english_knight_boots english_knight_chestplate engraved_chestplate engraved_close_helmet greenwich_armet greenwich_boots greenwich_chestplate milanese_armet grilled_helmet lion_helmet embosed_parade_boots embosed_parade_chestplate peascod_chestplate alla_tedesca_boots alla_tedesca_chestplate dark_gilded_parade_boots dark_gilded_parade_chestplate',
    'xivcentury_armor': 'bicoque klappvisor_bascinet late_bascinet german_bascinet',
    'gothic_armor': 'late_sallet sallet_without_neck_protection sallet_without_visor two_eye_slits_sallet opened_sallet patrician_tuher_helmet',
    'maximilian_armor': 'proto_maximilian_boots proto_maximilian_chestplate',
    'crusader': 'early_greathelm late_greathelm sugarloaf_helmet xiii_century_knight_chestplate xiii_century_knight_leggings xiii_century_knight_boots',
    'platemail_armor': 'visored_kettlehat late_kettlehat burgundian_kettlehat chapel cabasset early_cabasset morion mamluk_helmet kulah_khud coat_of_plates_chestplate coat_of_plates_boots',
    'cuirass': 'heavy_cuirassier_chestplate heavy_cuirassier_boots savoyard_helmet embosed_parade_burgonet late_burgonet light_burgonet closed_burgonet lobster_tailed_helmet sturmhaube dark_gilded_parade_burgonet',
    'half_armor': 'pikeman_chestplate pikeman_boots steel_puff_and_slash_chestplate steel_puff_and_slash_boots cervelliere silvered_dark_half_armor',
    'chainmail_armor': 'gallowglass_chestplate gallowglass_leggings gallowglass_boots chained_gambeson saracen_chestplate',
    'lamellar_armor': 'cuman_helmet cuman_captain_helmet light_cuman_helmet scale_helmet mirror_chestplate mirror_boots saracen_boots',
    'norman': 'tablet_helmet saracen_helmet splint_chestplate splint_leggings splint_boots heavy_brigandine_chestplate heavy_brigandine_leggings heavy_brigandine_boots',
    'gambeson': 'doublet tunic linen_coif condottiero_cap fancy_hat straw_hat tilted_puff_and_slash_hat ' + ' '.join('%s_puff_and_slash_%s' % (c, p) for c in ('black', 'blue', 'brown', 'cyan', 'gray', 'green', 'light_blue', 'light_gray', 'lime', 'magenta', 'orange', 'pink', 'purple', 'red', 'white', 'yellow') for p in ('chestplate', 'leggings')),
    'better_boots': 'chained_gambeson_boots puff_and_slash_boots shoes tunic_boots',
}

SET_PIECES = {
    'knight_armor': {'head': 'armet', 'chest': 'knight_chestplate', 'leg': 'knight_leggings', 'foot': 'knight_boots'},
    'gothic_armor': {'head': 'sallet', 'chest': 'gothic_chestplate', 'leg': 'gothic_leggings', 'foot': 'gothic_boots'},
    'xivcentury_armor': {'head': 'bascinet', 'chest': 'xivcenturyknight_chestplate', 'leg': 'xivcenturyknight_leggings', 'foot': 'xivcenturyknight_boots'},
    'maximilian_armor': {'head': 'maximilian_helmet', 'chest': 'maximilian_chestplate', 'leg': 'maximilian_leggings', 'foot': 'maximilian_boots'},
    'crusader': {'head': 'greathelm', 'chest': 'crusader_chestplate', 'leg': 'crusader_leggings'},
    'platemail_armor': {'head': 'kettlehat', 'chest': 'platemail_chestplate', 'leg': 'platemail_leggings'},
    'cuirass': {'head': 'cuirassier_helmet', 'chest': 'cuirassier_chestplate'},
    'half_armor': {'head': 'barbute', 'chest': 'halfarmor_chestplate'},
    'chainmail_armor': {'head': 'chainmail_helmet', 'chest': 'chainmail_chestplate', 'leg': 'chainmail_leggings'},
    'lamellar_armor': {'head': 'face_helmet', 'chest': 'lamellar_chestplate', 'foot': 'lamellar_boots'},
    'norman': {'head': 'norman_helmet', 'chest': 'brigandine_chestplate'},
}

OPEN_HELMETS = {'burgundian_kettlehat', 'cabasset', 'chapel', 'early_cabasset', 'late_burgonet', 'late_kettlehat', 'light_burgonet', 'mamluk_helmet', 'morion', 'kulah_khud'}
DIRECT_BOOTS = {'avant_boots', 'embosed_parade_boots', 'heavy_cuirassier_boots', 'steel_puff_and_slash_boots'}

PART_TEMPLATES = {
    'visor': ('knight_visor', 'the armet visor'),
    'brim': ('platemail_helmet_unfinished', 'the kettle hat\'s unfinished helmet'),
    'arms': ('knight_arms', 'the knight arms'),
    'knees': ('knight_knees', 'the knight knees'),
    'sabatons': ('knight_pants', 'the knight pants'),
}

SWAPS = {
    'minecraft:lapis_lazuli': ('tfc:gem/lapis_lazuli', 'TFC lapis lazuli gem in place of vanilla lapis lazuli'),
    'minecraft:blaze_powder': ('tfc:powder/flux', 'TFC flux powder in place of blaze powder'),
    'minecraft:wheat': ('tfc:straw', 'TFC straw in place of wheat'),
    'minecraft:ghast_tear': ('tfc:lens', 'a TFC lens in place of a ghast tear'),
}

PLATE_UPGRADES = {AD + ':proto_maximilian_chestplate', AD + ':proto_maximilian_boots'}
PLATE_NOTE = 'steel plates in place of blaze powder, so the upgrade costs steel like the other Addon upgrades'

SILVER_INGREDIENTS = {'#c:silver_ingots', '#c:ingots/silver', '#c:silver_nuggets', '#c:nuggets/silver'}
GOLD_NUGGET = {'#c:nuggets/gold', 'minecraft:gold_nugget'}
SLOT_WORDS = ('_helmet', '_chestplate', '_leggings', '_boots')

reg = Registry(JARS)
state = load(os.path.join(PROJ, 'build', 'datagen-state.json'))
our_items = set(state['our_items'])

decisions = {}
added = []
new_parts = {'weapon': [], 'armor': []}
placeholders = []
SHAPES = {
    'steel_sickle_blade': ('iron_sica_blade', 'a crescent blade'),
    'steel_scythe_head': ('iron_sica_blade', 'a crescent blade'),
    'steel_military_fork_head': ('iron_retiarius_head', 'a pronged fork'),
    'steel_falchion_blade': ('iron_kopis_blade', 'a curved single-edged blade'),
    'steel_cutlass_blade': ('iron_kopis_blade', 'a curved single-edged blade'),
    'steel_messer_sword_blade': ('iron_kopis_blade', 'a curved single-edged blade'),
    'steel_maciejowski_messer_blade': ('iron_kopis_blade', 'a curved single-edged blade'),
    'steel_sabre_blade': ('iron_rhomphaia_blade', 'a long curved blade'),
    'steel_cavalry_sabre_blade': ('iron_rhomphaia_blade', 'a long curved blade'),
    'steel_scimitar_blade': ('iron_rhomphaia_blade', 'a long curved blade'),
}
lang = {}
doc_weapons = []
doc_armor = []
doc_data = []
weld_pairs = set()
tag_add = {}
resist_add = {}
swaps_used = {}
needs_gold_nugget = []
no_resist = []

heating = {}
item_heat = {}
item_size = {}
main_tags = {}
main_by_result = {}
for rel, p in walk(MAIN):
    seg = rel.split('/')
    d = load(p)
    if seg[1] == 'recipe':
        if d.get('neoforge:conditions') == [{'type': 'neoforge:false'}]:
            continue
        if d.get('type') == 'tfc:heating':
            i = d['ingredient'].get('item')
            if i:
                heating[i] = d
        r = d.get('result')
        if isinstance(r, dict):
            st = r.get('stack', r)
            rid = st.get('id') if isinstance(st, dict) else None
            if rid:
                main_by_result.setdefault(rid, []).append(d)
    elif seg[1] == 'tfc' and seg[2] in ('item_heat', 'item_size'):
        ing = d.get('ingredient')
        if isinstance(ing, dict) and 'item' in ing:
            (item_heat if seg[2] == 'item_heat' else item_size)[ing['item']] = d
    elif seg[1] == 'tags' and seg[2] == 'item':
        main_tags['%s:%s' % (seg[0], '/'.join(seg[3:])[:-5])] = d

sets = {}
set_of_main = {}
for rel, p in walk(os.path.join(MAIN, NEW, 'tfc', 'item_damage_resistance')):
    d = load(p)
    name = rel[:-5]
    sets[name] = d
    ing = d['ingredient'] if isinstance(d['ingredient'], list) else [d['ingredient']]
    for i in ing:
        if 'item' in i:
            set_of_main[i['item']] = name

tfc_heat_item = {}
tfc_heat_tag = {}
for key, (jar, d) in reg.recipes.items():
    if jar == 'tfc' and isinstance(d, dict) and d.get('type') == 'tfc:heating':
        ing = d.get('ingredient', {})
        if isinstance(ing, dict) and 'item' in ing:
            tfc_heat_item[ing['item']] = d
        elif isinstance(ing, dict) and 'tag' in ing:
            tfc_heat_tag[ing['tag']] = d

tfc_item_heat = {}
for rel, p in walk(os.path.join(JARS, 'tfc', 'data', 'tfc', 'tfc', 'item_heat')):
    d = load(p)
    ing = d.get('ingredient')
    if isinstance(ing, dict):
        tfc_item_heat[ing.get('item') or '#' + ing.get('tag', '')] = d

SLOT = {}
for s in ('head', 'chest', 'leg', 'foot'):
    for v in reg.tags.get('minecraft:%s_armor' % s, []):
        v = v if isinstance(v, str) else v.get('id')
        if v and not v.startswith('#'):
            SLOT[v] = s
untagged = []
for name, info in sorted(parse_mod(JARS, AD).items()):
    if info['slot'] and info['method'] and 'Decoration' not in info['method'] and AD + ':' + name not in SLOT:
        SLOT[AD + ':' + name] = SLOT_TAGS[info['slot']]
        tag_add.setdefault('minecraft:%s_armor' % SLOT_TAGS[info['slot']], []).append(AD + ':' + name)
        untagged.append(AD + ':' + name)

names = {}
for jar, ns in (('ek', EK), ('addon', AD), ('tfc', 'tfc')):
    for k, v in load(os.path.join(JARS, jar, 'assets', ns, 'lang', 'en_us.json')).items():
        m = re.match(r'item\.%s\.([a-z0-9_]+)$' % ns, k)
        if m:
            names['%s:%s' % (ns, m.group(1))] = v
main_lang_path = os.path.join(ASSETS, 'lang', 'en_us.json')
main_lang = load(main_lang_path)
for k, v in main_lang.items():
    m = re.match(r'item\.%s\.([a-z0-9_]+)$' % NEW, k)
    if m:
        names['%s:%s' % (NEW, m.group(1))] = v


def plain(s):
    return re.sub('§.', '', s)


def nm(i):
    return plain(names.get(i, i.split(':')[1]))


arecipes = {}
for key, (jar, d) in reg.recipes.items():
    if jar == 'addon' and key.startswith(AD + ':') and isinstance(d, dict):
        arecipes[key] = d


def result_id(d):
    r = d.get('result', {})
    if isinstance(r, str):
        return r
    st = r.get('stack', r)
    return st.get('id') or st.get('item')


def ing_id(x):
    if isinstance(x, list):
        x = x[0]
    if 'item' in x:
        return x['item']
    if 'tag' in x:
        return '#' + x['tag']
    return json.dumps(x)


def cells(d):
    if 'pattern' in d:
        for row in d['pattern']:
            for ch in row:
                if ch != ' ':
                    yield d['key'][ch]
    elif 'ingredients' in d:
        yield from d['ingredients']
    elif d.get('type') == 'minecraft:smithing_transform':
        yield d['base']
        yield d['addition']
        yield d['template']


def ids(d):
    return [ing_id(x) for x in cells(d)]


def tag_members(t, seen=None):
    seen = seen or set()
    if t in seen:
        return []
    seen.add(t)
    vals = list(reg.tags.get(t, [])) + list(main_tags.get(t, {}).get('values', []))
    out = []
    for v in vals:
        v = v if isinstance(v, str) else v.get('id')
        if v.startswith('#'):
            out += tag_members(v[1:], seen)
        else:
            out.append(v)
    return out


new_heating = {}


def steel_of_item(i):
    d = heating.get(i) or new_heating.get(i) or tfc_heat_item.get(i)
    if d and d.get('result_fluid', {}).get('id') == STEEL:
        return d['result_fluid']['amount']
    return 0


def steel_of(x):
    s = ing_id(x)
    if s.startswith('#'):
        d = tfc_heat_tag.get(s[1:])
        if d and d.get('result_fluid', {}).get('id') == STEEL:
            return d['result_fluid']['amount']
        for m in tag_members(s[1:]):
            a = steel_of_item(m)
            if a:
                return a
        return 0
    return steel_of_item(s)


def recipe_steel(d):
    return sum(steel_of(x) for x in cells(d) if ing_id(x) not in ('magistuarmory:gilding_template', 'magistuarmory:darkening_template'))


def is_decoration(name):
    return 'decoration' in name or 'plume' in name


def classify(d):
    rid = result_id(d)
    name = rid.split(':')[1]
    I = ids(d)
    if d['type'] == 'minecraft:smithing_transform':
        if any('netherite' in i or 'blaze' in i for i in I):
            return 'smith-netherite'
        if any(i in SILVER_INGREDIENTS for i in I):
            return 'smith-silver'
        return 'smith-variant'
    raw = any(i in ('#c:ingots/steel', '#c:ingots/silver', '#c:silver_ingots', '#c:ingots/iron', '#c:ingots/gold') for i in I)
    metalbase = [i for i in I if (i.startswith(EK + ':') or i.startswith(AD + ':')) and not i.endswith(('_nugget', 'hilt', 'pole'))]
    forged = any(i in ('#c:plates/steel', '#magistuarmory:small_plates/steel', '#magistuarmory:chainmails/steel', '#c:nuggets/steel', 'magistuarmory:steel_nugget') for i in I)
    if name in WEAPON_MAP:
        return 'weapon'
    if raw and metalbase:
        return 'raw+base'
    if raw:
        return 'raw-only'
    if metalbase:
        return 'base-upgrade'
    if forged:
        return 'forged-parts'
    return 'cloth/other'


def decide(key, status, reason):
    if key in decisions:
        raise SystemExit('decided twice: %s' % key)
    decisions[key] = {'status': status, 'reason': reason}


def write(rel, obj):
    dump(os.path.join(DATA, rel), obj)
    added.append(rel)


def write_recipe(rel, obj):
    o = {'neoforge:conditions': COND}
    o.update(obj)
    write(rel, o)


def disable(key, status, reason):
    ns, path = key.split(':', 1)
    dump(os.path.join(DATA, ns, 'recipe', path + '.json'), {'neoforge:conditions': [{'type': 'neoforge:false'}]})
    decide(key, status, reason)


def swap_tree(obj, used):
    if isinstance(obj, dict):
        if set(obj) == {'item'} and obj['item'] in SWAPS:
            used.add(obj['item'])
            return {'item': SWAPS[obj['item']][0]}
        return {k: swap_tree(v, used) for k, v in obj.items()}
    if isinstance(obj, list):
        return [swap_tree(v, used) for v in obj]
    return obj


def keep(key, d, reason):
    used = set()
    new = swap_tree(d, used)
    if any(i in GOLD_NUGGET for i in ids(d)):
        needs_gold_nugget.append(key)
    if used:
        ns, path = key.split(':', 1)
        write_recipe('%s/recipe/%s.json' % (ns, path), new)
        why = '; '.join(SWAPS[u][1] for u in sorted(used))
        swaps_used[key] = why
        decide(key, 'kept', '%s; %s' % (reason, why))
    else:
        decide(key, 'kept', reason)
    return new


def ipath(i):
    ns, p = i.split(':', 1)
    return p if ns == AD else '%s_%s' % (ns, p)


def copy_heating(item, amount, template_item, folder):
    t = heating.get(template_item) or new_heating.get(template_item)
    d = {'type': 'tfc:heating', 'ingredient': {'item': item}, 'result_fluid': {'amount': amount, 'id': STEEL}, 'temperature': t['temperature'] if t else 1540.0}
    if t and t.get('use_durability'):
        d['use_durability'] = True
    new_heating[item] = d
    write_recipe('%s/recipe/heating/addon/%s/%s.json' % (NEW, folder, ipath(item)), d)


def copy_item_heat(item, template_item, folder):
    t = item_heat.get(template_item)
    if not t:
        return False
    d = {'ingredient': {'item': item}}
    d.update({k: v for k, v in t.items() if k != 'ingredient'})
    item_heat[item] = d
    write('%s/tfc/item_heat/addon/%s/%s.json' % (NEW, folder, ipath(item)), d)
    return True


def copy_item_size(item, template_item, folder):
    t = item_size.get(template_item)
    if not t:
        return False
    d = {'ingredient': {'item': item}, 'size': t['size'], 'weight': t['weight']}
    item_size[item] = d
    write('%s/tfc/item_size/addon/%s/%s.json' % (NEW, folder, ipath(item)), d)
    return True


def model_texture(item_id):
    p = os.path.join(ASSETS, 'models', 'item', item_id.split(':')[1] + '.json')
    m = load(p)
    tex = m['textures']['layer0']
    src = tex
    for _ in range(4):
        tp = src.split(':', 1)
        if os.path.exists(os.path.join(OUT, 'assets', tp[0], 'textures', tp[1] + '.png')):
            return m, tex, src
        ph = load(os.path.join(PROJ, 'datagen', 'placeholders.json'))
        nxt = [x['source'] for x in ph if '%s:item/%s' % (NEW, x['target']) == src]
        if not nxt:
            break
        src = nxt[0]
    raise SystemExit('texture missing for %s: %s' % (item_id, tex))


def add_part(pid, display, template_part, note, kind):
    path = pid.split(':')[1]
    if pid in our_items or reg.has_item(pid):
        raise SystemExit('part id already exists: %s' % pid)
    m, tex, src = model_texture(template_part)
    m = json.loads(json.dumps(m).replace('"%s"' % tex, '"%s:item/%s"' % (NEW, path)))
    dump(os.path.join(ASSETS, 'models', 'item', path + '.json'), m)
    lang['item.%s.%s' % (NEW, path)] = display
    names[pid] = display
    placeholders.append({'target': path, 'source': src, 'mode': 'copy', 'note': note})
    new_parts[kind].append(path)


def main_recipe(result, types):
    for d in main_by_result.get(result, []):
        if d.get('type') in types:
            return d
    raise SystemExit('no %s recipe for %s' % (types, result))


def flame_template():
    return main_recipe(NEW + ':steel_flame_bladed_sword_blade', ('tfc:anvil',))


def describe_part(part):
    d = main_recipe(part, ('tfc:anvil', 'tfc:welding'))
    if d['type'] == 'tfc:anvil':
        return 'anvil from %s' % nm(ing_id(d['ingredient']))
    return 'welded from %s and %s' % (nm(ing_id(d['first_input'])), nm(ing_id(d['second_input'])))


def weapon_tags_for(src):
    out = []
    for t, d in main_tags.items():
        if t.startswith(NEW + ':weapons/') and src in d.get('values', []):
            out.append(t)
    return out


def weapons():
    flame = flame_template()
    seen = set()
    for key, d in sorted(arecipes.items()):
        item = result_id(d)
        name = item.split(':')[1]
        if name not in WEAPON_MAP:
            continue
        seen.add(name)
        src = (EK + ':' + WEAPON_MAP[name])
        asm = main_recipe(src, ('tfc:advanced_shaped_crafting',))
        src_part = [v['item'] for v in asm['key'].values() if v.get('item', '').startswith(NEW + ':steel_')][0]
        suffix = 'head' if src_part.endswith('_head') else 'blade'
        pid = '%s:%s_%s' % (NEW, name, suffix)
        prec = main_recipe(src_part, ('tfc:anvil', 'tfc:welding'))
        if prec['type'] == 'tfc:anvil':
            anvil = {'type': 'tfc:anvil', 'ingredient': prec['ingredient'], 'result': {'count': 1, 'id': pid}, 'tier': prec['tier'], 'rules': prec['rules']}
            if prec.get('apply_bonus'):
                anvil['apply_bonus'] = True
            how = 'anvil from %s, tier %d, rules %s (copied from the %s)' % (nm(ing_id(prec['ingredient'])), prec['tier'], ', '.join(prec['rules']), nm(src_part))
        else:
            anvil = {'type': 'tfc:anvil', 'ingredient': {'item': src_part}, 'result': {'count': 1, 'id': pid}, 'tier': flame['tier'], 'rules': flame['rules']}
            if flame.get('apply_bonus'):
                anvil['apply_bonus'] = True
            how = 'anvil from the %s (%s), tier %d, rules %s, the way the original reforges the zweihander blade into the flame-bladed sword blade' % (nm(src_part), describe_part(src_part), flame['tier'], ', '.join(flame['rules']))
        write_recipe('%s/recipe/anvil/addon/weapons/%s_%s.json' % (NEW, name, suffix), anvil)
        keys = ids(d)
        pole = '#magistuarmory:poles' in keys
        hilt = '#magistuarmory:hilts' in keys
        stick = '#c:rods/wooden' in keys
        if not pole and not hilt:
            if any(k in (EK + ':steel_shortsword', EK + ':steel_stylet') for k in keys):
                hilt = True
            else:
                pole = True
                stick = True
        handle = EK + (':pole' if pole else ':hilt')
        if stick:
            pattern, col = ['  T', ' S ', 'P  '], 2
            akey = {'T': {'item': pid}, 'S': {'item': 'minecraft:stick'}, 'P': {'item': handle}}
        else:
            pattern, col = [' T', 'P '], 1
            akey = {'T': {'item': pid}, 'P': {'item': handle}}
        write_recipe('%s/recipe/crafting/addon/weapons/%s.json' % (NEW, name), {'type': 'tfc:advanced_shaped_crafting', 'pattern': pattern, 'key': akey, 'result': {'modifiers': [{'type': 'tfc:copy_forging_bonus'}], 'stack': {'count': 1, 'id': item}}, 'input_row': 0, 'input_column': col})
        pheat = heating[src_part]
        copy_heating(pid, pheat['result_fluid']['amount'], src_part, 'parts')
        copy_item_heat(pid, src_part, 'parts')
        copy_item_size(pid, src_part, 'parts')
        wheat = heating[src]
        copy_heating(item, wheat['result_fluid']['amount'], src, 'weapons')
        copy_item_heat(item, src, 'weapons')
        copy_item_size(item, src, 'weapons')
        wtags = weapon_tags_for(src)
        for t in wtags:
            tag_add.setdefault(t, []).append(item)
        display = '§e%s %s' % (nm(item), suffix.title())
        add_part(pid, display, src_part, 'no %s %s exists; copied from the %s, the closest original weapon type' % (nm(item), suffix, nm(src_part)), 'weapon')
        hand = '%s%s' % ('pole' if pole else 'hilt', ' and a stick' if stick else '')
        disable(key, 'replaced', 'made from raw steel on the crafting table; now a forged %s on a %s, copied from the original\'s %s (closest type: %s)' % (pid.split(':')[1], hand, nm(src), WEAPON_WHY[WEAPON_MAP[name]]))
        doc_weapons.append((nm(item), nm(src), WEAPON_WHY[WEAPON_MAP[name]], pid.split(':')[1], how, hand, pheat['result_fluid']['amount'], ', '.join('#' + t for t in wtags) or '-'))
    missing = set(WEAPON_MAP) - seen
    if missing:
        raise SystemExit('weapons without an Addon recipe: %s' % sorted(missing))


var_base = {}
for key, d in arecipes.items():
    if d['type'] == 'minecraft:smithing_transform':
        var_base[result_id(d)] = d['base']['item']

set_of_addon = {}
for s, items in RESIST.items():
    for n in items.split():
        set_of_addon['%s:%s' % (AD, n)] = s


NETHERITE = set()


def set_for(item):
    seen = set()
    i = item
    while i and i not in seen:
        seen.add(i)
        if i in NETHERITE:
            return 'maximilian_armor'
        if i in set_of_addon:
            return set_of_addon[i]
        if i in set_of_main:
            return set_of_main[i]
        i = var_base.get(i)
    return None


def template_piece(item, s):
    slot = SLOT.get(item)
    piece = SET_PIECES.get(s, {}).get(slot)
    if not piece or (EK + ':' + piece) not in item_heat:
        piece = SET_PIECES['knight_armor'][slot]
    return EK + ':' + piece


def armor_data(item, amount, note):
    s = set_for(item)
    if s is None:
        raise SystemExit('no resistance set for %s' % item)
    t = template_piece(item, s)
    if amount > 0:
        copy_heating(item, amount, t, 'armor')
        copy_item_heat(item, t, 'armor')
        copy_item_size(item, t, 'armor')
        doc_data.append((nm(item), amount, nm(t), note))


def stem(name):
    for w in SLOT_WORDS:
        if name.endswith(w):
            return name[:-len(w)]
    return name


def stem_display(item):
    n = nm(item)
    for w in (' Helmet', ' Chestplate', ' Leggings', ' Boots'):
        if n.endswith(w):
            return n[:-len(w)]
    return n


for d in main_by_result.values():
    for r in d:
        if r.get('type') == 'tfc:welding':
            weld_pairs.add((ing_id(r['first_input']), ing_id(r['second_input'])))


def weld(item, first, second, key, reason, data_note):
    pair = (first, second)
    if pair in weld_pairs:
        raise SystemExit('welding pair already used: %s' % (pair,))
    weld_pairs.add(pair)
    write_recipe('%s/recipe/welding/addon/%s.json' % (NEW, item.split(':')[1]), {'type': 'tfc:welding', 'first_input': {'item': first}, 'second_input': {'item': second}, 'tier': 4, 'result': {'count': 1, 'id': item}, 'bonus': 'copy_worst'})
    amount = steel_of_item(first) + steel_of_item(second)
    armor_data(item, amount, data_note)
    disable(key, 'replaced', reason)
    return amount


def new_armor_part(item, suffix):
    name = item.split(':')[1]
    pid = '%s:%s_%s' % (NEW, stem(name), suffix)
    tpl_name, tpl_desc = PART_TEMPLATES[suffix]
    tpl = NEW + ':' + tpl_name
    a = main_recipe(tpl, ('tfc:anvil',))
    anvil = {'type': 'tfc:anvil', 'ingredient': a['ingredient'], 'result': {'count': 1, 'id': pid}, 'tier': a['tier'], 'rules': a['rules']}
    if a.get('apply_bonus'):
        anvil['apply_bonus'] = True
    write_recipe('%s/recipe/anvil/addon/armor/%s.json' % (NEW, pid.split(':')[1]), anvil)
    if tpl in heating:
        copy_heating(pid, heating[tpl]['result_fluid']['amount'], tpl, 'parts')
    else:
        copy_heating(pid, steel_of(a['ingredient']), NEW + ':knight_visor', 'parts')
    if not copy_item_heat(pid, tpl, 'parts'):
        copy_item_heat(pid, NEW + ':knight_visor', 'parts')
    display = '§e%s %s' % (stem_display(item), suffix.title())
    add_part(pid, display, tpl, 'new %s part; copied from %s' % (suffix, tpl_desc), 'armor')
    how = 'anvil from %s, tier %d, rules %s (copied from %s)' % (nm(ing_id(a['ingredient'])), a['tier'], ', '.join(a['rules']), tpl_desc)
    return pid, how


def armor_weld_route(key, d, cls):
    item = result_id(d)
    name = item.split(':')[1]
    slot = SLOT[item]
    I = ids(d)
    if cls == 'raw+base':
        bases = [i for i in I if (i.startswith(EK + ':') or i.startswith(AD + ':')) and not i.endswith(('_nugget', 'hilt', 'pole'))]
        if len(set(bases)) != 1:
            raise SystemExit('expected one base for %s: %s' % (item, bases))
        first = bases[0]
        chain = 'the Addon recipe\'s own base piece'
    elif slot == 'head':
        if name in OPEN_HELMETS:
            if '#magistuarmory:chainmails/steel' in I:
                first, chain = EK + ':chainmail_helmet', 'the kettle hat chain (chainmail helmet plus a forged part)'
            else:
                first, chain = NEW + ':halfarmor_helmet_unfinished', 'the barbute chain (unfinished half armor helmet plus a forged part)'
        else:
            first, chain = EK + ':barbute', 'the armet chain (barbute plus a forged visor)'
    elif slot == 'chest':
        first, chain = EK + ':halfarmor_chestplate', 'the knight chestplate chain (half armor chestplate plus forged arms)'
    elif slot == 'leg':
        first, chain = NEW + ':knight_pants', 'the knight leggings chain (knight pants plus forged knees)'
    else:
        raise SystemExit('no chain for %s' % item)
    if slot == 'head':
        suffix = 'brim' if name in OPEN_HELMETS else 'visor'
    else:
        suffix = {'chest': 'arms', 'leg': 'knees', 'foot': 'sabatons'}[slot]
    pid, how = new_armor_part(item, suffix)
    reason = 'made from raw steel on the crafting table; now welded from the %s and a forged %s, following %s' % (nm(first), pid.split(':')[1], chain)
    amount = weld(item, first, pid, key, reason, 'melts into its two welded parts')
    doc_armor.append((nm(item), cls, 'weld: %s + %s' % (nm(first), pid.split(':')[1]), how, amount, set_for(item)))


def direct_boots(key, d):
    item = result_id(d)
    tpl = EK + ':knight_boots'
    a = main_recipe(tpl, ('tfc:anvil',))
    write_recipe('%s/recipe/anvil/addon/armor/%s.json' % (NEW, item.split(':')[1]), {'type': 'tfc:anvil', 'ingredient': a['ingredient'], 'result': {'count': 1, 'id': item}, 'tier': a['tier'], 'rules': a['rules']})
    amount = heating[tpl]['result_fluid']['amount']
    armor_data(item, amount, 'same metal as the knight boots')
    disable(key, 'replaced', 'made from raw steel on the crafting table; now forged on the anvil from a steel double sheet, like the original\'s knight boots')
    doc_armor.append((nm(item), 'raw-only', 'anvil like the knight boots', 'anvil from %s, tier %d, rules %s' % (nm(ing_id(a['ingredient'])), a['tier'], ', '.join(a['rules'])), amount, set_for(item)))


def advanced_upgrade(key, d, base):
    item = result_id(d)
    used = set()
    s = swap_tree(d, used)
    if 'pattern' not in s:
        raise SystemExit('base upgrade is not shaped: %s' % key)
    notes = [SWAPS[u][1] for u in sorted(used)]
    if item in PLATE_UPGRADES:
        flux = [k for k, v in s['key'].items() if ing_id(v) == SWAPS['minecraft:blaze_powder'][0]]
        if not flux:
            raise SystemExit('no blaze powder to replace in %s' % key)
        for k in flux:
            s['key'][k] = {'tag': 'c:plates/steel'}
        notes = [n for n in notes if n != SWAPS['minecraft:blaze_powder'][1]] + [PLATE_NOTE]
    bk = [k for k, v in s['key'].items() if ing_id(v) == base][0]
    row = next(i for i, line in enumerate(s['pattern']) if bk in line)
    col = s['pattern'][row].index(bk)
    write_recipe('%s/recipe/crafting/addon/armor/%s.json' % (NEW, item.split(':')[1]), {'type': 'tfc:advanced_shaped_crafting', 'pattern': s['pattern'], 'key': s['key'], 'result': {'modifiers': [{'type': 'tfc:copy_forging_bonus'}], 'stack': {'count': 1, 'id': item}}, 'input_row': row, 'input_column': col})
    if any(i in GOLD_NUGGET for i in ids(d)):
        needs_gold_nugget.append(key)
    amount = recipe_steel(s)
    armor_data(item, amount, 'the base piece plus the steel added in the recipe')
    reason = 'same shape as a TFC advanced recipe that keeps the forging bonus of the %s' % nm(base)
    if notes:
        reason += '; ' + '; '.join(notes)
    disable(key, 'replaced', reason)
    doc_armor.append((nm(item), 'base-upgrade', 'crafted on the %s, keeping its forging bonus' % nm(base), 'Addon recipe shape' + ('; ' + '; '.join(notes) if notes else ''), amount, set_for(item)))


def netherite_route(key, d):
    item = result_id(d)
    base = d['base']['item']
    visor = NEW + ':maximilian_visor'
    reason = 'vanilla smithing with blaze powder and a netherite template; now welded from the %s and the original\'s Maximilian visor, like the original\'s Maximilian helmet (barbute plus Maximilian visor)' % nm(base)
    amount = weld(item, base, visor, key, reason, 'melts into its two welded parts')
    doc_armor.append((nm(item), 'smith-netherite', 'weld: %s + maximilian_visor' % nm(base), 'the original\'s Maximilian visor', amount, set_for(item)))


def silver_off(key, d, why):
    disable(key, 'off', why)


def gold_nugget_route():
    src = main_recipe(EK + ':steel_nugget', ('tfc:anvil',))
    write_recipe('%s/recipe/anvil/addon/gold_nugget.json' % NEW, {'type': 'tfc:anvil', 'ingredient': {'item': 'tfc:metal/ingot/gold'}, 'result': {'count': src['result']['count'], 'id': 'minecraft:gold_nugget'}, 'tier': 1, 'rules': src['rules']})
    sh = heating[EK + ':steel_nugget']
    gold_ingot = tfc_heat_tag.get('c:ingots/gold') or tfc_heat_item.get('tfc:metal/ingot/gold')
    write_recipe('%s/recipe/heating/addon/gold_nugget.json' % NEW, {'type': 'tfc:heating', 'ingredient': {'item': 'minecraft:gold_nugget'}, 'result_fluid': {'amount': sh['result_fluid']['amount'], 'id': 'tfc:metal/gold'}, 'temperature': gold_ingot['temperature']})
    gh = tfc_item_heat.get('#c:ingots/gold') or tfc_item_heat.get('tfc:metal/ingot/gold')
    nh = item_heat[EK + ':steel_nugget']
    write('%s/tfc/item_heat/addon/gold_nugget.json' % NEW, {'ingredient': {'item': 'minecraft:gold_nugget'}, 'heat_capacity': nh['heat_capacity'], 'forging_temperature': gh['forging_temperature'], 'welding_temperature': gh['welding_temperature']})
    return src


def main():
    os.makedirs(ROOT, exist_ok=True)
    dump(os.path.join(ROOT, 'pack.mcmeta'), {'pack': {'pack_format': 48, 'description': 'Epic Knights TFC: Epic Knights: Addon support'}})
    by_cls = {}
    for key, d in sorted(arecipes.items()):
        by_cls.setdefault(classify(d), []).append((key, d))
    for key, d in by_cls.get('smith-netherite', []):
        NETHERITE.add(result_id(d))

    for key, d in sorted(arecipes.items()):
        if d.get('type') in ('minecraft:blasting', 'minecraft:smelting'):
            disable(key, 'off', "makes metal in a vanilla furnace instead of the TFC way, turned off like Epic Knights' own furnace recipes")

    silver_items = set()
    for key, d in sorted(arecipes.items()):
        if key in decisions:
            continue
        I = ids(d)
        item = result_id(d)
        if any(i in SILVER_INGREDIENTS for i in I):
            silver_items.add(item)
            silver_off(key, d, 'silver gear; turned off like the original\'s silver, size and weight only')
    for key, d in sorted(arecipes.items()):
        if key in decisions:
            continue
        if d['type'] == 'minecraft:smithing_transform' and d['base']['item'] in silver_items:
            silver_off(key, d, 'made from silvered gear, which can\'t be obtained (silver is turned off like the original\'s)')

    weapons()

    for key, d in by_cls.get('forged-parts', []):
        if key in decisions:
            continue
        item = result_id(d)
        new = keep(key, d, 'made from anvil-forged plates, rings or nuggets, the route the original already uses for its lamellar and brigandine')
        if item in SLOT and not is_decoration(item):
            armor_data(item, recipe_steel(new), 'the steel in its forged parts')
            doc_armor.append((nm(item), 'forged-parts', 'kept (crafted from forged parts)', '-', recipe_steel(new), set_for(item)))

    for key, d in by_cls.get('cloth/other', []):
        if key in decisions:
            continue
        item = result_id(d)
        reason = 'decoration' if is_decoration(item.split(':')[1]) else 'cloth or leather, made from TFC-obtainable cloth, leather strips and dyes like the original\'s gambeson'
        keep(key, d, reason)
        if item in SLOT and not is_decoration(item):
            doc_armor.append((nm(item), 'cloth', 'kept', '-', 0, set_for(item)))

    for key, d in by_cls.get('raw-only', []):
        if key in decisions:
            continue
        item = result_id(d)
        name = item.split(':')[1]
        if is_decoration(name):
            keep(key, d, 'decoration')
        elif name in DIRECT_BOOTS:
            direct_boots(key, d)
        else:
            armor_weld_route(key, d, 'raw-only')

    for key, d in by_cls.get('base-upgrade', []):
        if key in decisions:
            continue
        item = result_id(d)
        name = item.split(':')[1]
        bases = [i for i in ids(d) if (i.startswith(EK + ':') or i.startswith(AD + ':')) and not i.endswith(('_nugget', 'hilt', 'pole'))]
        base = bases[0]
        if item in SLOT and not is_decoration(name) and steel_of_item(base) > 0:
            advanced_upgrade(key, d, base)
        else:
            why = 'decoration' if is_decoration(name) else ('wooden training weapon' if name == 'training_sword' else 'built on a %s, which has no forging bonus to keep' % nm(base))
            new = keep(key, d, why)
            if item in SLOT and not is_decoration(name):
                amount = recipe_steel(new)
                armor_data(item, amount, 'the steel added in the recipe')
                doc_armor.append((nm(item), 'base-upgrade', 'kept (built on the %s)' % nm(base), '-', amount, set_for(item)))

    for key, d in by_cls.get('raw+base', []):
        if key in decisions:
            continue
        armor_weld_route(key, d, 'raw+base')

    for key, d in by_cls.get('smith-netherite', []):
        netherite_route(key, d)

    for key, d in by_cls.get('smith-variant', []):
        if key in decisions:
            continue
        keep(key, d, 'smithing variant of a piece made the TFC way; smithing keeps the base piece\'s forging bonus')

    for key in arecipes:
        if key not in decisions:
            raise SystemExit('no decision for %s' % key)

    if needs_gold_nugget:
        src = gold_nugget_route()
        added.append('gold nugget anvil route (%d nuggets per TFC gold ingot, like the original\'s nuggets) for %d Addon recipes' % (src['result']['count'], len(needs_gold_nugget)))

    for item in sorted(SLOT):
        if not item.startswith(AD + ':'):
            continue
        name = item.split(':')[1]
        if is_decoration(name):
            continue
        s = set_for(item)
        if s is None:
            if item in var_base:
                no_resist.append(item)
                continue
            raise SystemExit('no resistance set for %s' % item)
        resist_add.setdefault(s, []).append(item)
        if item in silver_items and item not in item_size:
            copy_item_size(item, template_piece(item, s), 'armor')
    for s, items in sorted(resist_add.items()):
        src = sets[s]
        d = {'ingredient': [{'item': i} for i in sorted(items)]}
        d.update({k: v for k, v in src.items() if k != 'ingredient'})
        write('%s/tfc/item_damage_resistance/addon/%s.json' % (NEW, s), d)

    for t, items in sorted(tag_add.items()):
        ns, path = t.split(':', 1)
        write('%s/tags/item/%s.json' % (ns, path), {'replace': False, 'values': sorted(set(items))})

    main_lang.update(lang)
    dump(main_lang_path, main_lang)

    ph_path = os.path.join(PROJ, 'datagen', 'placeholders.json')
    ph = load(ph_path) if os.path.exists(ph_path) else []
    for p in placeholders:
        if p['target'] in SHAPES:
            src, shape = SHAPES[p['target']]
            p.update({'source': '%s:item/%s' % (NEW, src), 'mode': 'recolour', 'to': 'steel', 'note': '%s; recoloured from the iron %s, the closest shape (%s)' % (p['note'].split(';')[0], src.split('_', 1)[1].replace('_', ' '), shape)})
    targets = {p['target'] for p in placeholders}
    ph = [p for p in ph if p['target'] not in targets] + placeholders
    for p in ph:
        p.setdefault('group', 'route')
    for p in placeholders:
        p['group'] = 'addon'
    dump(ph_path, ph)

    write_java()
    write_doc(silver_items)
    dump(os.path.join(PROJ, 'build', 'addon-decisions.json'), {'decisions': decisions, 'parts': new_parts, 'added': added, 'swaps': swaps_used})
    counts = {}
    for v in decisions.values():
        counts[v['status']] = counts.get(v['status'], 0) + 1
    print('addon decisions', counts, 'files', len(added), 'weapon parts', len(new_parts['weapon']), 'armor parts', len(new_parts['armor']))


def write_java():
    lines = [
        'package dev.xmat5.epicknightstfc.item;',
        '',
        'import com.magistuarmory.api.item.ModItemsProvider;',
        'import dev.architectury.registry.registries.RegistrySupplier;',
        'import dev.xmat5.epicknightstfc.EpicKnightsTFC;',
        'import net.minecraft.world.item.Item;',
        '',
        'import java.util.ArrayList;',
        'import java.util.List;',
        '',
        'public class AddonParts extends ModItemsProvider {',
        '    public static final AddonParts INSTANCE = new AddonParts();',
        '    public static final List<RegistrySupplier<Item>> listWeaponParts = new ArrayList<>();',
        '    public static final List<RegistrySupplier<Item>> listArmorParts = new ArrayList<>();',
        '',
        '    private static final String[] WEAPON_PARTS = {',
    ]
    lines += ['            "%s",' % p for p in new_parts['weapon']]
    lines += ['    };', '', '    private static final String[] ARMOR_PARTS = {']
    lines += ['            "%s",' % p for p in new_parts['armor']]
    lines += [
        '    };',
        '',
        '    public AddonParts() {',
        '        super(EpicKnightsTFC.MODID);',
        '    }',
        '',
        '    public static void register() {',
        '        INSTANCE.init();',
        '        for (String name : WEAPON_PARTS) {',
        '            listWeaponParts.add(INSTANCE.addIngredientItem(name, () -> new Item(new Item.Properties())));',
        '        }',
        '        for (String name : ARMOR_PARTS) {',
        '            listArmorParts.add(INSTANCE.addIngredientItem(name, () -> new Item(new Item.Properties())));',
        '        }',
        '    }',
        '}',
        '',
    ]
    p = os.path.join(PROJ, 'src', 'main', 'java', 'dev', 'xmat5', 'epicknightstfc', 'item', 'AddonParts.java')
    with open(p, 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(lines))


def md_escape(s):
    return str(s).replace('|', '\\|')


def write_doc(silver_items):
    L = []
    L.append('# Epic Knights: Addon mapping')
    L.append('')
    L.append('How every Epic Knights: Addon 2.5 item is made with Epic Knights TFC. All of this lives in the built-in `datapacks/addon` pack, which only loads when `magistuarmoryaddon` is installed, and every recipe in it also carries a `neoforge:mod_loaded` condition.')
    L.append('')
    L.append('Each number comes from the closest item in the original Knights of TerraFirma. Generated by `datagen/addon.py`.')
    L.append('')
    L.append('## Steel weapons')
    L.append('')
    L.append('Each Addon steel weapon keeps its own item and stats. Its crafting-table recipe is turned off. A forged steel blade or head is assembled with a hilt or pole into the weapon, keeping the forging bonus. Melting, heat, size and weight are copied from the matching original weapon, and the weapon joins that weapon\'s damage-type tag.')
    L.append('')
    L.append('| Addon weapon | Copied from | Why | New part | Part made by | Handle | Melts into (mB steel) | Tags |')
    L.append('|---|---|---|---|---|---|---|---|')
    for r in sorted(doc_weapons):
        L.append('| ' + ' | '.join(md_escape(x) for x in r) + ' |')
    L.append('')
    L.append('## Metal armor')
    L.append('')
    L.append('Routes follow the original\'s chains: helmets are a base helmet welded to a forged visor or brim, chestplates a half armor chestplate (or the Addon\'s own base) welded to forged arms, leggings knight pants welded to forged knees, and plain boots are forged on the anvil like the knight boots. Upgrades of an existing piece use a TFC advanced crafting recipe that keeps the base piece\'s forging bonus. Every new part copies the anvil input, tier and rules of the original part named.')
    L.append('')
    L.append('| Addon piece | Addon recipe kind | Route | Part made by | Melts into (mB steel) | Resistance set |')
    L.append('|---|---|---|---|---|---|')
    for r in sorted(doc_armor):
        L.append('| ' + ' | '.join(md_escape(x) for x in r) + ' |')
    L.append('')
    L.append('## Damage resistance')
    L.append('')
    L.append('Every Addon armor piece gets the TFC damage resistance of the closest original set. Darkened, gilded and silvered variants use their base piece\'s set. The six Maximilian helmets made from other Addon helmets use the Maximilian set.')
    L.append('')
    if untagged:
        L.append('The Addon leaves %s out of the Minecraft armor slot tags, so they are added to them here and take armor enchantments and TFC damage resistance like the rest.' % ', '.join(nm(i) for i in untagged))
    if no_resist:
        L.append('Variants of a piece the original gives no resistance set stay without one, like their base: %s.' % ', '.join('%s (from %s)' % (nm(i), nm(var_base[i])) for i in sorted(no_resist)))
        L.append('')
    L.append('| Set | Piercing | Slashing | Crushing | Pieces |')
    L.append('|---|---|---|---|---|')
    for s, items in sorted(resist_add.items()):
        v = sets[s]
        L.append('| %s | %s | %s | %s | %d |' % (s, v.get('piercing'), v.get('slashing'), v.get('crushing'), len(items)))
    L.append('')
    L.append('## Heat, melting and size data')
    L.append('')
    L.append('Metal armor melts into the steel it was made from. Heat capacity, temperatures, size and weight are copied from the piece named.')
    L.append('')
    L.append('| Addon piece | Melts into (mB steel) | Heat and size copied from | Amount |')
    L.append('|---|---|---|---|')
    for r in sorted(doc_data):
        L.append('| ' + ' | '.join(md_escape(x) for x in r) + ' |')
    L.append('')
    L.append('## Ingredient changes')
    L.append('')
    L.append('Recipes that stay on but use something TFC can\'t make get the TFC equivalent instead.')
    L.append('')
    L.append('| Recipe | Change |')
    L.append('|---|---|')
    for k, v in sorted(swaps_used.items()):
        L.append('| `%s` | %s |' % (k, md_escape(v)))
    if needs_gold_nugget:
        L.append('')
        L.append('Gold nuggets have no TFC source, so the pack adds an anvil recipe that splits a TFC gold ingot into gold nuggets, the way the original splits its metals into nuggets. Recipes that need it: %s.' % ', '.join('`%s`' % k for k in sorted(set(needs_gold_nugget))))
    L.append('')
    L.append('## Silver')
    L.append('')
    L.append('Silver gear is turned off like the original\'s silver: no recipe, size and weight only. This also turns off the gilded pieces that are made from silvered ones.')
    L.append('')
    for i in sorted(silver_items):
        L.append('- %s (`%s`)' % (nm(i), i))
    L.append('')
    made = set()
    for key, d in arecipes.items():
        if decisions[key]['status'] != 'off':
            made.add(result_id(d))
    made.update(main_by_result)
    addon_items = sorted(i for i in names if i.startswith(AD + ':'))
    ours = set()
    for rel, pth in walk(DATA):
        if '/recipe/' in '/' + rel:
            dd = load(pth)
            if dd.get('neoforge:conditions') != [{'type': 'neoforge:false'}] and isinstance(dd.get('result'), dict):
                ours.add(result_id(dd))
    none = [i for i in addon_items if i not in made and i not in ours and i not in silver_items]
    L.append('## Items the Addon gives no recipe')
    L.append('')
    L.append('The Addon ships no recipe or loot for these, so they stay creative-only, as they are in the Addon. Recipes that start from them are left as the Addon ships them.')
    L.append('')
    for i in none:
        L.append('- %s (`%s`)' % (nm(i), i))
    L.append('')
    L.append('## New items')
    L.append('')
    L.append('Registered only when the Addon is installed. Their textures are placeholders listed in `docs/placeholders.md`.')
    L.append('')
    L.append('- Weapon parts (%d): %s' % (len(new_parts['weapon']), ', '.join('`%s`' % p for p in new_parts['weapon'])))
    L.append('- Armor parts (%d): %s' % (len(new_parts['armor']), ', '.join('`%s`' % p for p in new_parts['armor'])))
    L.append('')
    p = os.path.join(PROJ, 'docs', 'addon-mapping.md')
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(L))


if __name__ == '__main__':
    main()

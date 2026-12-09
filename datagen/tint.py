import collections
import json
import os
import re
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from common import ARMOR_MODS as MODS, OPEN_HELMS, load, open_helm_pairs, parse_mod
from PIL import Image
import numpy as np

JARS = sys.argv[1]
PROJ = sys.argv[2]
DRY = '--dry' in sys.argv
PACK = os.path.join(PROJ, 'src', 'generated', 'resources', 'resourcepacks', 'overrides', 'assets')
GEN = os.path.join(PROJ, 'src', 'generated', 'resources')
EK, AL, AD = 'magistuarmory', 'antiquelegacy', 'magistuarmoryaddon'
SAT = 16
SIGMA = 14.0
SLOPE = (-0.3, 0.15)
GREY_METALS = ('steel', 'cast_iron')
PREFIX_METAL = (('steel_', 'steel'), ('iron_', 'cast_iron'), ('bronze_', 'bronze'), ('copper_', 'copper'))
ADDON_METAL = re.compile(r'steel|iron|chainmail|chain|plates|rings|lamellar')
CHANGED_LAYER = {
    EK + ':item/norman_helmet': 'the icon\'s first layer is now the dyed plume, not the helmet',
    EK + ':models/armor/norman_layer_1': 'the worn first layer is now the dyed plume, not the helmet',
    AL + ':models/armor/heddernheim_helmet_layer_1_overlay': 'the worn overlay is now the crest, not the helmet',
    AL + ':models/armor/iron_right_hand_manika': 'the gauntlet moved to its own worn layers; this texture is now only the strap',
}


def sat(p):
    return max(p[:3]) - min(p[:3])


def lum(p):
    return 0.299 * p[0] + 0.587 * p[1] + 0.114 * p[2]


def dyeable(ns):
    p = os.path.join(JARS, MODS[ns][0], 'data', 'minecraft', 'tags', 'item', 'dyeable.json')
    d = load(p)
    return {(v if isinstance(v, str) else v['id']).split(':')[1] for v in d['values'] if (v if isinstance(v, str) else v['id']).startswith(ns + ':')}


def ingredient_ids(node, acc):
    if isinstance(node, dict):
        for k, v in node.items():
            if k in ('item', 'tag', 'id') and isinstance(v, str):
                acc.append(v)
            else:
                ingredient_ids(v, acc)
    elif isinstance(node, list):
        for v in node:
            ingredient_ids(v, acc)


def heat_metals():
    found = {}
    for dp, _, fs in os.walk(GEN):
        if 'recipe' not in dp.replace(os.sep, '/'):
            continue
        for f in fs:
            if not f.endswith('.json'):
                continue
            d = load(os.path.join(dp, f))
            if d.get('type') != 'tfc:heating':
                continue
            fluid = d.get('result_fluid') or {}
            metal = (fluid.get('id') or '').split('/')[-1]
            acc = []
            ingredient_ids(d.get('ingredient'), acc)
            for i in acc:
                if metal and ':' in i and not i.startswith('#'):
                    found[i] = metal
    return found


def addon_metal_items(items):
    inputs = {}
    for ns, jar in ((AD, 'addon'), (EK, 'ek')):
        root = os.path.join(JARS, jar, 'data', ns, 'recipe')
        for dp, _, fs in os.walk(root):
            for f in fs:
                if not f.endswith('.json'):
                    continue
                d = load(os.path.join(dp, f))
                res = d.get('result')
                rid = (res.get('id') or res.get('item')) if isinstance(res, dict) else res
                if not isinstance(rid, str) or ':' not in rid:
                    continue
                acc = []
                ingredient_ids({k: v for k, v in d.items() if k != 'result'}, acc)
                if d.get('type') in ('minecraft:smelting', 'minecraft:blasting') and ADDON_METAL.search(rid):
                    for s in acc:
                        inputs.setdefault(s, []).append(rid)
                    continue
                inputs.setdefault(rid, []).extend(s for s in acc if 'template' not in s)
    metal = {i for i, ins in inputs.items() if any(ADDON_METAL.search(s) and s not in inputs for s in ins)}
    grew = True
    while grew:
        grew = False
        for i, ins in inputs.items():
            if i not in metal and any(s in metal for s in ins):
                metal.add(i)
                grew = True
    names = {i.split(':')[1] for i in metal}
    for item in items:
        if AD + ':' + item not in inputs and any(item.endswith('_' + m) for m in names):
            metal.add(AD + ':' + item)
    return {i.split(':')[1] for i in metal if i.startswith(AD + ':')}


class Mod:
    def __init__(self, ns):
        self.ns = ns
        self.assets = os.path.join(JARS, MODS[ns][0], 'assets', ns)
        self.items = parse_mod(JARS, ns)
        self.dye = dyeable(ns)
        self.models = {}
        folder = os.path.join(self.assets, 'models', 'item')
        for f in os.listdir(folder):
            if f.endswith('.json'):
                self.models[f[:-5]] = load(os.path.join(folder, f))
        for item in self.models:
            if not item.endswith(('_blocking', '_throwing')) and item not in self.items:
                self.items[item] = {'method': None, 'type': None, 'slot': None}

    def exists(self, rel):
        return os.path.exists(os.path.join(self.assets, 'textures', rel + '.png'))

    def uses(self):
        out = collections.defaultdict(list)
        for item, info in self.items.items():
            dyed = item in self.dye
            for model, m in self.models.items():
                if model != item and not (model.startswith(item + '_blocking') or model.startswith(item + '_throwing')):
                    continue
                tex = m.get('textures', {})
                keys = [k for k in tex if k != 'particle']
                for k, v in tex.items():
                    if isinstance(v, str) and v.startswith(self.ns + ':') and self.exists(v.split(':', 1)[1]):
                        rel = v.split(':', 1)[1]
                        out[rel].append({'item': item, 'base': k == 'layer0', 'dyed': dyed, 'icon': True, 'plain': keys == ['layer0'] and k == 'layer0'})
            stems = []
            if info['type']:
                layer = 2 if info['slot'] == 'LEGGINGS' else 1
                stems = ['%s_layer_%d' % (info['type'], layer), info['type']]
            elif info['method'] and 'Decoration' in info['method']:
                st = item[:-len('_decoration')] if item.endswith('_decoration') else item
                stems = [st, st + '_layer_1']
            for st in stems:
                for suffix, base in (('', True), ('_overlay', False)):
                    rel = 'models/armor/' + st + suffix
                    if self.exists(rel):
                        out[rel].append({'item': item, 'base': base, 'dyed': dyed, 'icon': False, 'plain': False})
        return out


def gate(metal):
    if metal is None:
        return lambda grey: np.ones_like(grey)
    if metal in GREY_METALS:
        return lambda grey: grey
    return lambda grey: ~grey


def pixels(img):
    a = np.asarray(img, dtype=np.int32).reshape(-1, 4)
    rgb = a[:, :3]
    grey = (rgb.max(axis=1) - rgb.min(axis=1)) <= SAT
    return a, rgb, grey, a[:, 3] > 0


class Field:
    def __init__(self, pairs, metal, prior=None, prior_weight=4.0):
        g = gate(metal)
        sums = collections.defaultdict(lambda: np.zeros(4))
        for src, dst in pairs:
            a, rgb, grey, opaque = pixels(src)
            b, rgb2, _, opaque2 = pixels(dst)
            use = opaque & opaque2 & g(grey)
            for x, y in zip(map(tuple, rgb[use]), rgb2[use] - rgb[use]):
                s = sums[x]
                s[:3] += y
                s[3] += 1
        self.metal = metal
        self.prior = prior
        self.prior_weight = prior_weight
        if sums:
            self.x = np.array(list(sums.keys()), dtype=np.float64)
            v = np.array(list(sums.values()))
            self.w = v[:, 3]
            self.d = v[:, :3] / self.w[:, None]
        else:
            self.x = np.zeros((0, 3))
            self.w = np.zeros(0)
            self.d = np.zeros((0, 3))

    def shift(self, colours):
        q = np.asarray(colours, dtype=np.float64)
        num = np.zeros((len(q), 3))
        den = np.full(len(q), 1.0)
        if len(self.x):
            dist = ((q[:, None, :] - self.x[None, :, :]) ** 2).sum(axis=2)
            k = self.w[None, :] * np.exp(-dist / (2 * SIGMA * SIGMA))
            num += k @ self.d
            den += k.sum(axis=1)
        if self.prior is not None:
            num += self.prior_weight * self.prior.shift(q)
            den += self.prior_weight
        return num / den[:, None]


def recolour(img, field, greys=True, keep_lum=False, keep=None):
    a, rgb, grey, opaque = pixels(img)
    use = opaque & gate(field.metal)(grey)
    if not greys:
        use &= ~grey
    if keep is not None:
        use &= ~np.asarray(keep, dtype=bool)
    if not use.any():
        return img.copy(), 0
    colours, inverse, counts = np.unique(rgb[use], axis=0, return_inverse=True, return_counts=True)
    d = field.shift(colours)
    weights = np.array([0.299, 0.587, 0.114])
    dl = d @ weights
    d -= dl[:, None]
    if not keep_lum:
        level = colours @ weights
        w = counts / counts.sum()
        mean_level = w @ level
        spread = w @ (level - mean_level) ** 2
        slope = (w @ ((level - mean_level) * (dl - w @ dl))) / spread if spread > 0 else 0.0
        slope = min(max(slope, SLOPE[0]), SLOPE[1])
        offset = w @ (dl - slope * level)
        d += (offset + slope * level)[:, None]
    new = np.clip(np.rint(colours + d), 0, 255).astype(np.int32)
    out = a.copy()
    out[np.flatnonzero(use), :3] = new[inverse.reshape(-1)]
    changed = int((out[:, :3] != a[:, :3]).any(axis=1).sum())
    return Image.fromarray(out.astype(np.uint8).reshape(img.height, img.width, 4), 'RGBA'), changed


def metal_of(rel, owners, metals):
    for o in owners:
        if o in metals:
            return metals[o]
    name = rel.rsplit('/', 1)[-1]
    for prefix, metal in PREFIX_METAL:
        if name.startswith(prefix):
            return metal
    return None


def main():
    heat = heat_metals()
    report = []
    actions = collections.Counter()
    learned = {}
    mods = {}
    for ns in (EK, AL):
        mod = Mod(ns)
        mods[ns] = mod
        uses = mod.uses()
        metals = {i.split(':')[1]: m for i, m in heat.items() if i.startswith(ns + ':')}
        ov_root = os.path.join(PACK, ns, 'textures')
        per_metal_pairs = collections.defaultdict(list)
        overrides = {}
        for dp, _, fs in os.walk(ov_root):
            for f in fs:
                if not f.endswith('.png'):
                    continue
                rel = os.path.relpath(os.path.join(dp, f), ov_root).replace(os.sep, '/')[:-4]
                if not mod.exists(rel):
                    continue
                src = Image.open(os.path.join(mod.assets, 'textures', rel + '.png')).convert('RGBA')
                dst = Image.open(os.path.join(dp, f)).convert('RGBA')
                same = src.size == dst.size and all(bool(a[3]) == bool(b[3]) for a, b in zip(src.get_flattened_data(), dst.get_flattened_data()))
                owners = [u['item'] for u in uses.get(rel, [])]
                metal = metal_of(rel, owners, metals)
                overrides[rel] = (src, dst, same, metal)
                if same and metal:
                    per_metal_pairs[metal].append((src, dst))
        maps = {m: Field(p, m) for m, p in per_metal_pairs.items()}
        learned[ns] = maps
        for rel, (src, dst, same, metal) in sorted(overrides.items()):
            key = ns + ':' + rel
            path = os.path.join(ov_root, rel + '.png')
            if key in CHANGED_LAYER:
                actions['removed'] += 1
                report.append('removed\t%s\t%s' % (key, CHANGED_LAYER[key]))
                if not DRY:
                    os.remove(path)
                continue
            if same:
                continue
            u = uses.get(rel, [])
            if u and all(x['plain'] for x in u):
                continue
            if src.size != dst.size:
                continue
            img, changed = recolour(src, Field([(src, dst)], metal, maps.get(metal)))
            actions['redrawn'] += 1
            report.append('redrawn\t%s\t%s\t%d pixels' % (key, metal, changed))
            if not DRY:
                img.save(path)
        for rel, us in sorted(uses.items()):
            key = ns + ':' + rel
            if rel in overrides and key not in CHANGED_LAYER:
                continue
            metal_owners = [x for x in us if x['item'] in metals]
            if not metal_owners:
                continue
            metal = metals[metal_owners[0]['item']]
            if metal not in maps:
                continue
            dyed_base = all(x['base'] and x['dyed'] for x in metal_owners)
            src = Image.open(os.path.join(mod.assets, 'textures', rel + '.png')).convert('RGBA')
            img, changed = recolour(src, maps[metal], greys=not dyed_base, keep_lum=dyed_base)
            if changed < 8:
                continue
            path = os.path.join(ov_root, rel + '.png')
            actions['added'] += 1
            report.append('added\t%s\t%s\t%d pixels\t%s' % (key, metal, changed, ', '.join(sorted({x['item'] for x in metal_owners}))))
            if not DRY:
                os.makedirs(os.path.dirname(path), exist_ok=True)
                img.save(path)

    ad = Mod(AD)
    metal_items = addon_metal_items(ad.items)
    uses = ad.uses()
    out_root = os.path.join(PACK, AD, 'textures')
    if not DRY and os.path.isdir(out_root):
        shutil.rmtree(out_root)
    steel = learned[EK]['steel']
    for rel, us in sorted(uses.items()):
        metal_owners = [x for x in us if x['item'] in metal_items]
        if not metal_owners:
            continue
        if all(x['base'] and x['dyed'] for x in metal_owners):
            continue
        src = Image.open(os.path.join(ad.assets, 'textures', rel + '.png')).convert('RGBA')
        keep = None
        mixed = [x for x in us if not x['icon']]
        if mixed and any(x['base'] and x['dyed'] for x in metal_owners) and not rel.endswith('_overlay'):
            keep = region_keep(src, metal_owners, ad)
        img, changed = recolour(src, steel, keep_lum=True, keep=keep)
        if not changed:
            continue
        actions['addon'] += 1
        report.append('addon\t%s:%s\t%d pixels\t%s' % (AD, rel, changed, ', '.join(sorted({x['item'] for x in metal_owners}))))
        if not DRY:
            path = os.path.join(out_root, rel + '.png')
            os.makedirs(os.path.dirname(path), exist_ok=True)
            img.save(path)
    open_helms(heat, learned[EK], steel, metal_items, report, actions)
    os.makedirs(os.path.join(PROJ, 'build'), exist_ok=True)
    with open(os.path.join(PROJ, 'build', 'tint-report.txt'), 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(report) + '\n')
    print('tint%s: %s' % (' (dry run)' if DRY else '', dict(actions)))


def open_helms(heat, ek_maps, steel, metal_items, report, actions):
    assets = os.path.join(JARS, 'openhelms', 'assets', OPEN_HELMS)
    out_root = os.path.join(PACK, OPEN_HELMS, 'textures')
    if not DRY and os.path.isdir(out_root):
        shutil.rmtree(out_root)
    done = set()
    for closed, opened in open_helm_pairs(JARS):
        ns, name = closed.split(':')
        if ns == EK:
            field, keep_lum = ek_maps.get(heat.get(closed)), False
        else:
            field, keep_lum = (steel if name in metal_items else None), True
        if field is None:
            report.append('open helm skipped\t%s\tits closed helmet %s is not recoloured' % (opened, closed))
            continue
        open_name = opened.split(':')[1]
        rels = ['models/armor/%s_layer_1' % open_name]
        model = os.path.join(assets, 'models', 'item', open_name + '.json')
        if os.path.exists(model):
            rels += [v.split(':', 1)[1] for v in load(model).get('textures', {}).values() if isinstance(v, str) and v.startswith(OPEN_HELMS + ':')]
        for rel in rels:
            src_path = os.path.join(assets, 'textures', rel + '.png')
            if rel in done or not os.path.exists(src_path):
                continue
            done.add(rel)
            img, changed = recolour(Image.open(src_path).convert('RGBA'), field, keep_lum=keep_lum)
            if not changed:
                continue
            actions['open helms'] += 1
            report.append('open helm\t%s:%s\t%d pixels\t%s' % (OPEN_HELMS, rel, changed, closed))
            if not DRY:
                path = os.path.join(out_root, rel + '.png')
                os.makedirs(os.path.dirname(path), exist_ok=True)
                img.save(path)


REGIONS = {
    'HELMET': [(0, 0, 64, 16)],
    'CHESTPLATE': [(16, 16, 40, 32), (40, 16, 56, 32)],
    'BOOTS': [(0, 16, 16, 32)],
    'LEGGINGS': [(16, 16, 40, 32), (0, 16, 16, 32)],
}


def region_keep(img, owners, mod):
    scale = img.width / 64.0
    keep = [True] * (img.width * img.height)
    for o in owners:
        if o['base'] and o['dyed']:
            continue
        slot = mod.items.get(o['item'], {}).get('slot')
        for x0, y0, x1, y1 in REGIONS.get(slot, []):
            for y in range(int(y0 * scale), min(img.height, int(y1 * scale))):
                for x in range(int(x0 * scale), min(img.width, int(x1 * scale))):
                    keep[y * img.width + x] = False
    return keep


if __name__ == '__main__':
    main()

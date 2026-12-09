import bisect
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from common import NEW, load, strip_metal

PART_ENDS = ('_blade', '_head')
BINS = 48


def roots(proj):
    return [os.path.join(proj, 'src', 'main', 'resources', 'assets'),
            os.path.join(proj, 'src', 'generated', 'resources', 'assets')]


def item_folder(proj, which):
    return os.path.join(roots(proj)[which], NEW, 'textures', 'item')


def tex_path(proj, rl):
    ns, path = rl.split(':', 1)
    for root in roots(proj):
        p = os.path.join(root, ns, 'textures', path + '.png')
        if os.path.exists(p):
            return p
    return None


def lum(p):
    return 0.299 * p[0] + 0.587 * p[1] + 0.114 * p[2]


def opaque(img):
    return [p for p in img.convert('RGBA').get_flattened_data() if p[3]]


def palettes(proj, skip):
    from PIL import Image
    pixels = {}
    for which in (0, 1):
        folder = item_folder(proj, which)
        if not os.path.isdir(folder):
            continue
        for f in sorted(os.listdir(folder)):
            name = f[:-4]
            if not f.endswith('.png') or name in skip or not name.endswith(PART_ENDS):
                continue
            metal, _ = strip_metal(name)
            if metal:
                pixels.setdefault(metal, []).extend(opaque(Image.open(os.path.join(folder, f))))
    out = {}
    for metal, px in pixels.items():
        px.sort(key=lum)
        bins = []
        for b in range(BINS):
            lo = len(px) * b // BINS
            chunk = px[lo:max(len(px) * (b + 1) // BINS, lo + 1)]
            bins.append(tuple(sum(c[i] for c in chunk) / len(chunk) for i in range(3)))
        out[metal] = ([lum(p) for p in px], bins)
    return out


def quantile(lums, value):
    lo = bisect.bisect_left(lums, value)
    hi = bisect.bisect_right(lums, value)
    return ((lo + hi) / 2) / len(lums)


def colour_at(bins, q):
    x = min(max(q * BINS - 0.5, 0), BINS - 1)
    i = int(x)
    j = min(i + 1, BINS - 1)
    t = x - i
    return tuple(round(bins[i][k] * (1 - t) + bins[j][k] * t) for k in range(3))


def recolour(img, pal, src_metal, dst_metal):
    if src_metal not in pal or dst_metal not in pal:
        raise SystemExit('no palette for %s or %s, known: %s' % (src_metal, dst_metal, ', '.join(sorted(pal))))
    src_lums = pal[src_metal][0]
    dst_bins = pal[dst_metal][1]
    img = img.convert('RGBA')
    out = img.copy()
    for y in range(img.height):
        for x in range(img.width):
            p = img.getpixel((x, y))
            if p[3]:
                out.putpixel((x, y), colour_at(dst_bins, quantile(src_lums, lum(p))) + (p[3],))
    return out


def write_doc(proj, entries, drawn, pal):
    rows = ['# Placeholder textures', '',
            'These item textures are stand-ins until an artist draws real ones. `datagen/placeholders.py` makes each one from the source texture listed, so it looks like the closest existing part.', '',
            '## Replacing one', '',
            "Draw the new 16x16 texture in the style of the original's parts: drawn diagonally from bottom left to top right, black outline, light from the top left. Save it as `src/main/resources/assets/epicknightstfc/textures/item/<texture>.png` and run the datagen again. The placeholder step leaves any texture found there alone and deletes its generated copy.", '',
            'To make another metal of a part, recolour it:', '',
            '```', 'py -I datagen/placeholders.py <project folder> --recolour <texture.png> <from metal> <to metal> <out.png>', '```', '',
            "The palettes come from the original's blades and heads, so the metals are %s." % ', '.join(sorted(pal)) if pal else '', '']
    groups = [('route', 'Epic Knights items given a TFC route'), ('addon', 'Epic Knights: Addon parts')]
    for key, title in groups:
        chosen = [e for e in entries if e.get('group') == key and e['target'] not in drawn]
        if not chosen:
            continue
        rows += ['## %s (%d)' % (title, len(chosen)), '', '| Texture | Made from | Why |', '|---|---|---|']
        for e in chosen:
            src = e['source'].split(':', 1)[1].rsplit('/', 1)[-1]
            how = src if e['mode'] == 'copy' else '%s, recoloured to %s' % (src, e['to'])
            rows.append('| `%s` | `%s` | %s |' % (e['target'], how, e['note']))
        rows.append('')
    if drawn:
        rows += ['## Already drawn (%d)' % len(drawn), '', ', '.join('`%s`' % t for t in sorted(drawn)), '']
    with open(os.path.join(proj, 'docs', 'placeholders.md'), 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(rows))


def generate(proj):
    from PIL import Image
    entries = load(os.path.join(proj, 'datagen', 'placeholders.json'))
    targets = {e['target'] for e in entries}
    pal = palettes(proj, targets)
    drawn = set()
    pending = []
    for e in entries:
        gen = os.path.join(item_folder(proj, 1), e['target'] + '.png')
        if os.path.exists(os.path.join(item_folder(proj, 0), e['target'] + '.png')):
            drawn.add(e['target'])
            if os.path.exists(gen):
                os.remove(gen)
        else:
            pending.append(e)
    made = []
    while pending:
        left = []
        for e in pending:
            src = tex_path(proj, e['source'])
            if src is None:
                left.append(e)
                continue
            dst = os.path.join(item_folder(proj, 1), e['target'] + '.png')
            if e['mode'] == 'copy':
                shutil.copyfile(src, dst)
            elif e['mode'] == 'recolour':
                src_metal, _ = strip_metal(e['source'].rsplit('/', 1)[-1])
                recolour(Image.open(src), pal, src_metal, e['to']).save(dst)
            else:
                raise SystemExit('unknown mode %s for %s' % (e['mode'], e['target']))
            made.append(e['target'])
        if len(left) == len(pending):
            raise SystemExit('no source texture for: %s' % ', '.join(e['target'] for e in left))
        pending = left
    write_doc(proj, entries, drawn, pal)
    print('placeholders written:', len(made), 'already drawn:', len(drawn))


def main():
    proj = sys.argv[1]
    if len(sys.argv) > 2 and sys.argv[2] == '--recolour':
        from PIL import Image
        src, src_metal, dst_metal, out = sys.argv[3:7]
        targets = {e['target'] for e in load(os.path.join(proj, 'datagen', 'placeholders.json'))}
        recolour(Image.open(src), palettes(proj, targets), src_metal, dst_metal).save(out)
        print('recoloured', src, src_metal, '->', dst_metal, 'into', out)
        return
    generate(proj)


if __name__ == '__main__':
    main()

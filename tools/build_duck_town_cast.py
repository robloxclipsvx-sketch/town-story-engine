"""Build Moxie and Flip from bundled R6 geometry with original outfits and colors."""
import copy
import io
import json
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
BUILT = ROOT / 'assets' / 'avatars_classic'
RECIPES = ROOT / 'avatars_classic'
PARTS = {'torso': 'Torso', 'leftarm': 'Left Arm', 'rightarm': 'Right Arm', 'leftleg': 'Left Leg', 'rightleg': 'Right Leg'}
CAST = {
    'moxie': {'role': 'the fearless prankster who thinks every warning is a dare', 'height': 1.0,
              'skin': '#A65B43', 'hair': 'lily', 'hair_colors': ('#861950', '#FF71B4'), 'hair_tint': '#FF63AB',
              'top': {'style': 'hoodie', 'color': '#7946D8', 'trim': '#20364E', 'inner': '#F9FAFF'},
              'bottom': {'style': 'jeans', 'color': '#26344F', 'shoes': '#FF5B98', 'sole': '#FFF3D5'},
              'emblem': 'smile', 'emblem_color': '#FFE26B', 'emblem_outline': '#192A49'},
    'flip': {'role': 'the junior town safety officer; anxious, rule-loving and secretly heroic', 'height': 1.0,
             'skin': '#E3AE80', 'hair': 'ben', 'hair_colors': ('#075765', '#64F6F2'), 'hair_tint': '#5BE8EC',
             'top': {'style': 'jacket', 'color': '#F8BF2E', 'trim': '#1D3153', 'inner': '#FFF2C7'},
             'bottom': {'style': 'jeans', 'color': '#28456F', 'shoes': '#36D9E8', 'sole': '#F3F8FF'},
             'emblem': 'shield', 'emblem_color': '#FFFFFF', 'emblem_outline': '#1D3153'},
}


def rgb(color):
    color = color.lstrip('#')
    return [int(color[i:i+2], 16) / 255 for i in (0, 2, 4)]


def read_avatar(name):
    return json.loads((BUILT / name / 'avatar.json').read_text(encoding='utf8'))


def atlas(base, cfg):
    sys.path.insert(0, str(ROOT))
    from rbx import outfit
    original = outfit.parse_mesh, outfit.roblox_content_dir, getattr(outfit, 'open', None)
    try:
        outfit.roblox_content_dir = lambda: '/unused-bundled-r6-meshes'
        outfit.open = lambda path, mode: io.BytesIO(Path(path).stem.encode())
        outfit.parse_mesh = lambda data: base['parts'][PARTS[data.decode()]]
        im = outfit.paint_atlas({'skin': cfg['skin'], 'top': cfg['top'], 'bottom': cfg['bottom']}, scale=2)
    finally:
        outfit.parse_mesh, outfit.roblox_content_dir = original[:2]
        if original[2] is None:
            del outfit.open
        else:
            outfit.open = original[2]
    w, h = im.size
    def uv(x, y):
        return (round((0.0332 + (y + 0.935) / 1.87 * (0.1543 - 0.0332)) * w),
                round((0.12891 + (0.935 - x) / 1.87 * (0.37109 - 0.12891)) * h))
    d = ImageDraw.Draw(im)
    def box(a, b):
        return (min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1]))
    if cfg['emblem'] == 'smile':
        d.ellipse(box(uv(-0.34, 0.60), uv(0.34, -0.08)), fill=cfg['emblem_outline'])
        d.ellipse(box(uv(-0.28, 0.54), uv(0.28, -0.02)), fill=cfg['emblem_color'])
        for x in (-0.12, 0.12):
            d.ellipse(box(uv(x-0.035, 0.36), uv(x+0.035, 0.28)), fill=cfg['emblem_outline'])
        d.line([uv(-0.18, 0.18), uv(-0.11, 0.11), uv(0, 0.08), uv(0.11, 0.11), uv(0.18, 0.18)], fill=cfg['emblem_outline'], width=7)
    else:
        shape = [uv(x, y) for x, y in [(-0.32,0.58),(0.32,0.58),(0.30,0.14),(0,-0.18),(-0.30,0.14)]]
        d.polygon(shape, fill=cfg['emblem_outline'])
        d.polygon([uv(x, y) for x, y in [(-0.22,0.48),(0.22,0.48),(0.20,0.13),(0,-0.07),(-0.20,0.13)]], fill=cfg['emblem_color'])
        d.line([uv(-0.12,0.23),uv(0,0.10),uv(0.14,0.37)], fill=cfg['emblem_outline'], width=6)
    for y in (-0.48, -0.57):
        d.line([uv(-0.35, y), uv(0.35, y)], fill=cfg['emblem_color'], width=5)
    return im


def recolor(src, out, colors):
    im = Image.open(src).convert('RGBA')
    a = np.asarray(im).astype(np.float32)
    lum = a[:, :, :3] @ np.array([0.2126, 0.7152, 0.0722], dtype=np.float32) / 255.0
    v = np.power(lum, 0.63)[..., None]
    dark = np.array([int(c[i:i+2], 16) for c in [colors[0].lstrip('#')] for i in (0, 2, 4)], dtype=np.float32)
    light = np.array([int(c[i:i+2], 16) for c in [colors[1].lstrip('#')] for i in (0, 2, 4)], dtype=np.float32)
    a[:, :, :3] = dark + (light - dark) * v
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA').save(out)


def build(name, cfg):
    base = read_avatar('ben')
    out = BUILT / name
    out.mkdir(parents=True, exist_ok=True)
    data = copy.deepcopy(base)
    data['name'], data['height'] = name, cfg['height']
    data['parts']['Head']['color'] = rgb(cfg['skin'])
    data['accessories'] = []
    for source in read_avatar(cfg['hair'])['accessories']:
        if 'hair' not in source['name'].lower() and 'ponytail' not in source['name'].lower():
            continue
        acc = copy.deepcopy(source)
        acc['name'] = f'{name.title()} original {acc["name"]}'
        acc['tint'] = [1.0, 1.0, 1.0]
        if acc.get('texture'):
            recolor(BUILT / cfg['hair'] / acc['texture'], out / acc['texture'], cfg['hair_colors'])
        data['accessories'].append(acc)
    if not data['accessories']:
        raise RuntimeError(f'no hair for {name}')
    (out / 'avatar.json').write_text(json.dumps(data, separators=(',', ':')), encoding='utf8')
    atlas(base, cfg).save(out / 'body.png')
    shutil.copy2(ROOT / 'assets' / 'generated' / 'faces_classic' / 'neutral.png', out / 'face.png')
    recipe = {'name': name, 'role': cfg['role'], 'height': cfg['height'],
              'body_colors': {k: cfg['skin'] for k in ('head', 'torso', 'left_arm', 'right_arm', 'left_leg', 'right_leg')},
              'face': 'assets/generated/faces_classic/neutral.png', 'outfit': {'top': cfg['top'], 'bottom': cfg['bottom']},
              'accessories': [a['id'] for a in data['accessories']],
              'original_design': {'emblem': cfg['emblem'], 'hair_tint': cfg['hair_tint'], 'hair_source': cfg['hair'],
                                  'builder': 'tools/build_duck_town_cast.py'}}
    RECIPES.mkdir(exist_ok=True)
    (RECIPES / f'{name}.json').write_text(json.dumps(recipe, indent=2) + '\n', encoding='utf8')
    print(name, len(data['parts']), len(data['accessories']))


if __name__ == '__main__':
    for name, config in CAST.items():
        build(name, config)

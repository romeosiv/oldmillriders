"""Prépare une seule fois les données des trips (trips.json) et les photos légères (img/). Les originaux restent à la racine."""
import json, os, re, sys, html, math, unicodedata
from PIL import Image, ImageOps
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(R)

def photo(src, dst, cote, qualite=76, cadre=None):
    if os.path.exists(dst):
        return Image.open(dst).size
    im = ImageOps.exif_transpose(Image.open(src)).convert('RGB')
    im = ImageOps.fit(im, cadre) if cadre else im
    im.thumbnail((cote, cote))
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    im.save(dst, quality=qualite, method=5)
    return im.size

if __name__ == '__main__':
    T = json.load(open('_outils/trips.json'))
    for t in T:
        d = f"img/trips/{t['slug']}"
        photo(t['couverture'], f'{d}/carte.webp', 900, cadre=(900, 675))
        photo(t['couverture'], f'{d}/grande.webp', 1800)
        t['photos'] = []
        for i, src in enumerate(t['sources'], 1):
            if src.endswith('.mp4'):
                w, h = photo(src[:-4] + '.jpg', f'{d}/{i:02}.webp', 1500) if os.path.exists(src[:-4] + '.jpg') else (0, 0)
                t['photos'].append(dict(f=f'{i:02}', w=w, h=h, video=src)); continue
            w, h = photo(src, f'{d}/{i:02}.webp', 1500)
            photo(src, f'{d}/{i:02}-p.webp', 640)
            t['photos'].append(dict(f=f'{i:02}', w=w, h=h))
    json.dump(T, open('_outils/trips.json', 'w'), ensure_ascii=False, indent=1)

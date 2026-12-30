"""Fait entrer dans le générateur (_outils/) les trips ajoutés depuis la page /ajouter/.
   À lancer depuis la branche du générateur :
   python3 CHEMIN_DU_CLONE_DE_MAIN/_ajouts/importer.py CHEMIN_DU_GENERATEUR
   Un trip déjà importé est ignoré."""
import glob, json, os, shutil, sys
from PIL import Image
main, gen = os.path.dirname(os.path.dirname(os.path.abspath(__file__))), os.path.abspath(sys.argv[1])
charger = lambda f: json.load(open(f, encoding='utf-8'))
def ecrire(o, f, **k): json.dump(o, open(f, 'w', encoding='utf-8'), ensure_ascii=False, **k)
T, V = charger(f'{gen}/_outils/trips.json'), charger(f'{gen}/_outils/villes.json')
for f in sorted(glob.glob(f'{main}/_ajouts/*.json')):
    s = charger(f); slug = s['slug']
    if any(t['slug'] == slug for t in T): print('déjà là :', slug); continue
    d = f'img/trips/{slug}'; os.makedirs(f'{gen}/{d}', exist_ok=True)
    def image(src, nom):
        if src.endswith('.webp'): shutil.copy(f'{main}/{src}', f'{gen}/{d}/{nom}.webp')
        else: Image.open(f'{main}/{src}').save(f'{gen}/{d}/{nom}.webp', quality=80, method=5)
    image(s['carte'], 'carte'); image(s['grande'], 'grande'); photos = []
    for i, p in enumerate(s['photos'], 1):
        image(p['f'], f'{i:02}'); image(p['p'], f'{i:02}-p'); photos.append(dict(f=f'{i:02}', w=p['w'], h=p['h']))
    shutil.copy(f"{main}/{s['dossier']}{s['gpx']}", f"{gen}/{s['gpx']}")
    t = {k: s[k] for k in ('slug', 'titre', 'region', 'km', 'jours', 'niveau', 'terrain', 'altitude', 'paysages', 'texte', 'gpx', 'points_de_passage')}
    T.insert(0, dict(n=max(x['n'] for x in T) + 1, **t, couverture=f'{d}/grande.webp', sources=[f"{d}/{p['f']}.webp" for p in photos], photos=photos))
    V[slug] = s['villes']; ecrire(s['trace'], f'{gen}/_outils/trace-{slug}.json', separators=(',', ':'))
    print('importé :', slug)
ecrire(T, f'{gen}/_outils/trips.json', indent=1); ecrire(V, f'{gen}/_outils/villes.json', indent=0)

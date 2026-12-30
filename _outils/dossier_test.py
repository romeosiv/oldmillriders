"""Écrit le site de test dans un sous-dossier du site actuel (oldmillriders.fr/version-test/).
   python3 _outils/dossier_test.py CHEMIN/version-test"""
import glob, json, os, re, shutil, subprocess, sys
d = os.path.abspath(sys.argv[1]); base = '/' + os.path.basename(d)
os.makedirs(d, exist_ok=True)
for f in os.listdir(d):
    if f != 'ajouter':  # l'appli d'ajout de trips, faite à part
        f = os.path.join(d, f); shutil.rmtree(f) if os.path.isdir(f) else os.remove(f)
subprocess.run([sys.executable, '_outils/site.py', '--test', d], check=True)
os.remove(f'{d}/_headers'); os.remove(f'{d}/robots.txt'); os.remove(f'{d}/404.html')
for f in glob.glob(f'{d}/**/*.html', recursive=True):
    if f.startswith(f'{d}/ajouter/'): continue
    h = open(f).read()
    h = re.sub(r'((?:href|src|poster|action|data-[a-z]+)=")/(?!/)', rf'\1{base}/', h)
    h = re.sub(r'(srcset=")([^"]*)', lambda m: m[1] + re.sub(r'(^|, *)/(?!/)', rf'\1{base}/', m[2]), h)
    open(f, 'w').write(h)
f = f'{d}/assets/site.js'; s = open(f).read(); a = "new URL('/shop/"
assert s.count(a) == 1
open(f, 'w').write(s.replace(a, f"new URL('{base}/shop/"))
f = f'{d}/assets/appli.webmanifest'; m = json.load(open(f))
m['start_url'] = m['scope'] = base + '/'; m['name'] = m['short_name'] = 'OMR Test'
for i in m['icons']: i['src'] = base + i['src']
json.dump(m, open(f, 'w'), indent=1)

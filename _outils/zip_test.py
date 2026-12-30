"""Fabrique le zip du site de test, sous les 25 Mo acceptés par cloudflare.com/drop.
   python3 _outils/zip_test.py DOSSIER_VIDE FICHIER.zip
   Seule la copie est allégée (photos et vidéo) : les fichiers du vrai site ne changent pas."""
import glob, os, shutil, subprocess, sys, zipfile
from concurrent.futures import ProcessPoolExecutor
from PIL import Image

def leger(f):
    i = Image.open(f)
    i.thumbnail((840, 840), Image.LANCZOS)
    i.save(f + '.tmp', 'WEBP', quality=42, method=6)
    if os.path.getsize(f + '.tmp') < os.path.getsize(f): os.replace(f + '.tmp', f)
    else: os.remove(f + '.tmp')

if __name__ == '__main__':
    d, z = sys.argv[1:3]
    os.makedirs(d, exist_ok=True)
    if os.listdir(d): sys.exit('le dossier doit être vide')
    subprocess.run([sys.executable, '_outils/site.py', '--test', d], check=True)
    with ProcessPoolExecutor() as p: list(p.map(leger, glob.glob(f'{d}/img/trips/**/*.webp', recursive=True)))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'auvergne.mp4', '-vf', 'scale=960:-2', '-c:v', 'libx264', '-crf', '30', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '96k', '-movflags', '+faststart', f'{d}/auvergne.mp4'], check=True)
    # noms simples et aucun fichier spécial : le noindex est déjà dans chaque page
    os.remove(f'{d}/_headers')
    os.rename(f'{d}/assets/leaflet/LICENSE', f'{d}/assets/leaflet/license.txt')
    os.rename(f'{d}/moireLe BoisdOingt.gpx', f'{d}/moire-le-bois-d-oingt.gpx')
    for f in glob.glob(f'{d}/**/*.html', recursive=True):
        t = open(f).read()
        if 'moireLe%20BoisdOingt' in t: open(f, 'w').write(t.replace('moireLe%20BoisdOingt', 'moire-le-bois-d-oingt'))
    with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED) as a:  # sans entrées de dossier
        for r, _, fs in sorted(os.walk(d)):
            for f in sorted(fs): a.write(os.path.join(r, f), os.path.relpath(os.path.join(r, f), d))
    gros = [f for f in glob.glob(f'{d}/**/*', recursive=True) if os.path.isfile(f) and os.path.getsize(f) > 4.8e6]
    if gros: sys.exit(f'plus de 5 Mo : {gros}')
    mo = os.path.getsize(z) / 1e6
    print(f'{mo:.1f} Mo')
    if mo > 23.5: sys.exit('trop lourd pour Cloudflare Drop (25 Mo)')

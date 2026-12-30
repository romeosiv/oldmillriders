"""Fabrique le zip du site de test, sous les 25 Mo acceptés par cloudflare.com/drop.
   python3 _outils/zip_test.py DOSSIER_VIDE FICHIER.zip
   Seule la copie est allégée (photos et vidéo) : les fichiers du vrai site ne changent pas."""
import glob, os, shutil, subprocess, sys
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
    shutil.make_archive(z[:-4], 'zip', d)
    mo = os.path.getsize(z) / 1e6
    print(f'{mo:.1f} Mo')
    if mo > 23.5: sys.exit('trop lourd pour Cloudflare Drop (25 Mo)')

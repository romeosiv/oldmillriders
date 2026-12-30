"""Arrête si un trip importé depuis l'appli (couverture dans img/trips/) a été retiré de main par Romeo.
   python3 _outils/trips_retires.py CLONE_DE_MAIN"""
import json, os, sys
r = [t['slug'] for t in json.load(open('_outils/trips.json')) if t['couverture'].startswith('img/trips/') and not os.path.exists(f"{sys.argv[1]}/_ajouts/{t['slug']}.json")]
if r: sys.exit(f"à retirer de trips.json, car retiré depuis l'appli : {r}")

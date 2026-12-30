#!/bin/sh
# Régénère version-test/ dans un clone de main, après avoir repris les trips ajoutés par Romeo depuis l'appli.
#   sh _outils/preparer_test.sh CLONE_DE_MAIN      (ne publie rien : vérifier, puis committer dans le clone)
set -e
cd "$(dirname "$0")/.."
git -C "$1" fetch -q origin main
[ -z "$(git -C "$1" status --porcelain)" ] || { echo "le clone a des changements non committés"; exit 1; }
git -C "$1" checkout -q --detach origin/main
[ ! -f "$1/_ajouts/importer.py" ] || python3 "$1/_ajouts/importer.py" "$PWD"
python3 _outils/trips_retires.py "$1"
python3 _outils/site.py
python3 _outils/dossier_test.py "$1/version-test"
git -C "$1" status --short

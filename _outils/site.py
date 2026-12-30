"""Fabrique toutes les pages du site à partir des textes ci-dessous et de trips.json.
   python3 _outils/site.py                    écrit les pages à la racine du dépôt
   python3 _outils/site.py --test DOSSIER     écrit un site de test complet, à héberger à une autre adresse (caché de Google)
   python3 _outils/site.py --apercu DOSSIER   écrit une copie à ouvrir hors ligne (liens relatifs, rien n'est envoyé)"""
import base64, json, math, os, re, shutil, sys
from urllib.parse import quote
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(R)
APERCU = sys.argv[2] if len(sys.argv) > 2 and sys.argv[1] == '--apercu' else None
TEST = sys.argv[2] if len(sys.argv) > 2 and sys.argv[1] == '--test' else None
DOM, MAIL, IG = 'https://oldmillriders.fr', 'team@oldmillriders.fr', 'https://www.instagram.com/old_mill_riders/'
FORM = 'https://docs.google.com/forms/d/e/1FAIpQLSeWCsgR-2JmqIF3gpvUY6dFdYXxhUgeDT7Bw0baK5dUGDgXwg/viewform?embedded=true'
IGI = '<svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.2" cy="6.8" r=".6"/></svg>'
JOUER = '<circle cx="12" cy="12" r="12" fill="#0d0d0d"/><path d="M9.5 7.5v9l7-4.5z" fill="#fff"/>'
APPLI = '' if APERCU else '\n<link rel="manifest" href="/assets/appli.webmanifest"><link rel="apple-touch-icon" href="/img/appli-180.png"><meta name="theme-color" content="#0d0d0d"><meta name="apple-mobile-web-app-title" content="Old Mill Riders">'
PAGES = []
BANDEAU = '\n<p class="pad" style="background:#fff;font-size:15px;padding-block:6px">Version de test. Le site officiel est <a href="https://oldmillriders.fr/">oldmillriders.fr</a>.</p>' if TEST else ''

def ecrire(url, h):
    h = re.sub(r'>[^<]+', lambda m: re.sub(r' (?=[!?:;»])|(?<=«) ', '\u00a0', m[0]), h)  # espaces insécables
    if APERCU:
        h = re.sub(r' data-(?:grande|leaflet)="[^"]*"', '', h)
        h = re.sub(r'(<img[^>]* src=")/(img/[^"]+)', lambda m: m[1] + 'data:image/' + m[2].split('.')[-1] + ';base64,' + base64.b64encode(open(m[2], 'rb').read()).decode(), h)
        h = re.sub(r'<iframe class="formulaire".*?</iframe>', '<p class="blanc" style="padding:28px">Aperçu : ici s’affichera ton formulaire Google actuel.</p>', h)
        prof = url.strip('/').count('/') + 1 if url.strip('/') and url.endswith('/') else 0
        haut = '../' * prof
        def rel(m):
            u = m[2]
            chemin, ancre = (u.split('#') + [''])[:2]
            if not chemin or chemin.endswith('/'): chemin += 'index.html'
            return m[1] + haut + chemin + ('#' + ancre if ancre else '') + '"'
        h = re.sub(r'((?:href|src|poster|data-[a-z]+)=")/(?!/)([^"]*)"', rel, h)
    f = os.path.join(APERCU or TEST or '.', url.strip('/') + ('/index.html' if url.strip('/') else 'index.html') if url.endswith('/') else url.lstrip('/'))
    os.makedirs(os.path.dirname(f) or '.', exist_ok=True)
    open(f, 'w').write(h)

def page(url, titre, desc, corps, actif='', image='/img/accueil.webp', index=True):
    if index: PAGES.append(url)
    nav = ''.join(f'<a href="{u}"{" aria-current=page" if u == actif else ""}>{t}</a>' for t, u in [('Shop', '/shop/'), ('Trips', '/trips/'), ('La Bande', '/la-bande/')])
    robots = '' if index and not APERCU and not TEST else '\n<meta name="robots" content="noindex">'
    t = titre if url == '/' else titre + ' | Old Mill Riders'
    ecrire(url, f'''<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{t}</title>
<meta name="description" content="{desc}">{robots}
<link rel="canonical" href="{DOM}{url}">
<meta property="og:title" content="{t}">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="{DOM}{image}">
<meta property="og:url" content="{DOM}{url}">
<meta property="og:locale" content="fr_FR">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" type="image/png" href="/img/moulin-noir.png">{APPLI}
<link rel="stylesheet" href="/assets/site.css">
<script src="/assets/site.js" defer></script>
</head>
<body>
<a class="saut" href="#contenu">Aller au contenu</a>{BANDEAU}
<header class="site noir pad"><a class="nom" href="/"><img src="/img/moulin-blanc.png" alt="">Old Mill Riders</a>
<nav aria-label="Menu principal">{nav}<a class="icone" href="{IG}" aria-label="Instagram">{IGI}</a></nav></header>
<main id="contenu">
{corps}
</main>
<footer class="pied pad"><span class="lien">Old Mill Riders, Lyon</span><ul><li><a class="lien" href="mailto:{MAIL}">{MAIL}</a></li><li><a class="lien" href="/mentions-legales/">Mentions légales</a></li><li><a class="lien" href="/confidentialite/">Confidentialité</a></li></ul></footer>
</body>
</html>
''')

def carte(href, img, alt, nom, sous, prix='', bientot=False):
    return f'''<a class="carte" href="{href}"><span><img src="{img}" alt="{alt}" loading="lazy" width="900" height="900">{'<strong class="bientot">Bientôt</strong>' if bientot else ''}</span><span class="gros t"><span>{nom}</span><span>{prix}</span></span><span>{sous}</span></a>'''

# ---------- tracés ----------
T = json.load(open('_outils/trips.json'))
K = math.cos(math.radians(46.3))
def reduire(P, e):
    st, garde = [(0, len(P) - 1)], {0, len(P) - 1}
    while st:
        a, b = st.pop(); (x1, y1), (x2, y2) = P[a], P[b]; L = math.hypot(x2 - x1, y2 - y1); m = k = 0
        for i in range(a + 1, b):
            x, y = P[i]
            d = abs((x2 - x1) * (y1 - y) - (x1 - x) * (y2 - y1)) / L if L > 1e-9 else math.hypot(x - x1, y - y1)
            if d > m: m, k = d, i
        if m > e: garde.add(k); st += [(a, k), (k, b)]
    return [P[i] for i in sorted(garde)]
trait = lambda P, e: 'M' + 'L'.join(f'{x:.1f} {y:.1f}' for x, y in reduire(P, e))
F = lambda la, lo: ((lo + 5.3) * K * 80, (51.2 - la) * 80)
for t in T:
    t['trace'] = json.load(open(f"_outils/trace-{t['slug']}.json"))
    P = [F(*p) for p in t['trace']]
    x0, x1, y0, y1 = min(p[0] for p in P), max(p[0] for p in P), min(p[1] for p in P), max(p[1] for p in P)
    t['pays'] = trait(P, .9)
    def cadre(cote, marge, e):
        q = (cote - 2 * marge) / max(x1 - x0, y1 - y0)
        return trait([(marge + (x - x0) * q + (cote - 2 * marge - (x1 - x0) * q) / 2, marge + (y - y0) * q + (cote - 2 * marge - (y1 - y0) * q) / 2) for x, y in P], e)
    t['mini'] = cadre(100, 8, .7)
    t['url'] = f"/trips/{t['slug']}/"
    j = t['jours']; t['duree'] = '½ journée' if j == .5 else '1 jour' if j == 1 else f'{j:g} jours'
    t['img'] = f"/img/trips/{t['slug']}/"
# Villes posées sur le tracé : chaque nom va au côté le plus libre (tracé, autres noms, bords).
VILLES = json.load(open('_outils/villes.json'))
def plan_villes(t):
    P = [F(*p) for p in t['trace']]; x0, x1, y0, y1 = min(p[0] for p in P), max(p[0] for p in P), min(p[1] for p in P), max(p[1] for p in P)
    q = min(430 / (x1 - x0), 500 / (y1 - y0)); dx, dy = 300 - (x0 + x1) / 2 * q, 300 - (y0 + y1) / 2 * q
    Q = [(x * q + dx, y * q + dy) for x, y in P]; dense = []
    for (a, b), (c, d) in zip(Q, Q[1:]):
        n = int(math.hypot(c - a, d - b) / 5) + 1; dense += [(a + (c - a) * i / n, b + (d - b) * i / n) for i in range(n)]
    pts = [(n, *(lambda f: (f[0] * q + dx, f[1] * q + dy))(F(la, lo))) for n, la, lo in VILLES[t['slug']]]
    pris, h, dirs = [], '', {}
    for n, x, y in pts:
        w = len(n) * 10.8 + 4; best = None
        for k, (bx, by, anc, cote) in enumerate([(x + 13, y - 12, 'start', 'right'), (x - 13 - w, y - 12, 'end', 'left'), (x - w / 2, y - 38, 'middle', 'top'), (x - w / 2, y + 13, 'middle', 'bottom'), (x + 9, y - 32, 'start', 'right'), (x + 9, y + 8, 'start', 'right'), (x - 9 - w, y - 32, 'end', 'left'), (x - 9 - w, y + 8, 'end', 'left')]):
            dehors = max(0, 4 - bx) + max(0, bx + w - 596) + max(0, 2 - by) + max(0, by + 26 - 598)
            choc = sum(bx < c + 4 and bx + w > a - 4 and by < d and by + 25 > b for a, b, c, d in pris)
            ronds = sum(bx - 8 < u < bx + w + 8 and by - 6 < v < by + 31 for m, u, v in pts if m != n)
            sur = sum(bx < u < bx + w and by + 3 < v < by + 24 for u, v in dense)
            note = dehors * 60 + choc * 900 + ronds * 400 + sur * 9 + k
            if best is None or note < best[0]: best = (note, bx, by, anc, cote, w)
        note, bx, by, anc, cote, w = best; pris.append((bx, by, bx + w, by + 25)); dirs[n] = cote
        if note > 380: print('  nom serré :', t['n'], n, round(note))
        h += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="7"/><text x="{bx if anc == "start" else bx + w if anc == "end" else x:.0f}" y="{by + 19:.0f}" text-anchor="{anc}">{n}</text>'
    t['plan'], t['noms'] = trait(Q, .5), h
    t['villes'] = [[n, la, lo, dirs[n]] for n, la, lo in VILLES[t['slug']]]
for t in T: plan_villes(t)
REGIONS = ['Alpes', 'Corse', 'Beaujolais', 'Auvergne', 'Lot et Dordogne']
REGIONS += sorted({t['region'] for t in T} - set(REGIONS))  # une région ajoutée depuis l'appli

def carte_trip(t, h='h2'):
    return f'''<a class="carte trip" href="{t['url']}" data-region="{t['region']}" data-jours="{t['jours']:g}" data-niveau="{t['niveau']}" data-terrain="{t['terrain']}" data-paysage="{' '.join(t['paysages'])}"><span><img src="{t['img']}carte.webp" alt="" loading="lazy" width="900" height="675"><svg viewBox="0 0 100 100" aria-hidden="true"><path d="{t['mini']}"/></svg></span><{h} class="gros">{t['titre']}</{h}><span>{t['km']} km, {t['duree']}. {t['niveau']}, {t['terrain'].lower()}.</span></a>'''

# ---------- accueil ----------
lx, ly = F(45.755, 4.85)
REELS = [('DgLAIy4Ib5D', 'Une route de montagne vue du guidon'), ('DfxRICXqMde', 'Test du Carpuride'), ('DfNOCGSR0_E', 'Trail and TT, un casque posé face à la vallée'), ('De7McZ4qE_h', 'Tuto carburateur, première partie'), ('DdO9mMHqJmK', 'Roméo en blouson de moto dans une rue'), ('DcRa9FZKC4j', 'Une petite route entre les maisons, vue du guidon')]
TSHIRT = lambda s: carte('/shop/t-shirt/', '/img/shop/t-shirt-1.webp', 'T-shirt noir Old Mill Riders vu de dos', 'T-shirt', s, '25 €')
COU = lambda s: carte('/shop/tour-de-cou/', '/img/shop/tour-de-cou-1.webp', 'Tour de cou bordeaux Old Mill Riders posé sur un banc avec un casque bleu', 'Tour de cou', s, '17 €')
regions = ''.join(f'<button type="button" class="b choix" data-region-choix="{r}" aria-pressed="{str(r == "Alpes").lower()}">{r}</button>' for r in REGIONS)
listes = ''.join(f'<ul class="liste" data-region="{r}"{"" if r == "Alpes" else " hidden"}>' + ''.join(f'<li><a href="{t["url"]}"><img src="{t["img"]}carte.webp" alt="" loading="lazy" width="96" height="72"><span><strong>{t["titre"]}</strong><br>{t["km"]} km, {t["duree"]}</span></a></li>' for t in T if t['region'] == r) + '</ul>' for r in REGIONS)
traces = ''.join(f'<path class="t{" on" if t["region"] == "Alpes" else ""}" data-region="{t["region"]}" d="{t["pays"]}"/>' for t in T)
page('/', 'Old Mill Riders, collectif de motards lyonnais', f'Old Mill Riders, collectif lyonnais de motards : {len(T)} trips avec leur tracé GPX, T-shirts, tours de cou et bientôt des pièces moto imprimées en 3D.', f'''<section class="accueil noir"><img src="/img/accueil.webp" alt="Motos de la bande garées au bord de la route, casques posés sur les guidons" width="2000" height="684"><div class="pad pile"><h1>Des routes<br>et des potes</h1><div class="rang"><a class="b plein" href="/trips/">Voir les trips</a><a class="b" href="/shop/">Le shop</a></div></div></section>
<section class="blanc pad bloc"><p style="max-width:34em;font-size:clamp(21px,2.4vw,29px);line-height:1.4">Old Mill Riders est né de la passion commune de copains lyonnais, toujours prêts à sauter sur leurs motos et s’évader dès que l’occasion se présente. Rejoignez notre aventure !</p></section>
<section class="pad bloc"><div class="tete"><h2>Le shop</h2><a class="b" href="/shop/">Tout le shop</a></div><div class="grille">{TSHIRT('Coton 100 % biologique.')}{COU('Taille unique.')}{carte('/shop/#pieces', '/img/shop/cale-1.webp', 'Cale de béquille orange, rendu du modèle 3D', 'Pièces 3D', 'Bientôt, pour V85 TT et XT600E.', bientot=True)}</div></section>
<section class="blanc pad bloc"><h2 style="margin-bottom:28px">On roule où ?</h2><div class="france"><svg viewBox="150 226 680 580" role="img" aria-label="Carte de France avec les tracés des {len(T)} trips"><path d="{open('_outils/france.txt').read()}" fill="#e5e5e5"/>{traces}<circle cx="{lx:.0f}" cy="{ly:.0f}" r="7" fill="#fff" stroke="#0d0d0d" stroke-width="4"/><text x="{lx - 14:.0f}" y="{ly + 6:.0f}" text-anchor="end" font-size="22" font-weight="700">Lyon</text></svg><div class="pile"><div class="rang" role="group" aria-label="Choisir une région" style="gap:8px">{regions}</div>{listes}<div><a class="b plein" href="/trips/">Tous les trips</a></div></div></div></section>
<section class="noir pad bloc cote"><div class="pile" style="flex:1 1 340px"><h2>La bande</h2><p class="grand">Une rencontre lors d’une douce soirée de printemps dans les vignes du Beaujolais. Deux mecs qui partagent la même passion du deux-roues. La bande, vous en faites partie.</p><div><a class="b plein" href="/la-bande/">Rencontrer la bande</a></div></div><div class="paire"><figure><img src="/img/romeo.webp" alt="Roméo, bras croisés à côté de sa moto" loading="lazy" width="720" height="1080"><figcaption class="gros">Roméo</figcaption></figure><figure><img src="/img/matthieu.webp" alt="Matthieu en blouson de cuir devant sa Yamaha 600" loading="lazy" width="720" height="1080"><figcaption class="gros">Matthieu</figcaption></figure></div></section>
<section class="blanc pad bloc"><div class="tete"><a class="profil" href="{IG}"><img src="/img/insta/moulin.webp" alt="" width="96" height="96"><span><h2>Instagram</h2>@old_mill_riders</span></a><a class="b plein" href="{IG}">{IGI}Nous suivre</a></div><div class="insta">{''.join(f'<a href="{IG}reel/{c}/" aria-label="{a}, vidéo sur Instagram"><img src="/img/insta/{i}.webp" alt="" loading="lazy" width="336" height="448"><svg viewBox="0 0 24 24" width="30" height="30" aria-hidden="true">{JOUER}</svg></a>' for i, (c, a) in enumerate(REELS, 1))}</div></section>''')

# ---------- shop ----------
PIECES = [
 dict(url='/shop/cale-de-bequille/', nom='Cale de béquille', carte='Fini la béquille qui s’enfonce dans l’herbe.', moto='', mots='semelle support patin sol herbe gravier toutes motos universel V85 TT XT600E Guzzi Yamaha', accroche='Une semelle large à glisser sous la béquille, pour se garer dans l’herbe ou le gravier sans la voir s’enfoncer.', img='cale-1', alt='Cale de béquille orange, rendu du modèle 3D', etape=2, vues=[('cale-2', 'La cale vue de côté'), ('cale-4', 'Détail des stries du logement'), ('cale-3', 'La cale vue de dessus, avec son trou d’attache')], note='', fiche=[('Compatible avec', 'Toutes les motos dont le pied de béquille tient dans 78 × 54 mm'), ('Dimensions', '130 × 90 × 12 mm'), ('Matière', 'PETG'), ('Prix', 'Annoncé à la sortie')]),
 dict(url='/shop/cache-contacteur-v85tt/', nom='Cache du contacteur à clé', carte='Pour la Moto Guzzi V85 TT.', moto='v85', mots='neiman capot 2B005467', accroche='La petite pièce qui habille le contacteur, que la bande va redessiner.', img='contacteur-1', alt='Cache du contacteur orange, illustration en 3D', etape=0, vues=[('contacteur-2', 'Le cache vu de l’autre côté'), ('contacteur-3', 'Le cache vu de dessus, avec le passage de la clé')], note='Images d’illustration : la forme exacte viendra des mesures prises sur la moto.', fiche=[('Compatible avec', 'Moto Guzzi V85 TT'), ('Remplace', 'La référence 2B005467'), ('Prix', 'Annoncé à la sortie')]),
 dict(url='/shop/cache-lateral-xt600e/', nom='Cache latéral droit', carte='Pour la Yamaha XT600E.', moto='xt', mots='carénage flanc plastique 3TB 21721', accroche='De quoi redonner un flanc propre à une XT qui a vécu.', img='lateral-1', alt='Cache latéral orange, illustration en 3D', etape=0, vues=[('lateral-3', 'Le cache vu de face, avec ses trois fentes'), ('lateral-2', 'Le cache vu de biais')], note='Images d’illustration : la forme exacte viendra des mesures prises sur la moto.', fiche=[('Compatible avec', 'Yamaha XT600E, modèle 3TB'), ('Remplace', 'La référence 3TB-21721'), ('Prix', 'Annoncé à la sortie')])]
DEVIS = '/shop/piece-sur-mesure/'
bloc_devis = f'''<section class="noir pad bloc tete" style="margin:0"><div style="flex:1 1 420px"><h2 style="margin-bottom:10px">Il te manque une pièce ?</h2><p class="etroit">Décris ce qu’il te faut, ajoute des photos : on regarde si ça peut s’imprimer et on t’envoie un devis.</p></div><a class="b plein" href="{DEVIS}">Demander une pièce</a></section>'''
cartes = ''.join(f'''<a class="carte piece" href="{p['url']}" data-moto="{p['moto']}" data-mots="{p['nom']} {p['carte']} {p['mots']}"><span><img src="/img/shop/{p['img']}.webp" alt="{p['alt']}" loading="lazy" width="1100" height="1100"><strong class="bientot">Bientôt</strong></span><span class="txt"><span class="gros">{p['nom']}</span><span>{p['carte']}</span><span>Découvrir la pièce</span></span></a>''' for p in PIECES) + f'''<a class="carte piece demande" href="{DEVIS}"><span><svg viewBox="0 0 200 200" aria-hidden="true"><path d="M58 62h22a20 20 0 0 1 40 0h22v30a16 16 0 0 1 0 32v26H58v-26a16 16 0 0 0 0-32z" fill="none" stroke="#0d0d0d" stroke-width="5" stroke-dasharray="11 8" stroke-linejoin="round"/><path d="M100 88v36M82 106h36" stroke="#0d0d0d" stroke-width="7" stroke-linecap="round"/></svg><strong class="bientot">Sur devis</strong></span><span class="txt"><span class="gros">Demander une pièce</span><span>Elle est cassée ou introuvable ? Envoie-nous des photos.</span><span>Demander un devis</span></span></a>'''
motos = ''.join(f'<button type="button" class="b choix" data-moto-choix="{i}" aria-pressed="{str(not i).lower()}">{t}</button>' for i, t in [('', 'Toutes'), ('v85', 'V85 TT'), ('xt', 'XT600E')])
page('/shop/', 'Le shop', 'T-shirts et tours de cou Old Mill Riders, pièces moto imprimées en 3D à venir et pièces sur mesure, sur devis.', f'''<section class="noir pad bloc"><h1>Portez l’aventure</h1><p class="grand etroit" style="margin-block:20px 28px">De quoi s’habiller aux couleurs de la bande et, bientôt, des pièces imprimées en 3D pour nos motos.</p><div class="rang"><a class="b plein" href="#porter">À porter</a><a class="b" href="#pieces">Pièces 3D</a></div></section>
<section id="porter" class="pad bloc"><div class="tete"><h2>À porter</h2><p>Éditions limitées, dessinées avec Cindy du studio Cin&amp;Quanon.</p></div><div class="grille" style="grid-template-columns:repeat(auto-fit,minmax(min(100%,320px),1fr))">{TSHIRT('Coton 100 % biologique, 180 g/m². Du XS au 2XL.')}{COU('Contre le froid, le vent et les coups de soleil. Taille unique.')}</div></section>
<section id="pieces" class="blanc pad bloc"><div class="tete" style="align-items:end"><div style="flex:1 1 420px"><h2 style="margin-bottom:12px">Pièces 3D</h2><p class="etroit">Dessinées et imprimées par la bande, puis testées sur nos motos avant d’arriver au shop.</p></div><div class="pile" style="flex:1 1 340px;max-width:460px;gap:14px"><label class="cherche" style="flex:none">Chercher une pièce<input id="cherche" type="search" placeholder="béquille, contacteur, XT600…" autocomplete="off"></label><div class="rang" role="group" aria-label="Choisir sa moto" style="gap:8px">{motos}</div></div></div><p id="pieces-compte" role="status" style="margin-bottom:20px;font-weight:700">3 pièces</p><div class="grille quatre">{cartes}</div><div id="aucune" hidden class="pile" style="background:#e5e5e5;padding:28px"><p>On n’a pas encore cette pièce, mais tu peux nous la demander sur devis.</p><div class="rang"><button type="button" class="b" id="toutes">Voir toutes les pièces</button></div></div></section>''', '/shop/')

def produit(url, nom, prix, desc, fiche, imgs, taille):
    v = ''.join(f'<button type="button" aria-label="{a}" aria-pressed="{str(i == 0).lower()}"><img src="/img/shop/{k}.webp" alt="" loading="lazy" width="300" height="300"></button>' for i, (k, a) in enumerate(imgs))
    page(url, nom, f'{nom} Old Mill Riders, {prix} €.', f'''<div class="pad bloc" style="padding-top:24px"><a class="lien" href="/shop/">Retour au shop</a><div class="produit"><div><img class="vue" src="/img/shop/{imgs[0][0]}.webp" alt="{imgs[0][1]}" width="1300" height="1300"><div class="vignettes">{v}</div></div><div><div class="tete" style="margin:0;align-items:baseline"><h1 style="font-size:52px">{nom}</h1><span class="gros" style="font-size:37px">{prix} €</span></div><p class="grand">{desc}</p><p><strong>{taille}</strong></p><a class="b plein" href="/shop/commander/" style="min-height:58px">Commander, {prix} €</a><p>La commande se fait par formulaire. On vous recontacte pour le paiement et l’envoi.</p><dl class="fiche">{''.join(f'<dt>{a}</dt><dd>{b}</dd>' for a, b in fiche)}</dl></div></div></div>''', '/shop/', f'/img/shop/{imgs[0][0]}.webp')
produit('/shop/t-shirt/', 'T-shirt', 25, 'Le premier T-shirt Old Mill Riders, dessiné avec Cindy, graphiste lyonnaise du studio Cin&amp;Quanon. Épais, pour vous suivre partout et durer.', [('Matière', 'Coton 100 % biologique, 180 g/m²'), ('Impression', 'Imprimé en France')], [('t-shirt-1', 'T-shirt vu de dos'), ('t-shirt-2', 'T-shirt porté sur la moto'), ('t-shirt-3', 'T-shirt porté, vu de face'), ('t-shirt-4', 'T-shirt vu de dos, sur la route')], 'Du XS au 2XL, à choisir dans le formulaire.')
produit('/shop/tour-de-cou/', 'Tour de cou', 17, 'Respirant, il protège du froid, du vent et des coups de soleil. Dessiné avec Cindy, graphiste lyonnaise du studio Cin&amp;Quanon.', [('Matière', '80 % polyester, 20 % élasthanne'), ('Fabrication', 'Fabriqué en Allemagne')], [('tour-de-cou-1', 'Tour de cou posé sur un banc avec un casque'), ('tour-de-cou-2', 'Tour de cou porté sur le visage'), ('tour-de-cou-3', 'Tour de cou étendu, avec le dessin du moulin en entier'), ('tour-de-cou-4', 'Tour de cou porté sous le casque')], 'Taille unique')
page('/shop/commander/', 'Commander', 'Commander un T-shirt ou un tour de cou Old Mill Riders.', f'''<section class="noir pad bloc"><h1>Commander</h1><p class="grand etroit" style="margin-top:20px">Remplissez le formulaire, on vous recontacte pour le paiement et l’envoi. Rien n’est débité ici.</p></section><section class="pad bloc"><iframe class="formulaire" src="{FORM}" title="Formulaire de commande">Chargement…</iframe><p style="margin-top:16px">Le formulaire ne s’affiche pas ? <a href="{FORM.split('?')[0]}">L’ouvrir dans une nouvelle page</a>.</p></section>''', '/shop/')

ETAPES = [('Mesurée', 'On relève les cotes sur la moto.'), ('Dessinée', 'On crée le modèle 3D.'), ('Testée', 'On l’imprime et on l’essaie sur nos motos.'), ('En vente', 'Elle arrive dans le shop.')]
for p in PIECES:
    li = ''.join(f'<li class="{"fait" if i < p["etape"] else "suite" if i == p["etape"] else ""}"><strong style="font-size:20px">{a}</strong><br>{"Fait" if i < p["etape"] else "Prochaine étape : " + b[0].lower() + b[1:] if i == p["etape"] else b}</li>' for i, (a, b) in enumerate(ETAPES))
    page(p['url'], p['nom'], p['accroche'], f'''<section class="noir duo"><div><a class="lien" href="/shop/">Retour au shop</a><strong class="bientot">Bientôt dans le shop</strong><h1>{p['nom']}</h1><p class="grand">{p['accroche']}</p><div><a class="b plein" href="mailto:{MAIL}?subject={quote('Me prévenir : ' + p['nom'])}">Me prévenir à la sortie</a></div></div><img src="/img/shop/{p['img']}.webp" alt="{p['alt']}" width="1100" height="1100"></section>
<section class="blanc pad bloc"><h2 style="margin-bottom:24px">Elle arrive</h2><ol class="etapes">{li}</ol><div class="vues">{''.join(f'<img src="/img/shop/{k}.webp" alt="{a}" loading="lazy" width="1100" height="1100">' for k, a in p['vues'])}</div>{f'<p style="margin-top:16px">{p["note"]}</p>' if p['note'] else ''}</section>
<section class="pad bloc"><h2 style="margin-bottom:20px">La pièce</h2><dl class="fiche" style="max-width:760px">{''.join(f'<dt>{a}</dt><dd>{b}</dd>' for a, b in p['fiche'])}</dl></section>{bloc_devis}''', '/shop/', f'/img/shop/{p["img"]}.webp')

opts = lambda L: '<option value="">Choisir</option>' + ''.join(f'<option>{x}</option>' for x in L)
page(DEVIS, 'Demander une pièce sur mesure', 'Une pièce moto introuvable ? Décrivez-la avec des photos, on regarde si elle peut s’imprimer en 3D et on vous envoie un devis.', f'''<section class="noir pad bloc"><a class="lien" href="/shop/">Retour au shop</a><h1 style="margin-block:12px 20px">Demander une pièce</h1><p class="grand etroit">Elle est cassée, introuvable, ou elle n’existe pas encore ? Dis-nous ce qu’il te faut. On regarde si ça peut s’imprimer en 3D et on t’envoie un devis. La demande est gratuite et ne t’engage à rien.</p></section>
<section class="pad bloc"><form class="devis" action="https://formsubmit.co/{MAIL}" method="POST" enctype="multipart/form-data"{' data-apercu="1"' if APERCU else ''}>
<input type="hidden" name="_subject" value="Demande de pièce 3D"><input type="hidden" name="_template" value="table"><input type="hidden" name="_next" value="{DOM}/shop/demande-recue/"><input class="piege" type="text" name="_honey" tabindex="-1" autocomplete="off" aria-hidden="true">
<label>Ton nom<input name="Nom" autocomplete="name" required></label>
<label>Ton e-mail<input type="email" name="email" autocomplete="email" required></label>
<label>Ta moto<input name="Moto" placeholder="Marque, modèle, année" required></label>
<label>Combien de pièces ?<input type="number" name="Quantité" value="1" min="1" max="99" required></label>
<label class="large">La pièce qu’il te faut<textarea name="Pièce" placeholder="À quoi elle sert, où elle se monte, ce qui ne va pas avec l’ancienne…" required></textarea></label>
<label>Ses dimensions, si tu les as<input name="Dimensions" placeholder="Par exemple 80 × 40 × 12 mm"></label>
<label>Sa référence, si tu la connais<input name="Référence"></label>
<label>Elle doit être<select name="Souplesse" required>{opts(['Rigide', 'Souple, comme du caoutchouc', 'Je ne sais pas'])}</select></label>
<label>Elle sera montée<select name="Emplacement" required>{opts(['Dehors, au soleil et à la pluie', 'Près du moteur ou de l’échappement', 'À l’abri, loin de la chaleur', 'Je ne sais pas'])}</select></label>
<fieldset class="large"><legend style="padding:0;margin-bottom:6px">Des photos, jusqu’à trois</legend><small>La pièce, son emplacement sur la moto, et si possible une règle à côté.</small>{''.join(f'<input type="file" name="photo{i}" accept="image/*" aria-label="Photo {i}">' for i in (1, 2, 3))}</fieldset>
<label class="large case"><input type="checkbox" name="Accord" value="Oui" required><span>J’accepte que ces informations servent à préparer mon devis. <a href="/confidentialite/">Confidentialité</a></span></label>
<p class="large" role="alert"></p>
<div class="large"><button class="b plein" style="min-height:58px">Envoyer ma demande</button></div>
<p class="large"><small>On ne fabrique pas de pièce de freinage, de direction ou de suspension. Le formulaire ne marche pas ? Écris-nous à <a href="mailto:{MAIL}?subject={quote('Demande de pièce 3D')}">{MAIL}</a>.</small></p>
</form></section>''', '/shop/')
page('/shop/demande-recue/', 'Demande envoyée', 'Votre demande de pièce est envoyée.', '<section class="noir pad bloc pile" style="min-height:60vh;justify-content:center"><h1>C’est envoyé !</h1><p class="grand etroit">On regarde ta demande et on te répond par e-mail, avec un devis si la pièce peut s’imprimer.</p><div class="rang"><a class="b plein" href="/shop/">Retour au shop</a><a class="b" href="/trips/">Voir les trips</a></div></section>', '/shop/', index=False)

# ---------- trips ----------
sel = lambda n, l, o: f'<label>{l}<select name="{n}">' + ''.join(f'<option value="{v}">{t}</option>' for v, t in o) + '</select></label>'
meme = lambda L: [(x, x) for x in L]
page('/trips/', 'Les trips', f'{len(T)} trips à moto dans les Alpes, en Corse, en Auvergne, en Beaujolais, dans le Lot et en Dordogne, avec leur tracé GPX à télécharger.', f'''<section class="noir pad bloc"><h1>Viens, on part</h1><p class="grand etroit" style="margin-top:20px">Pas besoin de grand-chose : la tente, deux trois outils et ce qu’il faut d’affaires. Chaque trip vient avec son tracé GPX.</p></section>
<section class="blanc pad filtres" aria-label="Filtrer les trips">{sel('region', 'Région', [('', 'Toutes')] + meme(REGIONS))}{sel('duree', 'Durée', [('', 'Toutes'), ('0.5', '½ journée'), ('1', '1 jour'), ('2', '2 jours et plus')])}{sel('niveau', 'Niveau', [('', 'Tous')] + meme(['Débutant', 'Intermédiaire', 'Confirmé']))}{sel('terrain', 'Terrain', [('', 'Tous')] + meme(['Route', 'Chemins']))}{sel('paysage', 'Paysage', [('', 'Tous'), ('montagne', 'Montagne'), ('foret', 'Forêt'), ('eau', 'Mer, lacs et rivières')])}</section>
<section class="pad bloc" style="padding-top:36px"><div class="compte"><p id="compte" role="status">{len(T)} trips</p><button type="button" class="nu" id="effacer" hidden>Effacer les filtres</button></div><div class="grille">{''.join(map(carte_trip, T))}</div></section>''', '/trips/')
for i, t in enumerate(T):
    dessous = [x for x in T if x is not t and x['region'] == t['region']]
    autres = (dessous + [x for x in T[i + 1:] + T[:i] if x not in dessous])[:3]
    ph = ''
    for k, p in enumerate(t['photos'], 1):
        if p.get('video'):
            ph += f'<button type="button" data-video="/{p["video"]}" aria-label="Lire la vidéo">' + f'<img src="{t["img"]}{p["f"]}.webp" alt="" loading="lazy" width="{p["w"]}" height="{p["h"]}">' + f'<svg class="jouer" viewBox="0 0 24 24" aria-hidden="true">{JOUER}</svg></button>'
        else:
            ph += f'<button type="button" data-grande="{t["img"]}{p["f"]}.webp" aria-label="Agrandir la photo {k}"><img src="{t["img"]}{p["f"]}-p.webp" alt="{t["titre"]}, photo {k}" loading="lazy" width="{p["w"]}" height="{p["h"]}"></button>'
    para = re.sub(r'(?<=[.!?)]) (?=[A-ZÀ-Ý])', '\n', t['texte']).split('\n')
    texte = ''.join(f'<p>{" ".join(para[a:a + 3])}</p>' for a in range(0, len(para), 3))
    etapes = t['points_de_passage']
    page(t['url'], t['titre'], f"{t['titre']} : {t['km']} km, {t['duree']}, niveau {t['niveau'].lower()}. Texte, photos, carte et tracé GPX.", f'''<section class="noir pad bloc"><a class="lien" href="/trips/">Tous les trips</a><h1 style="margin-block:12px 28px">{t['titre']}</h1><div class="rang"><a class="b plein" href="/{quote(t['gpx'])}" download>Télécharger le GPX</a><button type="button" class="b" id="partager">Partager</button></div><p id="partage" role="status"></p></section>
<dl class="blanc pad chiffres">{''.join(f'<div><dt>{a}</dt><dd>{b}</dd></div>' for a, b in [('Distance', f"{t['km']} km"), ('Durée', t['duree']), ('Altitude max', t['altitude']), ('Niveau', t['niveau']), ('Terrain', t['terrain'])] if b)}</dl>
<section class="pad bloc cote recit"><div class="grand texte"><h2 style="font-size:32px;margin:0 0 20px">Le trip</h2>{texte}</div><div class="plan"><div class="fond" data-leaflet="/assets/leaflet/"{' data-etapes="1"' if etapes else ''}><svg viewBox="0 0 600 600" role="img" aria-label="Tracé du trip, avec {', '.join(v[0] for v in t['villes'])}"><path d="{t['plan']}" fill="none" stroke="#0d0d0d" stroke-width="4" stroke-linejoin="round" stroke-linecap="round"{' stroke-dasharray="2 9"' if etapes else ''}/>{t['noms']}</svg></div>{'<p>Ce GPX contient les points de passage : c’est le GPS qui calcule la route entre eux.</p>' if etapes else ''}<script type="application/json" id="trace">{json.dumps(t['trace'], separators=(',', ':'))}</script><script type="application/json" id="villes">{json.dumps(t['villes'], ensure_ascii=False, separators=(',', ':'))}</script></div></section>
<section class="blanc bloc"><h2 class="pad" style="font-size:32px;margin-bottom:24px">Les photos</h2><div class="photos pad" tabindex="0" role="group" aria-label="Photos du trip, à faire défiler">{ph}</div></section>
<section class="pad bloc"><h2 style="font-size:32px;margin-bottom:28px">On repart où ?</h2><div class="grille">{''.join(carte_trip(x, 'h3') for x in autres)}</div></section>
<dialog id="galerie" aria-label="Photos en grand"><div></div><p></p><button type="button" class="fermer" aria-label="Fermer">×</button><button type="button" class="avant" aria-label="Photo précédente">‹</button><button type="button" class="apres" aria-label="Photo suivante">›</button></dialog>''', '/trips/', f"{t['img']}grande.webp")

# ---------- la bande ----------
bio = json.load(open('_outils/bande.json'))
qui = lambda k, n, alt, inv: f'''<section class="pad bloc qui{' inv blanc' if inv else ''}"><img src="/img/{k}.webp" alt="{alt}" width="720" height="1080"><div class="texte"><h2>{n}</h2>{''.join(f'<p>{x}</p>' for x in bio[k])}</div></section>'''
page('/la-bande/', 'La Bande', 'Roméo, Matthieu et tous ceux qui ont la même envie d’évasion : la bande d’Old Mill Riders, à Lyon.', f'''<section class="noir pad bloc"><h1>Rencontrez la bande</h1><p class="grand etroit" style="margin-top:24px">Une rencontre lors d’une douce soirée de printemps dans les vignes du Beaujolais. Deux mecs qui partagent leur passion commune du deux-roues, et tous ceux qui ont la même envie d’évasion, de voyages et de rencontres. La bande, vous en faites partie.</p></section>{qui('romeo', 'Roméo', 'Roméo, bras croisés à côté de sa moto', 0)}{qui('matthieu', 'Matthieu', 'Matthieu en blouson de cuir devant sa Yamaha 600', 1)}<section class="noir pad bloc tete" style="margin:0"><h2>Envie de rouler avec nous ?</h2><a class="b plein" href="/trips/">Voir les trips</a></section>''', '/la-bande/')

# ---------- pages légales ----------
legal = lambda t, c: f'<section class="noir pad bloc"><h1 style="font-size:clamp(34px,5vw,64px)">{t}</h1></section><section class="pad bloc texte"><div style="max-width:44em">{c}</div></section>'
page('/mentions-legales/', 'Mentions légales', 'Mentions légales du site Old Mill Riders.', legal('Mentions légales', f'<h2 style="margin-top:0">Éditeur du site</h2><p>Old Mill Riders, Lyon<br>Roméo SIVER<br>62 avenue Debourg, 69007 Lyon<br><a href="mailto:{MAIL}">{MAIL}</a></p><h2>Directeur de publication</h2><p>Roméo Siver<br><a href="mailto:{MAIL}">{MAIL}</a></p><h2>Hébergeur</h2><p>GitHub, Inc. (GitHub Pages)<br>88 Colin P. Kelly Jr. Street, San Francisco, CA 94107, États-Unis</p>'))
page('/confidentialite/', 'Politique de confidentialité', 'Politique de confidentialité du site Old Mill Riders.', legal('Politique de confidentialité', open('_outils/confidentialite.html').read()))
page('/404.html', 'Page introuvable', 'Cette page n’existe pas.', '<section class="noir pad bloc pile" style="min-height:60vh;justify-content:center"><h1>Mauvaise route</h1><p class="grand">Cette page n’existe pas ou a déménagé.</p><div class="rang"><a class="b plein" href="/">Retour à l’accueil</a><a class="b" href="/trips/">Voir les trips</a></div></section>', index=False)

# ---------- anciennes adresses, plan du site ----------
if not APERCU and not TEST:
    for vieux, neuf in {'home.html': '/', 'LeShop.html': '/shop/', 'trips.html': '/trips/', 'labande.html': '/la-bande/', 'politique-confidentialite.html': '/confidentialite/'}.items():
        js = 'location.replace("%s"+location.search+location.hash)' % neuf
        if vieux == 'trips.html':
            js = 'var t=%s[location.hash.slice(1)];location.replace(t||"/trips/")' % json.dumps({f"trip-{t['n']:02}": t['url'] for t in T}, separators=(',', ':'))
        open(vieux, 'w').write(f'<!doctype html>\n<html lang="fr"><head><meta charset="utf-8"><title>Old Mill Riders</title><link rel="canonical" href="{DOM}{neuf}"><script>{js}</script><meta http-equiv="refresh" content="1; url={neuf}"></head><body><a href="{neuf}">Cette page a déménagé</a></body></html>\n')
if not APERCU:
    if TEST:
        # pas de Disallow : Google doit pouvoir lire le noindex
        open(f'{TEST}/robots.txt', 'w').write('User-agent: *\nAllow: /\n')
        open(f'{TEST}/_headers', 'w').write('/*\n  X-Robots-Tag: noindex\n')
        for d in ('assets', 'img'): shutil.copytree(d, f'{TEST}/{d}', dirs_exist_ok=True)
        for f in {t['gpx'] for t in T} | {'auvergne.mp4'}: shutil.copy(f, TEST)
    else:
      open('sitemap.xml', 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'<url><loc>{DOM}{u}</loc></url>\n' for u in PAGES) + '</urlset>\n')
      open('robots.txt', 'w').write(f'User-agent: *\nAllow: /\nSitemap: {DOM}/sitemap.xml\n')
else:
    shutil.copytree('assets', f'{APERCU}/assets', dirs_exist_ok=True)
    shutil.rmtree(f'{APERCU}/assets/leaflet')
    os.makedirs(f'{APERCU}/img', exist_ok=True)
    shutil.copy('img/moulin-noir.png', f'{APERCU}/img/')
    shutil.copy('auvergne.mp4', APERCU)
print(len(PAGES), 'pages')

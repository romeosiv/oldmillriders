"""Choisit les villes affichées sur le tracé de chaque trip et range leur position dans villes.json (une seule fois).
   Positions : GeoNames et contours des communes, ramenées au point le plus proche du tracé."""
import json, math, sys
V, C = json.load(open(sys.argv[1])), json.load(open(sys.argv[2]))
CHOIX = {
 1: 'Lyon,Bourgoin-Jallieu,Aiguebelette-le-Lac,Saint-Pierre-de-Chartreuse,Grenoble,Chamrousse,La Mure,Voreppe',
 2: 'Thonon-les-Bains,Morzine,Taninges,Le Grand-Bornand,La Clusaz,Flumet,Beaufort',
 3: 'Beaufort,Bourg-Saint-Maurice,Val-d\'Isère,Modane,Valloire,Briançon',
 4: 'Briançon,Arvieux,Guillestre,Vars,Jausiers',
 5: 'Thonon-les-Bains,Morzine,La Clusaz,Beaufort,Bourg-Saint-Maurice,Val-d\'Isère,Modane,Briançon,Guillestre,Jausiers',
 6: 'Clermont-Ferrand,Le Mont-Dore,Bort-les-Orgues,Salers,Dienne,Allanche,Besse-et-Saint-Anastaise',
 7: 'Le Bois-d\'Oingt,Lamure-sur-Azergues,Poule-les-Écharmeaux,Ranchal,Ronno,Valsonne,Rivolet',
 8: 'Bastia,Centuri,Pino,Nonza,Saint-Florent,L\'Île-Rousse',
 9: 'L\'Île-Rousse,Calvi,Galéria,Partinello,Porto',
 10: 'Porto,Piana,Cargèse,Ajaccio,Coti-Chiavari,Propriano',
 11: 'Propriano,Petreto-Bicchisano,Zévaco,Cozzano,Ghisoni,Corte',
 12: 'Bastia,Centuri,Saint-Florent,L\'Île-Rousse,Calvi,Porto,Ajaccio,Propriano,Cozzano,Corte',
 13: 'Sarlat-la-Canéda,La Roque-Gageac,Domme,Gourdon,Rocamadour,Payrac,Souillac',
 14: 'Civrieux-d\'Azergues,Lozanne,Le Bois-d\'Oingt,Dième,Saint-Clément-sur-Valsonne,Sarcey',
 15: 'Souillac,Curemonte,Collonges-la-Rouge,Turenne,Brive-la-Gaillarde,Allassac,Masseret,Pierre-Buffière,Limoges',
 16: 'Annecy,Ugine,Beaufort,Bourg-Saint-Maurice,Aosta,Orsières,Martigny-Ville,Chamonix-Mont-Blanc,Megève,Thônes',
 17: 'Lyon,Lozanne,Le Bois-d\'Oingt,Chambost-Allières,Claveisolles,Villefranche-sur-Saône,Anse'}
AFFICHE = {'Besse-et-Saint-Anastaise': 'Besse', 'Aosta': 'Aoste', 'Martigny-Ville': 'Martigny', 'Chamonix-Mont-Blanc': 'Chamonix', 'Brive-la-Gaillarde': 'Brive', 'Sarlat-la-Canéda': 'Sarlat', 'Villefranche-sur-Saône': 'Villefranche', 'Saint-Pierre-de-Chartreuse': 'St-Pierre-de-Chartreuse', 'Saint-Michel-de-Maurienne': 'St-Michel-de-Maurienne', 'Saint-Clément-sur-Valsonne': 'St-Clément', 'Aiguebelette-le-Lac': 'Aiguebelette', 'Civrieux-d\'Azergues': 'Civrieux'}
MAIN = {'Porto': (42.2665, 8.6935), 'Salers': (45.1386, 2.495), 'Le Mont-Dore': (45.576, 2.809), 'La Mure': (44.903, 5.787), 'Rocamadour': (44.799, 1.618), 'Val-d\'Isère': (45.448, 6.98), 'Vars': (44.608, 6.68), 'Chamrousse': (45.126, 5.874)}
sans = lambda n: n.lower().split("l'", 1)[-1] if n.lower().startswith("l'") else n.lower().removeprefix('le ').removeprefix('la ').removeprefix('les ')
km = lambda a, b: math.hypot((a[0] - b[0]) * 111.2, (a[1] - b[1]) * 111.2 * math.cos(math.radians(a[0])))
R = {}
for t in json.load(open('_outils/trips.json')):
    P = json.load(open(f"_outils/trace-{t['slug']}.json")); L = []
    fin = []
    for a, b in zip(P, P[1:]):
        n = max(1, int(km(a, b) / .3)); fin += [[a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n] for i in range(n)]
    fin.append(P[-1])
    for nom in CHOIX[t['n']].split(','):
        pos = [MAIN[nom]] if nom in MAIN else [(x[2], x[3]) for x in V if x[0] == nom] or [(x[2], x[3]) for x in C if sans(x[0]) == sans(nom)]
        d, p = min(((km(q, p), q) for p in pos for q in fin), default=(99, None))
        if d > 4: print('ABSENT', t['n'], nom, round(d, 1)); continue
        if d > 1.5: print('loin', t['n'], nom, round(d, 1))
        L.append([AFFICHE.get(nom, nom).replace("'", '’'), round(p[0], 4), round(p[1], 4)])
    R[t['slug']] = L
json.dump(R, open('_outils/villes.json', 'w'), ensure_ascii=False, indent=0)

// Old Mill Riders : ajoute un trip au site. Tout se passe dans le navigateur, puis un seul commit part sur GitHub.
(() => {
  const DEPOT = 'romeosiv/oldmillriders', BRANCHE = 'main', API = 'https://api.github.com/repos/' + DEPOT;
  // « /version-test/ » sur la version de test, « / » quand la page sera sur le vrai site
  const BASE = location.pathname.replace(/ajouter\/[^/]*$/, ''), DOSSIER = BASE.slice(1);
  const $ = (s, d = document) => d.querySelector(s), $$ = (s, d = document) => [...d.querySelectorAll(s)];
  const el = (n, p = {}, ...e) => { const x = Object.assign(document.createElement(n), p); x.append(...e); return x; };
  const insecables = (t) => t.trim().replace(/ (?=[!?:;»])/g, '\u00a0').replace(/« /g, '«\u00a0').replace(/'/g, '’');
  const slugDe = (t) => t.toLowerCase().replace(/œ/g, 'oe').normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '').slice(0, 60).replace(/-$/, '');
  const milliers = (n) => String(n).replace(/\B(?=(\d{3})+$)/g, '\u00a0');
  const dureeDe = (j) => (j === 0.5 ? '½ journée' : j === 1 ? '1 jour' : `${j} jours`);

  // ---------- géométrie (mêmes calculs que _outils/site.py) ----------
  const K = Math.cos(46.3 * Math.PI / 180), F = (la, lo) => [(lo + 5.3) * K * 80, (51.2 - la) * 80];
  const metres = (a, b) => {
    const r = Math.PI / 180, h = Math.sin((b[0] - a[0]) * r / 2) ** 2 + Math.cos(a[0] * r) * Math.cos(b[0] * r) * Math.sin((b[1] - a[1]) * r / 2) ** 2;
    return 12742000 * Math.asin(Math.min(1, Math.sqrt(h)));
  };
  const garder = (P, e) => {
    const pile = [[0, P.length - 1]], g = new Set([0, P.length - 1]);
    while (pile.length) {
      const [a, b] = pile.pop(), [x1, y1] = P[a], [x2, y2] = P[b], L = Math.hypot(x2 - x1, y2 - y1);
      let m = 0, k = 0;
      for (let i = a + 1; i < b; i++) {
        const [x, y] = P[i], d = L > 1e-9 ? Math.abs((x2 - x1) * (y1 - y) - (x1 - x) * (y2 - y1)) / L : Math.hypot(x - x1, y - y1);
        if (d > m) { m = d; k = i; }
      }
      if (m > e) { g.add(k); pile.push([a, k], [k, b]); }
    }
    return [...g].sort((a, b) => a - b);
  };
  const trait = (P, e) => 'M' + garder(P, e).map((i) => P[i][0].toFixed(1) + ' ' + P[i][1].toFixed(1)).join('L');
  const bornes = (P) => P.reduce((b, [x, y]) => [Math.min(b[0], x), Math.max(b[1], x), Math.min(b[2], y), Math.max(b[3], y)], [Infinity, -Infinity, Infinity, -Infinity]);
  const dessins = (trace) => {
    const P = trace.map((p) => F(...p)), [x0, x1, y0, y1] = bornes(P), q = 84 / (Math.max(x1 - x0, y1 - y0) || 1);
    return { pays: trait(P, .9), mini: trait(P.map(([x, y]) => [8 + (x - x0) * q + (84 - (x1 - x0) * q) / 2, 8 + (y - y0) * q + (84 - (y1 - y0) * q) / 2]), .7) };
  };
  // Chaque nom de ville va au côté le plus libre
  const planVilles = (trace, villes) => {
    const P = trace.map((p) => F(...p)), [x0, x1, y0, y1] = bornes(P);
    const q = Math.min(430 / (x1 - x0 || 1e-6), 500 / (y1 - y0 || 1e-6)), dx = 300 - (x0 + x1) / 2 * q, dy = 300 - (y0 + y1) / 2 * q;
    const Q = P.map(([x, y]) => [x * q + dx, y * q + dy]), dense = [], pris = [];
    for (let i = 1; i < Q.length; i++) { const [a, b] = Q[i - 1], [c, d] = Q[i], n = Math.floor(Math.hypot(c - a, d - b) / 5) + 1; for (let k = 0; k < n; k++) dense.push([a + (c - a) * k / n, b + (d - b) * k / n]); }
    const pts = villes.map(([n, la, lo]) => { const f = F(la, lo); return [n, f[0] * q + dx, f[1] * q + dy]; });
    const noms = pts.map(([n, x, y]) => {
      const w = n.length * 10.8 + 4; let best = null;
      [[x + 13, y - 12, 'start', 'right'], [x - 13 - w, y - 12, 'end', 'left'], [x - w / 2, y - 38, 'middle', 'top'], [x - w / 2, y + 13, 'middle', 'bottom'], [x + 9, y - 32, 'start', 'right'], [x + 9, y + 8, 'start', 'right'], [x - 9 - w, y - 32, 'end', 'left'], [x - 9 - w, y + 8, 'end', 'left']].forEach(([bx, by, anc, cote], k) => {
        const dehors = Math.max(0, 4 - bx) + Math.max(0, bx + w - 596) + Math.max(0, 2 - by) + Math.max(0, by + 26 - 598);
        const choc = pris.filter(([a, b, c, d]) => bx < c + 4 && bx + w > a - 4 && by < d && by + 25 > b).length;
        const ronds = pts.filter(([m, u, v]) => m !== n && bx - 8 < u && u < bx + w + 8 && by - 6 < v && v < by + 31).length;
        const sur = dense.filter(([u, v]) => bx < u && u < bx + w && by + 3 < v && v < by + 24).length;
        const note = dehors * 60 + choc * 900 + ronds * 400 + sur * 9 + k;
        if (!best || note < best.note) best = { note, bx, by, anc, cote };
      });
      pris.push([best.bx, best.by, best.bx + w, best.by + 25]);
      return { n, x, y, tx: best.anc === 'start' ? best.bx : best.anc === 'end' ? best.bx + w : x, ty: best.by + 19, anc: best.anc, cote: best.cote };
    });
    return { d: trait(Q, .5), noms };
  };
  const NS = 'http://www.w3.org/2000/svg';
  const svgEl = (doc, n, a, t) => { const x = doc.createElementNS(NS, n); for (const k in a) x.setAttribute(k, a[k]); if (t) x.textContent = t; return x; };
  const dessinerPlan = (doc, svg, trace, villes, etapes) => {
    const { d, noms } = planVilles(trace, villes);
    svg.setAttribute('aria-label', 'Tracé du trip' + (villes.length ? ', avec ' + villes.map((v) => v[0]).join(', ') : ''));
    const p = svgEl(doc, 'path', { d, fill: 'none', stroke: '#0d0d0d', 'stroke-width': 4, 'stroke-linejoin': 'round', 'stroke-linecap': 'round' });
    if (etapes) p.setAttribute('stroke-dasharray', '2 9');
    svg.replaceChildren(p);
    noms.forEach((v) => svg.append(svgEl(doc, 'circle', { cx: v.x.toFixed(0), cy: v.y.toFixed(0), r: 7 }), svgEl(doc, 'text', { x: v.tx.toFixed(0), y: v.ty.toFixed(0), 'text-anchor': v.anc }, v.n)));
    return noms.map((v) => v.cote);
  };

  // ---------- étape 1 : GPX ----------
  let gpx = null, villes = [], photos = [], regions = [], tourGpx = 0;
  const lireGpx = (texte) => {
    const x = new DOMParser().parseFromString(texte, 'application/xml');
    if (x.getElementsByTagName('parsererror').length || !x.getElementsByTagNameNS('*', 'gpx').length) throw new Error('Ce fichier n’est pas un GPX lisible.');
    for (const b of ['trkpt', 'rtept', 'wpt']) {
      const n = [...x.getElementsByTagNameNS('*', b)].filter((e) => e.hasAttribute('lat') && e.hasAttribute('lon') && Math.abs(+e.getAttribute('lat')) <= 90 && Math.abs(+e.getAttribute('lon')) <= 180);
      if (n.length > 1) return { x, noeuds: n };
    }
    throw new Error('Ce GPX ne contient pas de tracé.');
  };
  const analyser = (texte, couper) => {
    const { x, noeuds } = lireGpx(texte), pos = (e) => [+e.getAttribute('lat'), +e.getAttribute('lon')];
    let N = noeuds;
    if (couper) {
      const debut = pos(N[0]), fin = pos(N.at(-1)), loin = (e, r) => metres(pos(e), r) > 500;
      const a = N.findIndex((e) => loin(e, debut)); let b = N.length - 1;
      while (b > 0 && !loin(N[b], fin)) b--;
      if (a < 0 || b - a < 1) throw new Error('Ce tracé est trop court pour cacher le départ et l’arrivée.');
      // on retire du fichier tout ce qui passe près du départ ou de l'arrivée, sauf au milieu du tracé
      const garde = new Set(N.slice(a, b + 1));
      const autres = ['wpt', 'rtept', 'trkpt'].flatMap((t) => [...x.getElementsByTagNameNS('*', t)]).filter((e) => !garde.has(e) && (N.includes(e) || !loin(e, debut) || !loin(e, fin)));
      autres.forEach((e) => e.remove()); N = N.slice(a, b + 1);
    }
    // ni horaires (donc ni vitesses), ni nom d'auteur, ni données d'appareil dans le fichier public
    ['time', 'extensions', 'author'].forEach((t) => [...x.getElementsByTagNameNS('*', t)].forEach((e) => e.remove()));
    const P = N.map(pos); let m = 0, max = -Infinity, trou = 0;
    for (let i = 1; i < P.length; i++) { const d = metres(P[i - 1], P[i]); m += d; trou = Math.max(trou, d); }
    N.forEach((e) => { const h = e.getElementsByTagNameNS('*', 'ele')[0]; if (h && h.textContent.trim() && isFinite(+h.textContent)) max = Math.max(max, +h.textContent); });
    if (m < 500) throw new Error('Ce tracé fait moins de 500 mètres.');
    const f = P.map((p) => F(...p)), trace = garder(f, .006).map((i) => [+P[i][0].toFixed(5), +P[i][1].toFixed(5)]);
    let sortie = new XMLSerializer().serializeToString(x);
    if (!sortie.startsWith('<?xml')) sortie = '<?xml version="1.0" encoding="UTF-8"?>\n' + sortie;
    return { trace, km: Math.max(1, Math.round(m / 1000)), alt: max > 0 ? Math.round(max) : null, points: P.length, trou, etapes: P.length / (m / 1000) < 3, fichier: sortie };
  };
  const plan = () => {
    const svg = svgEl(document, 'svg', { viewBox: '0 0 600 600', role: 'img' });
    dessinerPlan(document, svg, gpx.trace, villes, gpx.etapes); $('#plan').replaceChildren(svg);
    $('#villes').replaceChildren(...villes.map((v) => el('button', { type: 'button', className: 'b', ariaLabel: `Enlever ${v[0]}`, onclick: () => { villes = villes.filter((w) => w !== v); plan(); } }, v[0] + ' ×')));
  };
  const proche = (la, lo) => {
    let best = [Infinity];
    for (let i = 1; i < gpx.trace.length; i++) {
      const a = gpx.trace[i - 1], b = gpx.trace[i], n = Math.max(1, Math.ceil(metres(a, b) / 300));
      for (let k = 0; k <= n; k++) { const p = [a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n], d = metres(p, [la, lo]); if (d < best[0]) best = [d, p, i + k / n]; }
    }
    return best;
  };
  const court = (n) => n.replace(/'/g, '’').replace(/^Saint(e?)-/, 'St$1-');
  const situer = (n, la, lo, hab) => { const [d, p, rang] = proche(la, lo); return { n: court(n), hab, d, p, rang }; };
  // Communes françaises, même les plus petites
  const enFrance = () => gpx.trace.some(([la, lo]) => la > 41.2 && la < 51.2 && lo > -5.3 && lo < 9.7);
  const communes = async (q) => {
    const r = await fetch('https://geo.api.gouv.fr/communes?fields=nom,population,mairie,centre&format=json&' + q, { signal: AbortSignal.timeout(12000) });
    if (!r.ok) throw new Error('communes ' + r.status);
    return (await r.json()).map((c) => { const [lo, la] = (c.mairie || c.centre).coordinates; return situer(c.nom, la, lo, c.population || 0); });
  };
  // Villes de tous les pays, plus de 1 000 habitants (dossier villes/) : on ne lit que les carrés de 20 degrés traversés
  const carres = new Map();
  const monde = async () => {
    const cles = new Set(gpx.trace.flatMap(([la, lo]) => [-.05, .05].flatMap((a) => [-.1, .1].map((o) => Math.floor((la + a) / 20) + '_' + Math.floor((lo + o) / 20)))));
    const b = gpx.trace.reduce((m, [la, lo]) => [Math.min(m[0], la), Math.max(m[1], la), Math.min(m[2], lo), Math.max(m[3], lo)], [90, -90, 180, -180]);
    const L = await Promise.all([...cles].map(async (k) => {
      if (!carres.has(k)) { const r = await fetch(`villes/${k}.txt`); if (!r.ok && r.status !== 404) throw new Error('villes ' + r.status); carres.set(k, r.ok ? (await r.text()).trim().split('\n').map((l) => l.split('\t')) : []); }
      return carres.get(k);
    }));
    return L.flat().filter(([, la, lo]) => +la > b[0] - .05 && +la < b[1] + .05 && +lo > b[2] - .1 && +lo < b[3] + .1);
  };
  // Dernier recours pour un village absent des deux listes, ou un nom écrit en français (Londres)
  const osm = async (q) => {
    const b = gpx.trace.reduce((m, [la, lo]) => [Math.min(m[0], lo), Math.max(m[1], la), Math.max(m[2], lo), Math.min(m[3], la)], [180, -90, -180, 90]);
    const r = await fetch('https://nominatim.openstreetmap.org/search?' + new URLSearchParams({ q, format: 'jsonv2', limit: 10, 'accept-language': 'fr', bounded: 1, layer: 'address', viewbox: [b[0] - .1, b[1] + .1, b[2] + .1, b[3] - .1].join(',') }), { signal: AbortSignal.timeout(12000) });
    if (!r.ok) throw new Error('osm ' + r.status);
    return (await r.json()).filter((x) => x.category === 'place' || x.category === 'boundary').map((x) => situer(x.name, +x.lat, +x.lon, 0));
  };
  const ranger = (L) => L.sort((a, b) => a[3] - b[3]);
  const villeDe = (c) => [c.n, +c.p[0].toFixed(4), +c.p[1].toFixed(4), c.rang];
  const chercherVilles = async (tour) => {
    const g = gpx, info = $('#ville-info'); info.textContent = 'Je cherche les villes traversées…';
    try {
      const vus = new Map(); let panne = 0;
      const noter = (c) => { if (c.d < 3000 && !(vus.get(c.n)?.hab > c.hab)) vus.set(c.n, c); };
      await monde().then((L) => tour === tourGpx && L.forEach(([n, la, lo, hab]) => noter(situer(n, +la, +lo, +hab)))).catch(() => { panne++; });
      if (tour !== tourGpx) return;
      if (enFrance()) {
        const pas = g.trace.length > 40 ? Array.from({ length: 40 }, (_, i) => g.trace[Math.round(i * (g.trace.length - 1) / 39)]) : g.trace;
        try {
          for (let i = 0; i < pas.length; i += 8) {
            const lots = await Promise.all(pas.slice(i, i + 8).map(([la, lo]) => communes(`lat=${la.toFixed(4)}&lon=${lo.toFixed(4)}`)));
            if (tour !== tourGpx) return;
            lots.flat().forEach(noter);
          }
        } catch { panne++; }
        if (tour !== tourGpx) return;
      }
      if (panne && !vus.size) throw new Error('villes');
      const b = bornes(g.trace), ecart = metres([b[0], b[2]], [b[1], b[3]]) * .13, choix = [];
      [...vus.values()].sort((a, c) => c.hab - a.hab).forEach((c) => { if (choix.length < 7 && choix.every((o) => metres(o.p, c.p) > ecart)) choix.push(c); });
      villes = ranger(choix.map(villeDe)); plan();
      info.textContent = villes.length ? '' : 'Aucune ville trouvée automatiquement. Tu peux en ajouter, ou laisser comme ça.';
    } catch (e) { if (tour === tourGpx) info.textContent = 'La recherche des villes ne répond pas. Tu peux publier sans, ou en ajouter une à la main.'; }
  };
  let texteGpx = '';
  const chargerGpx = () => {
    const info = $('#gpx-info'), tour = ++tourGpx; info.className = '';
    try {
      gpx = analyser(texteGpx, $('#couper').checked);
      villes = []; $('#trace-zone').hidden = false; $('#km').value = gpx.km; $('#alt').value = gpx.alt ?? '';
      info.textContent = gpx.etapes
        ? `Attention : ce GPX n’a que ${gpx.points} points pour ${gpx.km} km, avec des lignes droites jusqu’à ${Math.max(1, Math.round(gpx.trou / 1000))} km. Ce n’est pas la vraie route. Si tu as l’export complet, choisis-le à la place. Sinon, la carte sera en pointillés, et vérifie la distance plus bas.`
        : `Tracé lu : ${gpx.km} km, ${milliers(gpx.points)} points.` + (gpx.alt ? '' : ' Il ne donne pas l’altitude, tu peux l’écrire plus bas.');
      if (gpx.etapes) info.className = 'attention';
      plan(); chercherVilles(tour);
    } catch (e) { gpx = null; villes = []; $('#trace-zone').hidden = !$('#couper').checked; $('#plan').replaceChildren(); $('#villes').replaceChildren(); info.className = 'attention'; info.textContent = e.message; }
  };
  $('#gpx').addEventListener('change', async (e) => { const f = e.target.files[0]; if (!f) return; $('#couper').checked = false; texteGpx = await f.text(); chargerGpx(); });
  $('#couper').addEventListener('change', chargerGpx);
  const ajouterVille = async () => {
    const q = $('#ville').value.trim(), info = $('#ville-info'); if (!q || !gpx) return;
    info.textContent = 'Je cherche…';
    const tour = tourGpx, simple = slugDe(court(q)); let panne = 0;
    const pres = (L) => L.filter((c) => c.d <= 5000).sort((a, b) => (slugDe(b.n) === simple) - (slugDe(a.n) === simple) || a.d - b.d)[0];
    const essayer = async (f) => { try { return pres(await f()); } catch { panne++; } };
    try {
      const c = await essayer(async () => (await monde()).filter(([n]) => slugDe(court(n)).startsWith(simple)).map(([n, la, lo, hab]) => situer(n, +la, +lo, +hab)))
        || (enFrance() && await essayer(() => communes('boost=population&limit=10&nom=' + encodeURIComponent(q))))
        || await essayer(() => osm(q));
      if (tour !== tourGpx) return;
      if (!c && panne) throw new Error('villes');
      if (!c) return void (info.textContent = `Je ne trouve pas « ${q} » à moins de 5 km du tracé.`);
      villes = ranger([...villes.filter((v) => v[0] !== c.n), villeDe(c)]); plan(); $('#ville').value = ''; info.textContent = '';
    } catch { info.textContent = 'La recherche des villes ne répond pas. Réessaie plus tard.'; }
  };
  $('#ville-plus').addEventListener('click', ajouterVille);
  $('#ville').addEventListener('keydown', (e) => { if (e.key === 'Enter') { e.preventDefault(); ajouterVille(); } });

  // ---------- étape 2 : photos ----------
  const reduire = async (im, w, h, cadre) => {
    const k = cadre ? Math.max(w / im.naturalWidth, h / im.naturalHeight) : Math.min(1, w / Math.max(im.naturalWidth, im.naturalHeight));
    const c = el('canvas', { width: cadre ? w : Math.round(im.naturalWidth * k), height: cadre ? h : Math.round(im.naturalHeight * k) }), g = c.getContext('2d');
    g.imageSmoothingQuality = 'high'; g.fillStyle = '#fff'; g.fillRect(0, 0, c.width, c.height);
    const iw = im.naturalWidth * k, ih = im.naturalHeight * k; g.drawImage(im, (c.width - iw) / 2, (c.height - ih) / 2, iw, ih);
    let b = await new Promise((r) => c.toBlob(r, 'image/webp', .78));
    if (!b || b.type !== 'image/webp') b = await new Promise((r) => c.toBlob(r, 'image/jpeg', .8)); // Safari n'écrit pas le webp
    if (!b) throw new Error('image');
    const r = { b, w: c.width, h: c.height, ext: b.type === 'image/webp' ? 'webp' : 'jpg' }; c.width = c.height = 0; return r;
  };
  const ouvrir = (f) => new Promise((ok, non) => { const u = URL.createObjectURL(f), im = new Image(); im.onload = () => ok([im, u]); im.onerror = () => { URL.revokeObjectURL(u); non(new Error('image')); }; im.src = u; });
  const vignettes = () => {
    $('#galerie-form').replaceChildren(...photos.map((p, i) => {
      const bouger = (d) => { photos.splice(i, 1); photos.splice(i + d, 0, p); vignettes(); };
      return el('li', {}, el('img', { src: p.url, alt: `Photo ${i + 1}` }),
        el('button', { type: 'button', className: 'couv', ariaPressed: String(!!p.couv), onclick: () => { photos.forEach((q) => (q.couv = q === p)); vignettes(); } }, p.couv ? 'Couverture' : 'Mettre en couverture'),
        el('div', { className: 'outils' }, el('button', { type: 'button', ariaLabel: `Avancer la photo ${i + 1}`, disabled: !i, onclick: () => bouger(-1) }, '←'),
          el('button', { type: 'button', ariaLabel: `Enlever la photo ${i + 1}`, onclick: () => { photos.splice(i, 1); URL.revokeObjectURL(p.url); if (p.couv && photos[0]) photos[0].couv = true; vignettes(); } }, '×'),
          el('button', { type: 'button', ariaLabel: `Reculer la photo ${i + 1}`, disabled: i === photos.length - 1, onclick: () => bouger(1) }, '→')));
    }));
  };
  let enCours = false;
  $('#photos').addEventListener('change', async (e) => {
    const L = [...e.target.files], info = $('#photos-info'), rates = []; e.target.value = ''; if (!L.length || enCours) return;
    enCours = true;
    for (const [i, f] of L.entries()) {
      info.textContent = `Je prépare la photo ${i + 1} sur ${L.length}…`;
      if (photos.length >= 30) { rates.push(f.name + ' (30 photos au maximum)'); continue; }
      try {
        const [im, u] = await ouvrir(f);
        const p = { grande: await reduire(im, 1500), petite: await reduire(im, 640), carte: await reduire(im, 900, 675, true), partage: await reduire(im, 1800) };
        URL.revokeObjectURL(u); p.url = URL.createObjectURL(p.petite.b); p.couv = !photos.length; photos.push(p); vignettes();
      } catch { rates.push(f.name); }
    }
    enCours = false;
    info.textContent = `${photos.length} photo${photos.length > 1 ? 's' : ''} prête${photos.length > 1 ? 's' : ''}.` + (rates.length ? ` Pas pu ajouter : ${rates.join(', ')}. Essaie en JPEG.` : '');
  });

  // ---------- étape 3 : fiche ----------
  $('#jours').append(...[.5, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 14].map((j) => el('option', { value: j }, dureeDe(j))));
  $('#region').addEventListener('change', (e) => { $('#autre-zone').hidden = e.target.value !== '+'; });
  const fiche = () => {
    if (enCours) throw new Error('Les photos sont encore en préparation. Attends quelques secondes.');
    if (!gpx) throw new Error('Il manque le fichier GPX.');
    if (!photos.length) throw new Error('Il faut au moins une photo, elle sert de couverture.');
    const titre = insecables($('#titre').value), texte = $('#texte').value.trim(), slug = slugDe(titre);
    if (!slug) throw new Error('Il manque le titre.');
    if (!texte) throw new Error('Il manque le texte.');
    const choix = $('#region').value, region = insecables(choix === '+' ? $('#autre').value : choix);
    if (!region) throw new Error('Il manque la région.');
    const km = Math.round(+$('#km').value), alt = Math.round(+$('#alt').value);
    if (!(km > 0)) throw new Error('Il manque la distance.');
    const paysages = $$('[name=pays]:checked').map((c) => c.value);
    if (!paysages.length) throw new Error('Choisis au moins un paysage, il sert aux filtres.');
    const lignes = texte.split(/\n+/).map(insecables).filter(Boolean), paras = [];
    if (lignes.length > 1) paras.push(...lignes);
    else { const ph = lignes[0].replace(/([.!?)]) (?=[A-ZÀ-Ý])/g, '$1\n').split('\n'); for (let i = 0; i < ph.length; i += 3) paras.push(ph.slice(i, i + 3).join(' ')); }
    return { slug, titre, region, km, jours: +$('#jours').value, niveau: $('#niveau').value, terrain: $('#terrain').value, altitude: alt > 0 ? milliers(alt) + '\u00a0m' : '', paysages, paras, gpx: slug + '.gpx', etapes: gpx.etapes, trace: gpx.trace, villes: villes.map((v) => v.slice(0, 3)), photos: [...photos], couv: photos.find((p) => p.couv) || photos[0] };
  };

  // ---------- pages ----------
  const lirePage = (h) => new DOMParser().parseFromString(h, 'text/html');
  const ecrirePage = (d) => '<!doctype html>\n' + d.documentElement.outerHTML + '\n';
  const besoin = (x, quoi) => { if (!x) throw new Error(`Le site a changé de forme et je ne retrouve plus ${quoi}. Rien n’a été publié : préviens Claude.`); return x; };
  const chemins = (t) => {
    const d = `${BASE}img/trips/${t.slug}/`, nn = (i) => String(i + 1).padStart(2, '0');
    return { page: `${BASE}trips/${t.slug}/`, gpx: BASE + t.gpx, carte: `${d}carte.${t.couv.carte.ext}`, partage: `${d}grande.${t.couv.partage.ext}`, photos: t.photos.map((p, i) => ({ g: `${d}${nn(i)}.${p.grande.ext}`, p: `${d}${nn(i)}-p.${p.petite.ext}` })) };
  };
  const compter = (d, n) => {
    $$('meta[content]', d).forEach((m) => { m.content = m.content.replace(/\b\d+ trips?\b/, `${n} trips`); });
    $$('svg[aria-label]', d).forEach((s) => s.setAttribute('aria-label', s.getAttribute('aria-label').replace(/\b\d+ trips?\b/, `${n} trips`)));
    const c = $('#compte', d); if (c) c.textContent = `${n} trips`;
  };
  const carteTrip = (d, t, c, h) => {
    const a = besoin($('.carte.trip', d), 'les cartes des trips').cloneNode(true), D = dessins(t.trace);
    a.setAttribute('href', c.page);
    Object.assign(a.dataset, { region: t.region, jours: t.jours, niveau: t.niveau, terrain: t.terrain, paysage: t.paysages.join(' ') });
    $('img', a).setAttribute('src', c.carte); $('svg path', a).setAttribute('d', D.mini);
    const vieux = $('.gros', a), neuf = d.createElement(h); neuf.className = 'gros'; neuf.textContent = t.titre; vieux.replaceWith(neuf);
    a.lastElementChild.textContent = `${t.km} km, ${dureeDe(t.jours)}. ${t.niveau}, ${t.terrain.toLowerCase()}.`;
    return a;
  };
  const pageListe = (h, t, c) => {
    const d = lirePage(h), g = besoin($('.compte + .grille', d), 'la liste des trips');
    if ($$('.carte.trip', g).some((a) => a.getAttribute('href') === c.page)) throw new Error('Un trip porte déjà ce titre. Change-le un peu.');
    g.prepend(carteTrip(d, t, c, 'h2'));
    const s = besoin($('select[name=region]', d), 'les filtres');
    if (![...s.options].some((o) => o.value === t.region)) { const o = d.createElement('option'); o.setAttribute('value', t.region); o.textContent = t.region; s.append(o); }
    compter(d, $$('.carte.trip', g).length); return ecrirePage(d);
  };
  const pageAccueil = (h, t, c) => {
    const d = lirePage(h), modele = besoin($('.france path.t', d), 'la carte de France');
    const p = modele.cloneNode(); p.dataset.region = t.region; p.dataset.trip = t.slug; p.setAttribute('d', dessins(t.trace).pays);
    p.classList.toggle('on', !!$(`[data-region-choix="${CSS.escape(t.region)}"][aria-pressed=true]`, d)); $$('.france path.t', d).at(-1).after(p);
    let u = $$('ul.liste', d).find((x) => x.dataset.region === t.region);
    const li = besoin($('ul.liste li', d), 'la liste des régions').cloneNode(true);
    if (!u) {
      u = $('ul.liste', d).cloneNode(); u.dataset.region = t.region; u.setAttribute('hidden', ''); $$('ul.liste', d).at(-1).after(u);
      const b = $$('[data-region-choix]', d).at(-1), n = b.cloneNode(); n.dataset.regionChoix = t.region; n.setAttribute('aria-pressed', 'false'); n.textContent = t.region; b.after(n);
    }
    $('a', li).setAttribute('href', c.page); $('img', li).setAttribute('src', c.carte);
    const s = d.createElement('strong'); s.textContent = t.titre; $('a > span', li).replaceChildren(s, d.createElement('br'), `${t.km} km, ${dureeDe(t.jours)}`);
    u.prepend(li); compter(d, $$('.france path.t', d).length); return ecrirePage(d);
  };
  // Une page de trip existante sert de modèle : en-tête, bandeau et pied de page restent ceux du site
  const pageTrip = (h, liste, t, c) => {
    const d = lirePage(h), L = lirePage(liste), url = 'https://oldmillriders.fr/trips/' + t.slug + '/', titre = t.titre + ' | Old Mill Riders';
    const desc = `${t.titre} : ${t.km} km, ${dureeDe(t.jours)}, niveau ${t.niveau.toLowerCase()}. Texte, photos, carte et tracé GPX.`;
    const meta = (s, v) => { const m = $(s, d); if (m) m.setAttribute(m.localName === 'link' ? 'href' : 'content', v); };
    d.title = titre; meta('meta[name=description]', desc); meta('link[rel=canonical]', url);
    meta('meta[property="og:title"]', titre); meta('meta[property="og:description"]', desc); meta('meta[property="og:url"]', url);
    meta('meta[property="og:image"]', `https://oldmillriders.fr/img/trips/${t.slug}/grande.${t.couv.partage.ext}`);
    besoin($('main h1', d), 'le titre').textContent = t.titre; besoin($('main a[download]', d), 'le bouton GPX').setAttribute('href', c.gpx);
    const dl = besoin($('.chiffres', d), 'la fiche'), case0 = $('div', dl);
    dl.replaceChildren(...[['Distance', t.km + ' km'], ['Durée', dureeDe(t.jours)], ['Altitude max', t.altitude], ['Niveau', t.niveau], ['Terrain', t.terrain]].filter((x) => x[1]).map(([a, b]) => { const x = case0.cloneNode(true); $('dt', x).textContent = a; $('dd', x).textContent = b; return x; }));
    const para = (s) => { const p = d.createElement('p'); p.textContent = s; return p; };
    const tx = besoin($('.recit .texte', d), 'le texte'); $$('p', tx).forEach((p) => p.remove()); tx.append(...t.paras.map(para));
    const zone = besoin($('.plan', d), 'la carte'), fond = $('.fond', zone); $$(':scope > p', zone).forEach((p) => p.remove());
    if (t.etapes) { fond.dataset.etapes = '1'; fond.after(para('Ce GPX contient les points de passage : c’est le GPS qui calcule la route entre eux.')); } else delete fond.dataset.etapes;
    const cotes = dessinerPlan(d, $('svg', fond), t.trace, t.villes, t.etapes);
    $('#trace', d).textContent = JSON.stringify(t.trace); $('#villes', d).textContent = JSON.stringify(t.villes.map((v, i) => [...v, cotes[i]])).replace(/</g, '\\u003c');
    const gal = besoin($('.photos', d), 'les photos');
    gal.replaceChildren(...t.photos.map((p, i) => {
      const b = d.createElement('button'), im = d.createElement('img'), at = (x, o) => { for (const k in o) x.setAttribute(k, o[k]); };
      at(b, { type: 'button', 'data-grande': c.photos[i].g, 'aria-label': `Agrandir la photo ${i + 1}` });
      at(im, { src: c.photos[i].p, alt: `${t.titre}, photo ${i + 1}`, loading: 'lazy', width: p.grande.w, height: p.grande.h }); b.append(im); return b;
    }));
    const autres = $$('.carte.trip', L).filter((a) => a.getAttribute('href') !== c.page).sort((a, b) => (b.dataset.region === t.region) - (a.dataset.region === t.region)).slice(0, 3);
    $$('main .grille', d).at(-1).replaceChildren(...autres.map((a) => { const x = d.importNode(a, true), h3 = d.createElement('h3'), g = $('.gros', x); h3.className = 'gros'; h3.textContent = g.textContent; g.replaceWith(h3); return x; }));
    return ecrirePage(d);
  };
  const adresseModele = (liste) => besoin($$('.carte.trip', lirePage(liste)).at(-1), 'les trips').getAttribute('href');

  // ---------- aperçu ----------
  const erreur = $('#erreur');
  $('#voir').addEventListener('click', async () => {
    erreur.textContent = '';
    try {
      const t = fiche(), c = chemins(t), lire = async (u) => { const r = await fetch(u, { cache: 'no-cache' }); if (!r.ok) throw new Error('Je n’arrive pas à lire le site. Vérifie ta connexion.'); return r.text(); };
      const liste = await lire(BASE + 'trips/'), u = c.photos.map((p, i) => ({ g: URL.createObjectURL(t.photos[i].grande.b), p: t.photos[i].url }));
      $('#apercu iframe').srcdoc = pageTrip(await lire(adresseModele(liste)), liste, t, { ...c, photos: u, gpx: URL.createObjectURL(new Blob([gpx.fichier], { type: 'application/gpx+xml' })) });
      $('#apercu').showModal();
    } catch (e) { erreur.textContent = e.message; }
  });
  $('#apercu .fermer').addEventListener('click', () => $('#apercu').close());

  // ---------- GitHub ----------
  const CLE = 'omr-cle-github'; let cle = localStorage.getItem(CLE) || '';
  const gh = async (chemin, corps, methode, k = cle) => {
    let r;
    try {
      r = await fetch(API + chemin, { method: methode || (corps ? 'POST' : 'GET'), cache: 'no-store', headers: { Authorization: 'Bearer ' + k, Accept: 'application/vnd.github+json', 'X-GitHub-Api-Version': '2022-11-28', ...(corps ? { 'Content-Type': 'application/json' } : {}) }, body: corps && JSON.stringify(corps) });
    } catch { throw new Error('Pas de réponse de GitHub. Vérifie ta connexion et réessaie.'); }
    if (r.ok) return r.json();
    const e = new Error(r.status === 401 ? 'La clé GitHub n’est plus valable. Déconnecte cet appareil et refais une clé.' : r.status === 403 || r.status === 404 ? 'GitHub refuse : la clé n’a pas le droit d’écrire sur ce dépôt.' : `GitHub a répondu une erreur (${r.status}). Réessaie dans quelques minutes.`);
    e.code = r.status; throw e;
  };
  const b64 = (blob) => new Promise((ok, non) => { const f = new FileReader(); f.onload = () => ok(f.result.split(',')[1]); f.onerror = non; f.readAsDataURL(blob); });
  const texteDe = async (chemin, ref) => { const f = await gh(`/contents/${chemin.split('/').map(encodeURIComponent).join('/')}?ref=${ref}`); const o = f.encoding === 'base64' && f.content ? f.content : (await gh('/git/blobs/' + f.sha)).content; return new TextDecoder().decode(Uint8Array.from(atob(o.replace(/\s/g, '')), (c) => c.charCodeAt(0))); };
  // Un seul commit ; si le site a bougé entre-temps, on relit les pages et on recommence
  const committer = async (message, preparer) => {
    for (let essai = 0; ; essai++) {
      const tete = (await gh('/git/ref/heads/' + BRANCHE)).object.sha, base = (await gh('/git/commits/' + tete)).tree.sha;
      const arbre = await gh('/git/trees', { base_tree: base, tree: (await preparer(tete)).map((f) => ({ mode: '100644', type: 'blob', ...f })) });
      const co = await gh('/git/commits', { message, tree: arbre.sha, parents: [tete] });
      try { await gh('/git/refs/heads/' + BRANCHE, { sha: co.sha, force: false }, 'PATCH'); return; } catch (e) { if (![409, 422].includes(e.code) || essai >= 3) throw e; }
    }
  };

  const avance = $('#avance');
  $('#form').addEventListener('submit', async (e) => {
    e.preventDefault(); erreur.textContent = ''; avance.textContent = '';
    const boutons = [$('#publier'), $('#voir')]; let t;
    try {
      t = fiche();
      if (!cle) { $('#connexion').scrollIntoView(); throw new Error('Connecte d’abord cet appareil, juste en dessous. C’est à faire une seule fois.'); }
      boutons.forEach((b) => (b.disabled = true));
      const c = chemins(t), fichiers = [], ici = (u) => u.slice(1);
      const liste0 = await texteDe(DOSSIER + 'trips/index.html', BRANCHE); pageListe(liste0, t, c); // titre déjà pris : on s'arrête avant d'envoyer les photos
      const envois = [[c.carte, t.couv.carte.b], [c.partage, t.couv.partage.b], [c.gpx, new Blob([gpx.fichier])], ...t.photos.flatMap((p, i) => [[c.photos[i].g, p.grande.b], [c.photos[i].p, p.petite.b]])];
      let fait = 0; const file = [...envois];
      avance.textContent = 'J’envoie les photos et le GPX…';
      await Promise.all([1, 2, 3].map(async () => { for (let x; (x = file.shift());) { const s = await gh('/git/blobs', { content: await b64(x[1]), encoding: 'base64' }); fichiers.push({ path: ici(x[0]), sha: s.sha }); avance.textContent = `J’envoie les photos et le GPX : ${++fait} sur ${envois.length}`; } }));
      avance.textContent = 'Je mets à jour les pages du site…';
      // source relue par _ajouts/importer.py, pour que le générateur du site connaisse aussi ce trip
      const source = { slug: t.slug, titre: t.titre, region: t.region, km: t.km, jours: t.jours, niveau: t.niveau, terrain: t.terrain, altitude: t.altitude, paysages: t.paysages, texte: t.paras.join('\n'), gpx: t.gpx, points_de_passage: t.etapes, dossier: DOSSIER, carte: ici(c.carte), grande: ici(c.partage), photos: t.photos.map((p, i) => ({ f: ici(c.photos[i].g), p: ici(c.photos[i].p), w: p.grande.w, h: p.grande.h })), villes: t.villes, trace: t.trace };
      await committer(`Nouveau trip : ${t.titre}`, async (ref) => {
        const liste = await texteDe(DOSSIER + 'trips/index.html', ref), modele = adresseModele(liste);
        const [accueil, trip] = await Promise.all([texteDe(DOSSIER + 'index.html', ref), texteDe(ici(modele) + 'index.html', ref)]);
        return [...fichiers, { path: DOSSIER + 'trips/index.html', content: pageListe(liste, t, c) }, { path: DOSSIER + 'index.html', content: pageAccueil(accueil, t, c) }, { path: ici(c.page) + 'index.html', content: pageTrip(trip, liste, t, c) }, { path: `_ajouts/${t.slug}.json`, content: JSON.stringify(source) + '\n' }];
      });
      const lien = el('a', { href: c.page }, 'Voir la page');
      avance.replaceChildren('C’est publié. La page arrive en ligne dans une à deux minutes.');
      listerAjouts(); attendre(c.page, lien);
    } catch (x) { avance.textContent = ''; erreur.textContent = x.message; } finally { boutons.forEach((b) => (b.disabled = false)); }
  });
  const attendre = async (u, lien) => {
    for (let i = 0; i < 30; i++) {
      await new Promise((r) => setTimeout(r, 10000));
      if ((await fetch(u + '?v=' + Date.now(), { cache: 'no-store' }).catch(() => ({}))).ok) return avance.replaceChildren('C’est en ligne. ', lien);
    }
    avance.replaceChildren('C’est publié, mais la page met plus de temps que prévu à arriver. ', lien);
  };

  // ---------- trips ajoutés : les retirer ----------
  const retirer = async (slug, titre) => {
    const page = `${BASE}trips/${slug}/`;
    await committer(`Retire le trip : ${titre}`, async (ref) => {
      const s = JSON.parse(await texteDe(`_ajouts/${slug}.json`, ref)), D = s.dossier;
      const [l, a] = await Promise.all([texteDe(D + 'trips/index.html', ref), texteDe(D + 'index.html', ref)]), dl = lirePage(l), da = lirePage(a);
      $$('.carte.trip', dl).filter((x) => x.getAttribute('href') === page).forEach((x) => x.remove());
      $$('ul.liste a', da).filter((x) => x.getAttribute('href') === page).forEach((x) => x.closest('li').remove());
      $(`.france path[data-trip="${slug}"]`, da)?.remove();
      // une région ajoutée pour ce trip disparaît avec lui
      if (!$$('.carte.trip', dl).some((x) => x.dataset.region === s.region)) {
        $$('select[name=region] option', dl).filter((o) => o.value === s.region).forEach((o) => o.remove());
        $$('ul.liste', da).filter((u) => u.dataset.region === s.region).forEach((u) => u.remove());
        $$('[data-region-choix]', da).filter((b) => b.dataset.regionChoix === s.region).forEach((b) => b.remove());
      }
      const n = $$('.carte.trip', dl).length; compter(dl, n); compter(da, n);
      const morts = [...new Set([`${D}trips/${slug}/index.html`, D + s.gpx, s.carte, s.grande, ...s.photos.flatMap((p) => [p.f, p.p]), `_ajouts/${slug}.json`])];
      return [{ path: D + 'trips/index.html', content: ecrirePage(dl) }, { path: D + 'index.html', content: ecrirePage(da) }, ...morts.map((path) => ({ path, sha: null }))];
    });
  };
  const listerAjouts = async () => {
    const info = $('#ajouts-info'); info.textContent = '';
    try {
      const L = (await gh(`/contents/_ajouts?ref=${BRANCHE}`)).filter((f) => f.name.endsWith('.json'));
      const T = await Promise.all(L.map(async (f) => JSON.parse(await texteDe(f.path, BRANCHE))));
      $('#ajouts').replaceChildren(...T.filter((s) => s.dossier === DOSSIER).map((s) => {
        const b = el('button', { type: 'button', className: 'nu' }, 'Retirer du site'); let sur = false;
        b.onclick = async () => {
          if (!sur) { sur = true; b.textContent = 'Oui, le retirer'; setTimeout(() => { if (!b.disabled) { sur = false; b.textContent = 'Retirer du site'; } }, 6000); return; }
          b.disabled = true; info.textContent = 'Je le retire…';
          try { await retirer(s.slug, s.titre); await listerAjouts(); info.textContent = 'C’est retiré. Le site se met à jour dans une à deux minutes.'; } catch (e) { info.textContent = e.message; b.disabled = false; }
        };
        return el('li', {}, el('a', { href: `${BASE}trips/${s.slug}/` }, s.titre), b);
      }));
      if (!$('#ajouts li')) info.textContent = 'Aucun pour l’instant.';
    } catch (e) { info.textContent = e.code === 403 || e.code === 404 ? 'Aucun pour l’instant.' : e.message; }
  };

  // ---------- connexion ----------
  $('#nom-depot').textContent = DEPOT;
  $('#lien-cle').href = 'https://github.com/settings/personal-access-tokens/new?' + new URLSearchParams({ name: 'Ajouter un trip', description: 'Page « Ajouter un trip » du site Old Mill Riders', target_name: DEPOT.split('/')[0], expires_in: '366', contents: 'write' });
  const etat = () => { $('#hors').hidden = !!cle; $('#dedans').hidden = !cle; if (cle) listerAjouts(); };
  $('#connecter').addEventListener('click', async () => {
    const k = $('#cle').value.trim(), info = $('#cle-info'); info.textContent = ''; if (!k) return;
    if (!/^(github_pat_|ghp_)\w+$/.test(k)) return void (info.textContent = 'Ce n’est pas une clé GitHub. Elle commence par github_pat_.');
    $('#connecter').disabled = true;
    try { await gh('/git/blobs', { content: 'test', encoding: 'utf-8' }, 'POST', k); cle = k; localStorage.setItem(CLE, k); $('#cle').value = ''; etat(); } // un blob seul ne change rien au dépôt
    catch (e) { info.textContent = e.code === 401 ? 'GitHub ne reconnaît pas cette clé. Recopie-la en entier.' : e.code ? 'Cette clé ne peut pas écrire sur le site. Vérifie les étapes 2 et 3.' : e.message; }
    $('#connecter').disabled = false;
  });
  $('#oublier').addEventListener('click', () => { cle = ''; localStorage.removeItem(CLE); etat(); });
  etat();

  fetch(BASE + 'trips/').then((r) => r.text()).then((h) => { regions = $$('select[name=region] option', lirePage(h)).map((o) => o.value).filter(Boolean); }).catch(() => {}).finally(() => {
    $('#region').append(el('option', { value: '' }, 'Choisir'), ...regions.map((r) => el('option', { value: r }, r)), el('option', { value: '+' }, 'Une autre région'));
  });
})();

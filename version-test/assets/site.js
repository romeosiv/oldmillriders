// Old Mill Riders : filtres, galerie, carte et partage. Les pages restent lisibles sans ce fichier.
(() => {
  const $$ = (s, d = document) => [...d.querySelectorAll(s)], $ = (s, d = document) => d.querySelector(s);
  const simple = (t) => t.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[^a-z0-9 ]/g, ' ');

  // Accueil : choix de la région sur la carte de France
  const regions = $$('[data-region-choix]');
  const montrer = (r) => {
    regions.forEach((b) => b.setAttribute('aria-pressed', b.dataset.regionChoix === r));
    $$('[data-region]').forEach((e) => (e.matches('path') ? e.classList.toggle('on', e.dataset.region === r) : (e.hidden = e.dataset.region !== r)));
  };
  regions.forEach((b) => b.addEventListener('click', () => montrer(b.dataset.regionChoix)));

  // Trips : filtres
  const filtres = $('.filtres');
  if (filtres) {
    const sels = $$('select', filtres), cartes = $$('.trip'), effacer = $('#effacer');
    const maj = () => {
      const f = Object.fromEntries(sels.map((s) => [s.name, s.value]));
      let n = 0;
      cartes.forEach((c) => {
        const d = c.dataset, j = Number(d.jours);
        const ok = (!f.region || d.region === f.region) && (!f.niveau || d.niveau === f.niveau) && (!f.terrain || d.terrain === f.terrain) && (!f.paysage || d.paysage.split(' ').includes(f.paysage)) && (!f.duree || (f.duree === '2' ? j >= 2 : j === Number(f.duree)));
        c.hidden = !ok; n += ok;
      });
      $('#compte').textContent = n ? n + (n > 1 ? ' trips' : ' trip') : 'Aucun trip ne correspond.';
      effacer.hidden = !sels.some((s) => s.value);
    };
    sels.forEach((s) => s.addEventListener('change', maj));
    effacer.addEventListener('click', () => { sels.forEach((s) => (s.value = '')); maj(); });
    maj();
  }

  // Shop : recherche de pièces
  const q = $('#cherche');
  if (q) {
    let moto = '';
    const pieces = $$('.piece:not(.demande)'), choix = $$('[data-moto-choix]');
    const maj = () => {
      const mots = simple(q.value).split(' ').filter(Boolean);
      let n = 0;
      pieces.forEach((p) => {
        const ok = (!moto || !p.dataset.moto || p.dataset.moto === moto) && mots.every((m) => simple(p.dataset.mots).includes(m));
        p.hidden = !ok; n += ok;
      });
      choix.forEach((b) => b.setAttribute('aria-pressed', b.dataset.motoChoix === moto));
      $('#pieces-compte').textContent = n ? n + (n > 1 ? ' pièces' : ' pièce') : 'Aucune pièce trouvée';
      $('#aucune').hidden = n > 0;
    };
    q.addEventListener('input', maj);
    choix.forEach((b) => b.addEventListener('click', () => { moto = b.dataset.motoChoix; maj(); }));
    $('#toutes').addEventListener('click', () => { q.value = ''; moto = ''; maj(); });
  }

  // Page produit : changer de photo
  const vue = $('.vue');
  $$('.vignettes button').forEach((b, i, tous) => b.addEventListener('click', () => {
    vue.src = $('img', b).src; vue.alt = b.getAttribute('aria-label');
    tous.forEach((x) => x.setAttribute('aria-pressed', x === b));
  }));

  // Page d'un trip : partage
  const partage = $('#partager');
  if (partage) partage.addEventListener('click', async () => {
    const u = location.href.split('#')[0];
    try {
      if (navigator.share) return await navigator.share({ title: document.title, url: u });
      await navigator.clipboard.writeText(u); $('#partage').textContent = 'Lien copié.';
    } catch (e) { if (e.name !== 'AbortError') $('#partage').textContent = u; }
  });

  // Page d'un trip : photos en grand
  const boite = $('#galerie');
  if (boite) {
    const vues = $$('.photos button'), zone = $('div', boite); let i = 0;
    const voir = (k) => {
      i = (k + vues.length) % vues.length;
      const d = vues[i].dataset, m = document.createElement(d.video ? 'video' : 'img');
      m.src = d.video || d.grande || $('img', vues[i]).src;
      if (d.video) { m.controls = true; m.autoplay = true; m.playsInline = true; } else m.alt = $('img', vues[i]).alt;
      zone.replaceChildren(m); $('p', boite).textContent = `${i + 1} sur ${vues.length}`;
    };
    vues.forEach((b, k) => b.addEventListener('click', () => { voir(k); boite.showModal(); }));
    $('.avant', boite).addEventListener('click', () => voir(i - 1));
    $('.apres', boite).addEventListener('click', () => voir(i + 1));
    $('.fermer', boite).addEventListener('click', () => boite.close());
    boite.addEventListener('close', () => zone.replaceChildren());
    boite.addEventListener('keydown', (e) => { if (e.key === 'ArrowLeft') voir(i - 1); if (e.key === 'ArrowRight') voir(i + 1); });
    let x = null;
    zone.addEventListener('touchstart', (e) => { x = e.touches.length === 1 ? e.touches[0].clientX : null; }, { passive: true });
    zone.addEventListener('touchend', (e) => { if (x === null) return; const d = e.changedTouches[0].clientX - x; if (Math.abs(d) > 50) voir(i + (d < 0 ? 1 : -1)); }, { passive: true });
  }

  // Page d'un trip : carte interactive, qui remplace le tracé dessiné si elle se charge
  const fond = $('.plan .fond'), trace = $('#trace');
  if (fond && trace && fond.dataset.leaflet) {
    const base = fond.dataset.leaflet;
    const css = Object.assign(document.createElement('link'), { rel: 'stylesheet', href: base + 'leaflet.css' });
    const js = Object.assign(document.createElement('script'), { src: base + 'leaflet.js' });
    css.onload = () => document.head.append(js);
    js.onload = () => {
      const pts = JSON.parse(trace.textContent), z = document.createElement('div');
      z.style.cssText = 'position:absolute;inset:0'; fond.append(z);
      const carte = L.map(z, { scrollWheelZoom: false });
      const ligne = L.polyline(pts, { color: '#0d0d0d', weight: 4, dashArray: fond.dataset.etapes ? '2 9' : null }).addTo(carte);
      carte.fitBounds(ligne.getBounds(), { padding: [24, 24] });
      const tuiles = L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', { maxZoom: 19, attribution: '© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>' }).addTo(carte);
      tuiles.once('tileload', () => $(':scope > svg', fond)?.remove());
      z.style.background = 'transparent';
      const rond = (p, c, t) => L.circleMarker(p, { radius: 8, color: '#0d0d0d', weight: 3, fillColor: c, fillOpacity: 1 }).addTo(carte).bindTooltip(t);
      JSON.parse($('#villes').textContent).forEach(([n, la, lo, cote]) => L.circleMarker([la, lo], { radius: 5, color: '#0d0d0d', weight: 3, fillColor: '#ffffff', fillOpacity: 1 }).addTo(carte).bindTooltip(n, { permanent: true, direction: cote, className: 'ville', offset: { right: [6, 0], left: [-6, 0], top: [0, -5], bottom: [0, 5] }[cote] }));
      const boucle = L.latLng(pts[0]).distanceTo(pts.at(-1)) < 1500;
      if (!boucle) rond(pts.at(-1), '#ffffff', 'Arrivée');
      rond(pts[0], '#ff7a1a', boucle ? 'Départ et arrivée' : 'Départ');
      let echec = 0; tuiles.on('tileerror', () => { if (++echec === 4 && $(':scope > svg', fond)) { carte.remove(); z.remove(); } });
    };
    document.head.append(css);
  }

  // Demande de pièce : photos allégées avant l'envoi (10 Mo au total acceptés par le service)
  const devis = $('.devis');
  if (devis) {
    const alerte = $('[role=alert]', devis), bouton = $('button', devis), prets = new WeakSet();
    const alleger = async (champ) => {
      const f = champ.files[0];
      if (!f || prets.has(f) || f.size < 1.5e6 || !f.type.startsWith('image/')) return;
      try {
        const im = await createImageBitmap(f), k = Math.min(1, 2000 / Math.max(im.width, im.height));
        const c = Object.assign(document.createElement('canvas'), { width: im.width * k, height: im.height * k });
        c.getContext('2d').drawImage(im, 0, 0, c.width, c.height);
        const b = await new Promise((r) => c.toBlob(r, 'image/jpeg', 0.85));
        if (!b || b.size >= f.size) return;
        const petit = new File([b], f.name.replace(/\.\w+$/, '') + '.jpg', { type: 'image/jpeg' }), d = new DataTransfer();
        d.items.add(petit); prets.add(petit); champ.files = d.files;
      } catch (e) { /* format illisible ici : on garde l'original */ }
    };
    devis.addEventListener('submit', async (e) => {
      e.preventDefault(); alerte.textContent = ''; bouton.disabled = true;
      const champs = $$('input[type=file]', devis);
      for (const c of champs) await alleger(c);
      bouton.disabled = false;
      if (champs.reduce((t, c) => t + (c.files[0]?.size || 0), 0) > 9.5e6) return void (alerte.textContent = 'Les photos sont trop lourdes. Enlèves-en une, ou choisis des photos plus petites.');
      if (devis.dataset.apercu) return void (alerte.textContent = 'Ceci est un aperçu : la demande est bien remplie, mais rien n’est envoyé.');
      devis._next.value = new URL('/version-test/shop/demande-recue/', location.origin).href;
      devis.submit();
    });
  }
})();

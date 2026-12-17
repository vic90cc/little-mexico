// Prototipo de la tienda parental. Replica las reglas de packages/little_commerce/purchase_advisor.dart
// (la fuente de verdad es el paquete Dart). Estado solo en memoria: nada se guarda ni se envía.
(() => {
  const C = window.CATALOG, CUR = 'USD';
  const worlds = Object.fromEntries(C.worlds.map(w => [w.world_id, w]));
  const products = C.products.filter(p => p.kind !== 'subscription');
  const state = { owned: new Set(['magical_village']), released: false, purchased: new Set() };
  const $ = id => document.getElementById(id);
  const t = w => worlds[w].title.es;
  const price = p => C.price_tiers[p.price_tier][CUR];
  const money = v => 'US$' + v.toFixed(2);

  // Puerta parental: operación aritmética de dos dígitos, nueva en cada intento.
  let ans;
  const newQ = () => { const a = 12 + Math.floor(Math.random() * 30), b = 11 + Math.floor(Math.random() * 20); ans = a + b; $('gate-q').textContent = `¿Cuánto es ${a} + ${b}?`; $('gate-in').value = ''; };
  newQ();
  $('gate-form').addEventListener('submit', e => {
    e.preventDefault();
    if (Number($('gate-in').value) === ans) { $('gate').hidden = true; $('store').hidden = false; render(); }
    else { $('gate-err').hidden = false; newQ(); }
  });

  const isReleased = w => state.released || (worlds[w].status === 'released');
  const available = p => p.status === 'active' && p.world_ids.every(isReleased);
  const singleFor = w => products.find(p => p.kind === 'world' && p.world_ids[0] === w);

  function advise(p) {
    const fresh = p.world_ids.filter(w => !state.owned.has(w));
    const have = p.world_ids.filter(w => state.owned.has(w));
    let singles = null;
    if (fresh.length) {
      let s = 0;
      for (const w of fresh) { const sp = singleFor(w); if (!sp || !available(sp)) { s = NaN; break; } s += price(sp); }
      singles = isNaN(s) ? null : Math.round(s * 100) / 100;
    }
    let label, rec;
    if (!fresh.length) { label = 'owned'; rec = 'alreadyOwned'; }
    else if (p.status === 'retired') { label = 'retired'; rec = 'notAvailable'; }
    else if (!available(p)) { label = 'soon'; rec = 'notAvailable'; }
    else { label = have.length ? 'partial' : 'available'; rec = (p.kind === 'bundle' && singles !== null && singles <= price(p)) ? 'buySinglesInstead' : 'buy'; }
    return { p, fresh, have, singles, label, rec, canBuy: rec === 'buy' || rec === 'buySinglesInstead' };
  }

  const LABEL = { available: 'Disponible', owned: 'Adquirido', partial: 'Disponible · ya tienes una parte', soon: 'Próximamente', retired: 'Ya no se vende' };

  function card(a) {
    const p = a.p, el = document.createElement('article');
    el.className = 'item'; el.dataset.product = p.product_id; el.dataset.label = a.label;
    const img = p.kind === 'world' ? `<img src="../landing/${worlds[p.world_ids[0]].art}" alt="">` : '';
    const name = p.kind === 'world' ? t(p.world_ids[0]) : `${p.title.es} · ${p.world_ids.length} mundos`;
    let extra = '';
    if (p.kind === 'bundle') extra = a.have.length && a.fresh.length
      ? `<p class="small">Recibirás ${a.fresh.length} mundo(s) nuevo(s). Ya tienes: ${a.have.map(t).join(', ')}.</p>`
      : `<p class="small">${p.world_ids.map(t).join(' · ')}</p>`;
    el.innerHTML = `<div class="row">${img}<div><h3>${name}</h3><span class="label l-${a.label}">${LABEL[a.label]}</span></div></div>
      ${extra}${a.canBuy ? `<div class="price">${money(price(p))}</div><button class="ghost" data-open="${p.product_id}">Ver detalle</button>` : ''}`;
    return el;
  }

  function render() {
    $('owned-list').textContent = [...state.owned].map(t).join(' · ');
    $('sim-owned').innerHTML = C.worlds.filter(w => w.tier === 'premium').map(w =>
      `<label><input type="checkbox" data-own="${w.world_id}" ${state.owned.has(w.world_id) ? 'checked' : ''}> ${w.title.es}</label>`).join('');
    const ws = $('worlds'), bs = $('bundles'); ws.innerHTML = bs.innerHTML = '';
    const all = products.map(advise);
    // Los paquetes que no aportan nada nuevo no se sugieren (se ocultan).
    all.filter(a => a.p.kind === 'world').forEach(a => ws.appendChild(card(a)));
    all.filter(a => a.p.kind === 'bundle' && a.rec !== 'alreadyOwned').forEach(a => bs.appendChild(card(a)));
  }

  document.addEventListener('change', e => {
    if (e.target.id === 'sim-released') { state.released = e.target.checked; render(); }
    const w = e.target.dataset && e.target.dataset.own;
    if (w) { e.target.checked ? state.owned.add(w) : state.owned.delete(w); render(); }
    if (e.target.id === 'd-overlap-ok') $('d-buy').disabled = !e.target.checked;
  });

  let current;
  document.addEventListener('click', e => {
    const id = e.target.dataset && e.target.dataset.open;
    if (id) openDetail(products.find(p => p.product_id === id));
  });
  function openDetail(p) {
    const a = advise(p); current = a;
    $('d-title').textContent = p.kind === 'world' ? t(p.world_ids[0]) : p.title.es;
    $('d-worlds').innerHTML = p.world_ids.map(w => state.owned.has(w)
      ? `<li class="have">✓ ${t(w)} — ya lo tienes</li>` : `<li class="new">＋ ${t(w)} — incluido en este paquete (nuevo)</li>`).join('');
    let adv = `Precio: ${money(price(p))} · pago único. Lo que compres no caduca y se puede restaurar.`;
    if (a.rec === 'buySinglesInstead') adv += ` Te conviene más comprar por separado los mundos que te faltan: ${money(a.singles)} en total.`;
    $('d-advice').textContent = adv;
    const overlap = p.kind === 'bundle' && a.have.length > 0;
    $('d-overlap').hidden = !overlap;
    $('d-overlap-ok').checked = false;
    $('d-overlap-txt').textContent = `Entiendo que ya tengo ${a.have.length} de estos ${p.world_ids.length} mundos y que el precio del paquete no cambia.`;
    $('d-buy').disabled = overlap;
    $('d-result').hidden = true;
    $('detail').showModal();
  }
  $('d-cancel').addEventListener('click', () => $('detail').close());
  $('d-buy').addEventListener('click', () => {
    current.p.world_ids.forEach(w => state.owned.add(w)); state.purchased.add(current.p.product_id);
    $('d-result').textContent = `Listo (simulado): ${current.fresh.map(t).join(', ')} ya está en el mapa. No se cobró nada.`;
    $('d-result').hidden = false; $('d-buy').disabled = true; render();
  });
  $('restore').addEventListener('click', () => {
    let n = 0;
    state.purchased.forEach(id => products.find(p => p.product_id === id).world_ids.forEach(w => { if (!state.owned.has(w)) { state.owned.add(w); n++; } }));
    $('restore-msg').textContent = n ? `Restauramos ${n} mundo(s) comprados en esta simulación.` : 'Tus compras ya están al día (simulación).';
    $('restore-msg').hidden = false; render();
  });
})();

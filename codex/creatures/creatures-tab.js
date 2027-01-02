/* Unraveling the Rift · Lore Codex · Creatures tab
   Loaded by quiz.js on the Lore Codex page. It adds its own tab button (after Celestials) and its own view,
   so the page itself does not have to change.
   Text comes from codex/creatures/creatures.json. Cards load live from the set files and are matched by card
   name or by the tag printed on the card, so new printings show up here on their own. Region counts come from
   the region tag printed on each card. */
(function(){
'use strict';
if(window.__utrCre) return; window.__utrCre = true;

var BASE = 'https://raw.githubusercontent.com/unravelingtherift/collect-bound-data/main/';
var SETS = ['ogn','ogs','sfd','unl','ven','rad'];   /* add a set file here when a new set is loaded into the Cards tab */
var SET_NAME = {OGN:'Origins',OGS:'Proving Grounds',SFD:'Spiritforged',UNL:'Unleashed',VEN:'Vendetta',RAD:'Radiance',LGC:'Legacy',REC:'The Reckoning'};
var NEW_UNTIL = new Date('2027-02-20T23:59:59');

function esc(s){ return String(s == null ? '' : s).replace(/[&<>"]/g, function(c){ return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]; }); }
function jget(u){ return fetch(u).then(function(r){ if(!r.ok) throw new Error(u); return r.json(); }); }

var CSS = '\
#utr-cre{--cg:var(--gold,#e9c46a);--ci:var(--ink,#f3efe3);--cd:var(--ink-dim,#9d9cae);--cp:var(--panel,#141626);--cl:var(--line,rgba(255,255,255,.12));max-width:1180px;margin:0 auto;padding:28px 18px 64px;color:var(--ci)}\
#utr-cre *{box-sizing:border-box}\
#utr-cre .c-eyebrow{font-size:.72rem;letter-spacing:.22em;text-transform:uppercase;color:var(--cg)}\
#utr-cre h2{font-family:Georgia,serif;font-size:clamp(1.6rem,4vw,2.3rem);margin:6px 0 10px;color:#fff3d1;line-height:1.2}\
#utr-cre .c-intro{max-width:760px;line-height:1.65;color:var(--ci);opacity:.92;margin:0 0 20px}\
#utr-cre .c-reck{display:flex;gap:16px;align-items:flex-start;border:1px solid rgba(233,196,106,.55);background:linear-gradient(120deg,rgba(127,180,255,.12),rgba(233,196,106,.08));border-radius:16px;padding:16px 18px;margin:0 0 22px}\
#utr-cre .c-reck-star{flex:none;width:44px;height:44px;border-radius:50%;display:grid;place-items:center;background:rgba(127,180,255,.18);border:1px solid rgba(127,180,255,.6);font-size:1.4rem}\
#utr-cre .c-badge{display:inline-block;font-size:.68rem;letter-spacing:.14em;text-transform:uppercase;padding:3px 10px;border-radius:999px;border:1px solid var(--cg);color:var(--cg);margin-bottom:6px}\
#utr-cre .c-reck h3{margin:0 0 6px;font-family:Georgia,serif;font-size:1.15rem;color:#fff3d1}\
#utr-cre .c-reck p{margin:0;line-height:1.6;font-size:.95rem}\
#utr-cre .c-filters{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 22px}\
#utr-cre .c-chip{background:transparent;color:var(--ci);border:1px solid var(--cl);border-radius:999px;padding:8px 16px;font:inherit;font-size:.9rem;cursor:pointer}\
#utr-cre .c-chip:hover{border-color:var(--cg)}\
#utr-cre .c-chip.on{background:var(--cg);color:#1a1408;border-color:var(--cg);font-weight:700}\
#utr-cre .c-group{margin:0 0 34px}\
#utr-cre .c-group>h3{font-family:Georgia,serif;font-size:1.45rem;margin:0;color:#fff3d1}\
#utr-cre .c-group>h3 small{font-family:inherit;font-size:.8rem;color:var(--cd);font-weight:400;margin-left:10px;letter-spacing:.04em}\
#utr-cre .c-blurb{max-width:760px;line-height:1.6;color:var(--cd);margin:6px 0 16px;font-size:.95rem}\
#utr-cre .c-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(330px,1fr));gap:16px;align-items:start}\
#utr-cre .c-card{background:var(--cp);border:1px solid var(--cl);border-left:4px solid var(--ac,#e9c46a);border-radius:14px;padding:16px;display:flex;flex-direction:column;gap:12px}\
#utr-cre .c-head{display:flex;gap:14px;align-items:center}\
#utr-cre .c-pic{flex:none;width:72px;height:72px;border-radius:50%;overflow:hidden;border:2px solid var(--ac,#e9c46a);background:#0e0c1a;display:grid;place-items:center;font-size:1.8rem;color:var(--ac,#e9c46a)}\
#utr-cre .c-pic img{width:100%;height:100%;object-fit:cover;object-position:center 18%;transform:scale(1.5);transform-origin:50% 30%}\
#utr-cre .c-name{font-family:Georgia,serif;font-size:1.2rem;color:#fff3d1;line-height:1.2}\
#utr-cre .c-title{font-size:.85rem;color:var(--ac,#e9c46a)}\
#utr-cre .c-role{display:inline-block;margin-top:4px;font-size:.72rem;letter-spacing:.06em;text-transform:uppercase;color:var(--cd)}\
#utr-cre .c-lore{margin:0;line-height:1.6;font-size:.94rem}\
#utr-cre .c-conn{margin:0;line-height:1.6;font-size:.92rem;color:var(--cd);border-top:1px dashed var(--cl);padding-top:10px}\
#utr-cre .c-tag{display:inline-block;font-size:.7rem;letter-spacing:.08em;text-transform:uppercase;padding:2px 9px;border-radius:999px;border:1px solid rgba(127,180,255,.7);color:#9cc5ff;margin-right:6px}\
#utr-cre .c-btns{display:flex;flex-wrap:wrap;gap:8px}\
#utr-cre .c-btn{background:transparent;color:#fff3d1;border:1px solid rgba(233,196,106,.6);border-radius:999px;padding:8px 16px;font:inherit;font-size:.88rem;cursor:pointer}\
#utr-cre .c-btn:hover{background:rgba(233,196,106,.12)}\
#utr-cre .c-more{display:none;flex-direction:column;gap:14px}\
#utr-cre .c-card.open .c-more{display:flex}\
#utr-cre .c-more h4{margin:0 0 6px;font-size:.78rem;letter-spacing:.14em;text-transform:uppercase;color:var(--cg)}\
#utr-cre .c-mech{margin:0;padding:0;list-style:none;display:grid;gap:6px}\
#utr-cre .c-mech li{font-size:.9rem;line-height:1.5}\
#utr-cre .c-mech b{color:#fff3d1}\
#utr-cre .c-cards{display:flex;gap:12px;overflow-x:auto;padding-bottom:8px;scroll-snap-type:x proximity}\
#utr-cre .c-ct{flex:none;width:168px;scroll-snap-align:start;display:flex;flex-direction:column;gap:6px}\
#utr-cre .c-ct a{display:block;border-radius:10px;overflow:hidden;border:1px solid var(--cl);aspect-ratio:5/7;background:#0e0c1a}\
#utr-cre .c-ct img{width:100%;height:100%;object-fit:cover;display:block}\
#utr-cre .c-ct b{font-size:.84rem;color:#fff3d1;line-height:1.25}\
#utr-cre .c-ct small{font-size:.74rem;color:var(--cd);line-height:1.3}\
#utr-cre .c-ct p{margin:0;font-size:.78rem;line-height:1.45;color:var(--ci);opacity:.9}\
#utr-cre .c-ico{display:inline-block;min-width:1.35em;padding:0 .3em;border-radius:999px;background:rgba(233,196,106,.18);border:1px solid rgba(233,196,106,.5);font-size:.85em;text-align:center}\
#utr-cre .c-none{color:var(--cd);font-size:.9rem;margin:0}\
#utr-cre .c-load{padding:40px 0;color:var(--cd)}\
#utr-cre .c-regions{display:flex;flex-wrap:wrap;gap:6px;margin:0}\
#utr-cre .c-reg{background:transparent;color:var(--ci);border:1px solid var(--cl);border-radius:999px;padding:5px 12px;font:inherit;font-size:.8rem;cursor:pointer}\
#utr-cre .c-reg b{color:var(--cg);margin-left:4px}\
#utr-cre .c-reg.on{background:var(--cg);color:#1a1408;border-color:var(--cg)}\
#utr-cre .c-reg.on b{color:#1a1408}\
#utr-cre .c-ties{margin:0;font-size:.88rem;color:var(--cd);line-height:1.5}\
#utr-cre .c-kind{display:inline-block;margin-top:4px;font-size:.72rem;letter-spacing:.06em;text-transform:uppercase;color:var(--cd)}\
#utr-cre .c-showall{align-self:flex-start}\
@media(max-width:640px){#uc-codex .tab-row{display:grid;grid-template-columns:1fr 1fr;gap:0 6px}#uc-codex .tab-row .tab{padding:10px 6px;text-align:center;font-size:.9rem;line-height:1.25}#uc-codex .tab-row .tab small{letter-spacing:.04em}}\
@media(max-width:520px){#utr-cre{padding:20px 12px 56px}#utr-cre .c-grid{grid-template-columns:1fr}#utr-cre .c-reck{flex-direction:column}#utr-cre .c-ct{width:150px}}';


var DATA = null, CHAMPS = {}, CARDS = null, CTEXT = {}, built = false, view = null, mount = null, tabBtn = null;
var REGIONS = ['Noxus','Demacia','Ionia','Bilgewater','Mount Targon','Shurima','Freljord','Zaun','Shadow Isles','Piltover','The Void','Bandle City','Ixtal','Icathia'];
var SHOW_FIRST = 8;

/* ---- cards ---- */
function textKey(c){ var m = String(c.cn || '').match(/^([A-Za-z]*)(\d+)/); if(!m) return ''; return c.se + '-' + m[1].toUpperCase() + m[2].padStart(m[1] ? 2 : 3, '0'); }
function fmt(s){
  return esc(s).replace(/\[(\d+)\]/g, '<span class="c-ico" title="Energy cost">$1</span>')
    .replace(/\[([A-Za-z]+)\]/g, '<span class="c-ico">$1</span>').replace(/\n/g, '<br>');
}
function tagList(c){ return String(c.tg || '').split(',').map(function(s){ return s.trim(); }).filter(Boolean); }
function regionOf(c){ var t = tagList(c).filter(function(x){ return REGIONS.indexOf(x) > -1; }); return t; }
function sortCards(out){
  var kindRank = {'Legend':0,'Champion Unit':1,'Unit':2,'Battlefield':3,'Battlefield Gear Token':3};
  out.sort(function(a, b){
    return SETS.indexOf(a.se.toLowerCase()) - SETS.indexOf(b.se.toLowerCase()) || ((kindRank[a.ty] == null ? 4 : kindRank[a.ty]) - (kindRank[b.ty] == null ? 4 : kindRank[b.ty])) || (parseInt(a.cn, 10) || 0) - (parseInt(b.cn, 10) || 0);
  });
  return out;
}
function cardsFor(entry){
  if(!CARDS) return [];
  var names = (entry.names || []).map(function(n){ return n.toLowerCase(); }), tags = (entry.tags || []).map(function(t){ return t.toLowerCase(); }), seen = {}, out = [];
  CARDS.forEach(function(c){
    if(/alternate art/i.test(c.ra || '')) return;
    var ok = names.indexOf(String(c.nm).toLowerCase()) > -1;
    if(!ok && tags.length){ var tg = tagList(c).map(function(t){ return t.toLowerCase(); }); ok = tags.some(function(w){ return tg.indexOf(w) > -1; }); }
    if(!ok) return;
    var k = c.se + '|' + c.nm; if(seen[k]) return; seen[k] = 1; out.push(c);
  });
  return sortCards(out);
}
/* cards whose printed text talks about the family but that are not tagged with it */
function caringFor(entry, have){
  if(!entry.care || !CARDS) return [];
  var re = new RegExp('\\b' + entry.care + 's?\\b', 'i'), seen = {}, out = [];
  have.forEach(function(c){ seen[c.se + '|' + c.nm] = 1; });
  CARDS.forEach(function(c){
    if(/alternate art/i.test(c.ra || '')) return;
    var t = CTEXT[textKey(c)]; if(!t || !t.text || !re.test(t.text)) return;
    var k = c.se + '|' + c.nm; if(seen[k]) return; seen[k] = 1; out.push(c);
  });
  return sortCards(out);
}
function cardTile(c){
  var t = CTEXT[textKey(c)], txt = t && t.text ? '<p>' + fmt(t.text) + '</p>' : '';
  var num = String(c.cn || '').replace(/[a-z*]+$/i, '');
  var rg = regionOf(c).join(', ');
  var img = c.img ? '<a href="' + esc(c.img) + '" target="_blank" rel="noopener" title="Open the card picture"><img src="' + esc(c.img) + '" alt="' + esc(c.nm) + '" loading="lazy"></a>' : '';
  return '<div class="c-ct" data-r="' + esc(regionOf(c).join('|')) + '">' + img + '<b>' + esc(c.nm) + '</b><small>' + esc(SET_NAME[c.se] || c.se) + ' · #' + esc(num) + ' · ' + esc(c.ty) + (c.ra ? ' · ' + esc(c.ra) : '') + (rg ? ' · ' + esc(rg) : '') + '</small>' + txt + '</div>';
}
function tally(cards){
  var n = {}; cards.forEach(function(c){ regionOf(c).forEach(function(r){ n[r] = (n[r] || 0) + 1; }); });
  return Object.keys(n).map(function(r){ return {r: r, n: n[r]}; }).sort(function(a, b){ return b.n - a.n || a.r.localeCompare(b.r); });
}

/* ---- entry card ---- */
function portrait(e, cards){
  var best = cards.filter(function(c){ return c.nm.toLowerCase() === String(e.name).toLowerCase() && c.img; })[0]
    || cards.filter(function(c){ return /unit/i.test(c.ty) && c.img; })[0] || cards.filter(function(c){ return c.img; })[0];
  if(best) return '<img src="' + esc(best.img) + '" alt="" loading="lazy">';
  return '&#10022;';
}
function entryHtml(e){
  var cards = cardsFor(e), care = caringFor(e, cards), ties = tally(cards);
  var lore = e.lore || (cards.length ? 'Riftbound tags ' + cards.length + ' cards as ' + e.name + '.' : '');
  var sig = e.significance || '';
  var tieLine = e.family && ties.length ? '<p class="c-ties">Strongest ties: ' + ties.slice(0, 3).map(function(t){ return esc(t.r) + ' (' + t.n + ')'; }).join(', ') + '.</p>' : '';
  var regs = ties.length ? '<div><h4>Where Riftbound places them</h4><div class="c-regions">' + ties.map(function(t){ return '<button type="button" class="c-reg" data-r="' + esc(t.r) + '">' + esc(t.r) + '<b>' + t.n + '</b></button>'; }).join('') + '</div></div>' : '';
  var strip = cards.length ? '<div><h4>Riftbound cards (<span data-count>' + cards.length + '</span>)</h4><div class="c-cards" data-strip>' + cards.map(cardTile).join('') + '</div>' +
    (cards.length > SHOW_FIRST ? '<button type="button" class="c-btn c-showall" data-all>Show all ' + cards.length + ' cards</button>' : '') + '</div>' : '';
  var careBlock = care.length ? '<div><h4>Cards that reward ' + esc(e.name) + ' (' + care.length + ')</h4><div class="c-cards">' + care.slice(0, 12).map(cardTile).join('') + '</div></div>' : '';
  var hasMore = !!(strip || careBlock);
  var links = (e.links || []).map(function(l){ return '<button type="button" class="c-btn" data-link="' + esc(l.tab || '') + '" data-scroll="' + esc(l.scroll || '') + '">' + esc(l.label) + '</button>'; }).join('');
  var btns = (hasMore ? '<button type="button" class="c-btn" data-more aria-expanded="false">Show cards &amp; regions</button>' : '') + links;
  return '<article class="c-card" id="cre-' + esc(e.id) + '" style="--ac:' + esc(e.color || '#e9c46a') + '" data-id="' + esc(e.id) + '">' +
    '<div class="c-head"><div class="c-pic">' + portrait(e, cards) + '</div><div><div class="c-name">' + esc(e.name) + '</div><span class="c-kind">' + esc(e.kind || '') + '</span></div></div>' +
    (lore ? '<p class="c-lore">' + esc(lore) + '</p>' : '') + (sig ? '<p class="c-conn">' + esc(sig) + '</p>' : '') + tieLine +
    (btns ? '<div class="c-btns">' + btns + '</div>' : '') +
    (hasMore ? '<div class="c-more">' + regs + strip + careBlock + '</div>' : '') + '</article>';
}

/* ---- page ---- */
function build(){
  var d = DATA, h = '<div class="c-eyebrow">Lore Codex</div><h2>Creatures</h2><p class="c-intro">' + esc(d.intro) + '</p>';
  if(d.reckoning) h += '<div class="c-reck"><div class="c-reck-star" aria-hidden="true">&#10022;</div><div><span class="c-badge">' + esc(d.reckoning.badge) + '</span><h3>' + esc(d.reckoning.title) + '</h3><p>' + esc(d.reckoning.text) + '</p></div></div>';
  h += '<div class="c-filters" role="group" aria-label="Show a group"><button type="button" class="c-chip on" data-g="all">All</button>' +
    d.groups.map(function(g){ return '<button type="button" class="c-chip" data-g="' + esc(g.id) + '">' + esc(g.name) + '</button>'; }).join('') + '</div>';
  d.groups.forEach(function(g){
    var list = d.entries.filter(function(e){ return e.group === g.id; });
    h += '<section class="c-group" data-g="' + esc(g.id) + '"><h3>' + esc(g.name) + '<small>' + esc(g.short) + '</small></h3><p class="c-blurb">' + esc(g.blurb) + '</p><div class="c-grid">' + list.map(entryHtml).join('') + '</div></section>';
  });
  mount.innerHTML = h;
  applyLimits();
}
/* show the first few cards of each strip until "Show all" is pressed; a region filter works on top of that */
function applyLimits(root){
  (root || mount).querySelectorAll('[data-strip]').forEach(function(strip){
    var card = strip.closest('.c-card'), reg = card.dataset.region || '', all = card.dataset.all === '1', shown = 0, total = 0;
    strip.querySelectorAll('.c-ct').forEach(function(t){
      var ok = !reg || String(t.dataset.r).split('|').indexOf(reg) > -1; if(ok) total++;
      var vis = ok && (all || reg || shown < SHOW_FIRST); if(vis && ok) shown++;
      t.style.display = vis ? '' : 'none';
    });
    var cnt = card.querySelector('[data-count]'); if(cnt) cnt.textContent = total;
    var b = card.querySelector('[data-all]'); if(b) b.style.display = (all || reg || total <= SHOW_FIRST) ? 'none' : '';
  });
}
function openCard(id){
  var card = document.getElementById('cre-' + id); if(!card) return;
  var g = mount.querySelector('.c-chip[data-g="all"]'); if(g) g.click();
  card.classList.add('open'); var mb = card.querySelector('[data-more]'); if(mb){ mb.setAttribute('aria-expanded', true); mb.textContent = 'Hide cards & regions'; }
  card.scrollIntoView({block: 'start', behavior: 'smooth'});
}
function wire(){
  mount.addEventListener('click', function(ev){
    var t = ev.target.closest('button'); if(!t) return;
    var card = t.closest('.c-card');
    if(t.classList.contains('c-chip')){
      mount.querySelectorAll('.c-chip').forEach(function(b){ b.classList.toggle('on', b === t); });
      mount.querySelectorAll('.c-group').forEach(function(s){ s.hidden = t.dataset.g !== 'all' && s.dataset.g !== t.dataset.g; });
    } else if(t.hasAttribute('data-more')){
      var open = card.classList.toggle('open');
      t.setAttribute('aria-expanded', open); t.textContent = open ? 'Hide cards & regions' : 'Show cards & regions';
    } else if(t.classList.contains('c-reg')){
      var on = !t.classList.contains('on');
      card.querySelectorAll('.c-reg').forEach(function(b){ b.classList.remove('on'); });
      if(on) t.classList.add('on'); card.dataset.region = on ? t.dataset.r : ''; applyLimits(card);
    } else if(t.hasAttribute('data-all')){
      card.dataset.all = '1'; applyLimits(card);
    } else if(t.hasAttribute('data-link')){
      if(t.dataset.scroll) openCard(t.dataset.scroll);
      else { var tb = document.querySelector('#uc-codex .tab[data-tab="' + t.dataset.link + '"]'); if(tb){ tb.click(); var top = document.getElementById('tabsBar'); if(top) top.scrollIntoView({block: 'start'}); } }
    }
  });
}
function load(){
  mount.innerHTML = '<p class="c-load">Loading the Creatures&hellip;</p>';
  var sets = SETS.map(function(s){ return jget(BASE + s + '.json').catch(function(){ return []; }); });
  return Promise.all([jget(BASE + 'codex/creatures/creatures.json'), jget(BASE + 'cardtext.json').catch(function(){ return {}; })].concat(sets)).then(function(r){
    DATA = r[0]; CTEXT = r[1] || {};
    CARDS = []; r.slice(2).forEach(function(rows){ if(Array.isArray(rows)) CARDS = CARDS.concat(rows); });
    build(); wire();
  }).catch(function(){ mount.innerHTML = '<p class="c-load">The Creatures could not be loaded right now. Please refresh in a moment.</p>'; built = false; });
}

/* ---- tab wiring ---- */
function show(){
  ['legendsView','cardsView','regionsView','celestialsView'].forEach(function(id){ var v = document.getElementById(id); if(v) v.hidden = true; });
  view.hidden = false;
  document.querySelectorAll('#uc-codex .tab').forEach(function(t){ var on = t === tabBtn; t.classList.toggle('active', on); t.setAttribute('aria-selected', on); });
  if(!built){ built = true; load(); }
  try{ history.replaceState(null, '', '#creatures'); }catch(e){}
}
function init(){
  var row = document.querySelector('#uc-codex .tab-row'), after = document.getElementById('celestialsView') || document.getElementById('regionsView');
  if(!row || !after) return false;
  if(row.querySelector('[data-tab="creatures"]')) return true;
  var st = document.createElement('style'); st.textContent = CSS; document.head.appendChild(st);
  tabBtn = document.createElement('button'); tabBtn.type = 'button'; tabBtn.className = 'tab'; tabBtn.setAttribute('role', 'tab'); tabBtn.setAttribute('aria-selected', 'false'); tabBtn.dataset.tab = 'creatures';
  tabBtn.innerHTML = 'Creatures' + (new Date() <= NEW_UNTIL ? ' <span class="new-pill">New</span>' : '') + ' <small>Monsters &middot; Dragons &middot; Poros</small>';
  var cel = row.querySelector('[data-tab="celestials"]'); if(cel) cel.after(tabBtn); else row.appendChild(tabBtn);
  view = document.createElement('div'); view.id = 'creaturesView'; view.hidden = true;
  mount = document.createElement('div'); mount.id = 'utr-cre'; view.appendChild(mount);
  after.parentNode.insertBefore(view, after.nextSibling);
  tabBtn.addEventListener('click', function(){ show(); });
  /* the page's own tabs hide their views; this hides ours when one of them is clicked */
  row.querySelectorAll('.tab').forEach(function(t){ if(t !== tabBtn) t.addEventListener('click', function(){ view.hidden = true; }); });
  if(location.hash === '#creatures') show();
  return true;
}
if(!init()){
  /* the page may still be building: try again a few times, then give up quietly (other pages load quiz.js too) */
  var tries = 0, iv = setInterval(function(){ if(init() || ++tries > 20) clearInterval(iv); }, 250);
}
})();

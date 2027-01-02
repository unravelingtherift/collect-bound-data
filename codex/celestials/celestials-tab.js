/* Unraveling the Rift · Lore Codex · Celestials tab
   Loaded by quiz.js on the Lore Codex page. It adds its own tab button after Regions and its own
   view, so the page itself does not have to change.
   Text comes from codex/celestials/celestials.json. Champions that already have a Legends entry take their
   picture, title, lore and Riftbound mechanics from codex/champs.json. Cards load live from the set files,
   so new printings show up here on their own. */
(function(){
'use strict';
if(window.__utrCel) return; window.__utrCel = true;

var BASE = 'https://raw.githubusercontent.com/unravelingtherift/collect-bound-data/main/';
var SETS = ['ogn','ogs','sfd','unl','ven','rad'];   /* add a set file here when a new set is loaded into the Cards tab */
var SET_NAME = {OGN:'Origins',OGS:'Proving Grounds',SFD:'Spiritforged',UNL:'Unleashed',VEN:'Vendetta',RAD:'Radiance',LGC:'Legacy',REC:'The Reckoning'};
var NEW_UNTIL = new Date('2027-02-15T23:59:59');

function esc(s){ return String(s == null ? '' : s).replace(/[&<>"]/g, function(c){ return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]; }); }
function jget(u){ return fetch(u).then(function(r){ if(!r.ok) throw new Error(u); return r.json(); }); }

var CSS = '\
#utr-cel{--cg:var(--gold,#e9c46a);--ci:var(--ink,#f3efe3);--cd:var(--ink-dim,#9d9cae);--cp:var(--panel,#141626);--cl:var(--line,rgba(255,255,255,.12));max-width:1180px;margin:0 auto;padding:28px 18px 64px;color:var(--ci)}\
#utr-cel *{box-sizing:border-box}\
#utr-cel .c-eyebrow{font-size:.72rem;letter-spacing:.22em;text-transform:uppercase;color:var(--cg)}\
#utr-cel h2{font-family:Georgia,serif;font-size:clamp(1.6rem,4vw,2.3rem);margin:6px 0 10px;color:#fff3d1;line-height:1.2}\
#utr-cel .c-intro{max-width:760px;line-height:1.65;color:var(--ci);opacity:.92;margin:0 0 20px}\
#utr-cel .c-reck{display:flex;gap:16px;align-items:flex-start;border:1px solid rgba(233,196,106,.55);background:linear-gradient(120deg,rgba(127,180,255,.12),rgba(233,196,106,.08));border-radius:16px;padding:16px 18px;margin:0 0 22px}\
#utr-cel .c-reck-star{flex:none;width:44px;height:44px;border-radius:50%;display:grid;place-items:center;background:rgba(127,180,255,.18);border:1px solid rgba(127,180,255,.6);font-size:1.4rem}\
#utr-cel .c-badge{display:inline-block;font-size:.68rem;letter-spacing:.14em;text-transform:uppercase;padding:3px 10px;border-radius:999px;border:1px solid var(--cg);color:var(--cg);margin-bottom:6px}\
#utr-cel .c-reck h3{margin:0 0 6px;font-family:Georgia,serif;font-size:1.15rem;color:#fff3d1}\
#utr-cel .c-reck p{margin:0;line-height:1.6;font-size:.95rem}\
#utr-cel .c-filters{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 22px}\
#utr-cel .c-chip{background:transparent;color:var(--ci);border:1px solid var(--cl);border-radius:999px;padding:8px 16px;font:inherit;font-size:.9rem;cursor:pointer}\
#utr-cel .c-chip:hover{border-color:var(--cg)}\
#utr-cel .c-chip.on{background:var(--cg);color:#1a1408;border-color:var(--cg);font-weight:700}\
#utr-cel .c-group{margin:0 0 34px}\
#utr-cel .c-group>h3{font-family:Georgia,serif;font-size:1.45rem;margin:0;color:#fff3d1}\
#utr-cel .c-group>h3 small{font-family:inherit;font-size:.8rem;color:var(--cd);font-weight:400;margin-left:10px;letter-spacing:.04em}\
#utr-cel .c-blurb{max-width:760px;line-height:1.6;color:var(--cd);margin:6px 0 16px;font-size:.95rem}\
#utr-cel .c-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(330px,1fr));gap:16px;align-items:start}\
#utr-cel .c-card{background:var(--cp);border:1px solid var(--cl);border-left:4px solid var(--ac,#e9c46a);border-radius:14px;padding:16px;display:flex;flex-direction:column;gap:12px}\
#utr-cel .c-head{display:flex;gap:14px;align-items:center}\
#utr-cel .c-pic{flex:none;width:72px;height:72px;border-radius:50%;overflow:hidden;border:2px solid var(--ac,#e9c46a);background:#0e0c1a;display:grid;place-items:center;font-size:1.8rem;color:var(--ac,#e9c46a)}\
#utr-cel .c-pic img{width:100%;height:100%;object-fit:cover;object-position:center 18%;transform:scale(1.5);transform-origin:50% 30%}\
#utr-cel .c-name{font-family:Georgia,serif;font-size:1.2rem;color:#fff3d1;line-height:1.2}\
#utr-cel .c-title{font-size:.85rem;color:var(--ac,#e9c46a)}\
#utr-cel .c-role{display:inline-block;margin-top:4px;font-size:.72rem;letter-spacing:.06em;text-transform:uppercase;color:var(--cd)}\
#utr-cel .c-lore{margin:0;line-height:1.6;font-size:.94rem}\
#utr-cel .c-conn{margin:0;line-height:1.6;font-size:.92rem;color:var(--cd);border-top:1px dashed var(--cl);padding-top:10px}\
#utr-cel .c-tag{display:inline-block;font-size:.7rem;letter-spacing:.08em;text-transform:uppercase;padding:2px 9px;border-radius:999px;border:1px solid rgba(127,180,255,.7);color:#9cc5ff;margin-right:6px}\
#utr-cel .c-btns{display:flex;flex-wrap:wrap;gap:8px}\
#utr-cel .c-btn{background:transparent;color:#fff3d1;border:1px solid rgba(233,196,106,.6);border-radius:999px;padding:8px 16px;font:inherit;font-size:.88rem;cursor:pointer}\
#utr-cel .c-btn:hover{background:rgba(233,196,106,.12)}\
#utr-cel .c-more{display:none;flex-direction:column;gap:14px}\
#utr-cel .c-card.open .c-more{display:flex}\
#utr-cel .c-more h4{margin:0 0 6px;font-size:.78rem;letter-spacing:.14em;text-transform:uppercase;color:var(--cg)}\
#utr-cel .c-mech{margin:0;padding:0;list-style:none;display:grid;gap:6px}\
#utr-cel .c-mech li{font-size:.9rem;line-height:1.5}\
#utr-cel .c-mech b{color:#fff3d1}\
#utr-cel .c-cards{display:flex;gap:12px;overflow-x:auto;padding-bottom:8px;scroll-snap-type:x proximity}\
#utr-cel .c-ct{flex:none;width:168px;scroll-snap-align:start;display:flex;flex-direction:column;gap:6px}\
#utr-cel .c-ct a{display:block;border-radius:10px;overflow:hidden;border:1px solid var(--cl);aspect-ratio:5/7;background:#0e0c1a}\
#utr-cel .c-ct img{width:100%;height:100%;object-fit:cover;display:block}\
#utr-cel .c-ct b{font-size:.84rem;color:#fff3d1;line-height:1.25}\
#utr-cel .c-ct small{font-size:.74rem;color:var(--cd);line-height:1.3}\
#utr-cel .c-ct p{margin:0;font-size:.78rem;line-height:1.45;color:var(--ci);opacity:.9}\
#utr-cel .c-ico{display:inline-block;min-width:1.35em;padding:0 .3em;border-radius:999px;background:rgba(233,196,106,.18);border:1px solid rgba(233,196,106,.5);font-size:.85em;text-align:center}\
#utr-cel .c-none{color:var(--cd);font-size:.9rem;margin:0}\
#utr-cel .c-load{padding:40px 0;color:var(--cd)}\
@media(max-width:520px){#utr-cel{padding:20px 12px 56px}#utr-cel .c-grid{grid-template-columns:1fr}#utr-cel .c-reck{flex-direction:column}#utr-cel .c-ct{width:150px}}';

var DATA = null, CHAMPS = {}, CARDS = null, CTEXT = {}, built = false, view = null, mount = null, tabBtn = null;

/* ---- cards ---- */
function textKey(c){ var m = String(c.cn || '').match(/^([A-Za-z]*)(\d+)/); if(!m) return ''; return c.se + '-' + m[1].toUpperCase() + m[2].padStart(m[1] ? 2 : 3, '0'); }
function fmt(s){
  return esc(s).replace(/\[(\d+)\]/g, '<span class="c-ico" title="Energy cost">$1</span>')
    .replace(/\[([A-Za-z]+)\]/g, '<span class="c-ico">$1</span>').replace(/\n/g, '<br>');
}
function tagList(c){ return String(c.tg || '').split(',').map(function(s){ return s.trim(); }).filter(Boolean); }
function cardsFor(entry){
  if(!CARDS || !entry.tags || !entry.tags.length) return [];
  var want = entry.tags.map(function(t){ return t.toLowerCase(); }), seen = {}, out = [];
  CARDS.forEach(function(c){
    if(/alternate art/i.test(c.ra || '')) return;
    var tg = tagList(c).map(function(t){ return t.toLowerCase(); });
    if(!want.some(function(w){ return tg.indexOf(w) > -1; })) return;
    var k = c.se + '|' + c.nm; if(seen[k]) return; seen[k] = 1; out.push(c);
  });
  var kindRank = {'Legend':0,'Champion Unit':1,'Signature Spell':2,'Signature Unit':2};
  out.sort(function(a, b){
    return SETS.indexOf(a.se.toLowerCase()) - SETS.indexOf(b.se.toLowerCase()) || ((kindRank[a.ty] == null ? 3 : kindRank[a.ty]) - (kindRank[b.ty] == null ? 3 : kindRank[b.ty])) || (parseInt(a.cn, 10) || 0) - (parseInt(b.cn, 10) || 0);
  });
  return out;
}
function cardTile(c){
  var t = CTEXT[textKey(c)], txt = t && t.text ? '<p>' + fmt(t.text) + '</p>' : '';
  var num = String(c.cn || '').replace(/[a-z*]+$/i, '');
  var img = c.img ? '<a href="' + esc(c.img) + '" target="_blank" rel="noopener" title="Open the card picture"><img src="' + esc(c.img) + '" alt="' + esc(c.nm) + '" loading="lazy"></a>' : '';
  return '<div class="c-ct">' + img + '<b>' + esc(c.nm) + '</b><small>' + esc(SET_NAME[c.se] || c.se) + ' · #' + esc(num) + ' · ' + esc(c.ty) + (c.ra ? ' · ' + esc(c.ra) : '') + '</small>' + txt + '</div>';
}

/* ---- entry card ---- */
function portrait(e, champ, cards){
  var src = champ && champ.img ? champ.img : (cards[0] && cards[0].img) || '';
  if(src) return '<img src="' + esc(src) + '" alt="" loading="lazy">';
  return '&#10022;';
}
function entryHtml(e){
  var champ = e.codexId ? CHAMPS[e.codexId] : null;
  var cards = cardsFor(e);
  var name = e.name || (champ && champ.name) || e.id;
  var title = e.title || (champ && champ.title) || '';
  var color = e.color || (champ && champ.accent) || '#e9c46a';
  var lore = e.lore || (champ && champ.lore) || '';
  var mech = champ && champ.mechanics && champ.mechanics.length ? '<div><h4>Riftbound mechanics</h4><ul class="c-mech">' + champ.mechanics.map(function(m){ return '<li><b>' + esc(m.name) + '.</b> ' + esc(m.desc) + '</li>'; }).join('') + '</ul></div>' : '';
  var cardsBlock = cards.length ? '<div><h4>Riftbound cards (' + cards.length + ')</h4><div class="c-cards">' + cards.map(cardTile).join('') + '</div></div>' : '';
  var tag = e.reckoning ? '<div><span class="c-tag">Legend in The Reckoning &middot; Apr 30, 2027</span></div>' : '';
  var hasMore = !!(mech || cardsBlock);
  var btns = '';
  if(hasMore) btns += '<button type="button" class="c-btn" data-more aria-expanded="false">Show cards &amp; mechanics</button>';
  if(champ) btns += '<button type="button" class="c-btn" data-lore="' + esc(champ.name) + '">Open full lore</button>';
  return '<article class="c-card" style="--ac:' + esc(color) + '" data-id="' + esc(e.id) + '">' +
    '<div class="c-head"><div class="c-pic">' + portrait(e, champ, cards) + '</div><div><div class="c-name">' + esc(name) + '</div>' +
    (title ? '<div class="c-title">' + esc(title) + '</div>' : '') + '<span class="c-role">' + esc(e.role || '') + '</span></div></div>' +
    tag + '<p class="c-lore">' + esc(lore) + '</p>' + (e.connection ? '<p class="c-conn">' + esc(e.connection) + '</p>' : '') +
    (btns ? '<div class="c-btns">' + btns + '</div>' : '') +
    (hasMore ? '<div class="c-more">' + mech + cardsBlock + '</div>' : '') + '</article>';
}

/* ---- page ---- */
function build(){
  var d = DATA, h = '<div class="c-eyebrow">Lore Codex</div><h2>Celestials</h2><p class="c-intro">' + esc(d.intro) + '</p>';
  if(d.reckoning) h += '<div class="c-reck"><div class="c-reck-star" aria-hidden="true">&#10022;</div><div><span class="c-badge">' + esc(d.reckoning.badge) + '</span><h3>' + esc(d.reckoning.title) + '</h3><p>' + esc(d.reckoning.text) + '</p></div></div>';
  h += '<div class="c-filters" role="group" aria-label="Show a group"><button type="button" class="c-chip on" data-g="all">All</button>' +
    d.groups.map(function(g){ return '<button type="button" class="c-chip" data-g="' + esc(g.id) + '">' + esc(g.name) + '</button>'; }).join('') + '</div>';
  d.groups.forEach(function(g){
    var list = d.entries.filter(function(e){ return e.group === g.id; });
    h += '<section class="c-group" data-g="' + esc(g.id) + '"><h3>' + esc(g.name) + '<small>' + esc(g.short) + '</small></h3><p class="c-blurb">' + esc(g.blurb) + '</p><div class="c-grid">' + list.map(entryHtml).join('') + '</div></section>';
  });
  mount.innerHTML = h;
}
function wire(){
  mount.addEventListener('click', function(ev){
    var t = ev.target.closest('button'); if(!t) return;
    if(t.classList.contains('c-chip')){
      mount.querySelectorAll('.c-chip').forEach(function(b){ b.classList.toggle('on', b === t); });
      mount.querySelectorAll('.c-group').forEach(function(s){ s.hidden = t.dataset.g !== 'all' && s.dataset.g !== t.dataset.g; });
    } else if(t.hasAttribute('data-more')){
      var card = t.closest('.c-card'), open = card.classList.toggle('open');
      t.setAttribute('aria-expanded', open); t.textContent = open ? 'Hide cards & mechanics' : 'Show cards & mechanics';
    } else if(t.hasAttribute('data-lore')){
      var lt = document.querySelector('#uc-codex .tab[data-tab="legends"]'); if(lt) lt.click();
      var s = document.getElementById('searchInput');
      if(s){ s.value = t.dataset.lore; s.dispatchEvent(new Event('input')); }
      var top = document.getElementById('codex'); if(top) top.scrollIntoView({block:'start'});
    }
  });
}
function load(){
  mount.innerHTML = '<p class="c-load">Loading the Celestials&hellip;</p>';
  var sets = SETS.map(function(s){ return jget(BASE + s + '.json').catch(function(){ return []; }); });
  return Promise.all([jget(BASE + 'codex/celestials/celestials.json'), jget(BASE + 'codex/champs.json').catch(function(){ return []; }), jget(BASE + 'cardtext.json').catch(function(){ return {}; })].concat(sets)).then(function(r){
    DATA = r[0]; (r[1] || []).forEach(function(c){ CHAMPS[c.id] = c; }); CTEXT = r[2] || {};
    CARDS = []; r.slice(3).forEach(function(rows){ if(Array.isArray(rows)) CARDS = CARDS.concat(rows); });
    build(); wire();
  }).catch(function(){ mount.innerHTML = '<p class="c-load">The Celestials could not be loaded right now. Please refresh in a moment.</p>'; built = false; });
}

/* ---- tab wiring ---- */
function show(viaClick){
  ['legendsView','cardsView','regionsView','creaturesView'].forEach(function(id){ var v = document.getElementById(id); if(v) v.hidden = true; });
  view.hidden = false;
  document.querySelectorAll('#uc-codex .tab').forEach(function(t){ var on = t === tabBtn; t.classList.toggle('active', on); t.setAttribute('aria-selected', on); });
  if(!built){ built = true; load(); }
  try{ history.replaceState(null, '', '#celestials'); }catch(e){}
}
function init(){
  var row = document.querySelector('#uc-codex .tab-row'), after = document.getElementById('regionsView');
  if(!row || !after) return false;
  if(row.querySelector('[data-tab="celestials"]')) return true;
  var st = document.createElement('style'); st.textContent = CSS; document.head.appendChild(st);
  tabBtn = document.createElement('button'); tabBtn.type = 'button'; tabBtn.className = 'tab'; tabBtn.setAttribute('role', 'tab'); tabBtn.setAttribute('aria-selected', 'false'); tabBtn.dataset.tab = 'celestials';
  tabBtn.innerHTML = 'Celestials' + (new Date() <= NEW_UNTIL ? ' <span class="new-pill">New</span>' : '') + ' <small>Aspects &middot; Ascended &middot; Cards</small>';
  var cre = row.querySelector('[data-tab="creatures"]'); if(cre) row.insertBefore(tabBtn, cre); else row.appendChild(tabBtn);
  view = document.createElement('div'); view.id = 'celestialsView'; view.hidden = true;
  mount = document.createElement('div'); mount.id = 'utr-cel'; view.appendChild(mount);
  var creV = document.getElementById('creaturesView'); if(creV) after.parentNode.insertBefore(view, creV); else after.parentNode.insertBefore(view, after.nextSibling);
  tabBtn.addEventListener('click', function(){ show(true); });
  /* the page's own tabs hide their views; this hides ours when one of them is clicked */
  row.querySelectorAll('.tab').forEach(function(t){ if(t !== tabBtn) t.addEventListener('click', function(){ view.hidden = true; }); });
  if(location.hash === '#celestials') show(false);
  return true;
}
if(!init()){
  /* the page may still be building: try again a few times, then give up quietly (other pages load quiz.js too) */
  var tries = 0, iv = setInterval(function(){ if(init() || ++tries > 20) clearInterval(iv); }, 250);
}
})();

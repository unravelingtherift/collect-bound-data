/* Holiday sale pop-up for every page of unravelingtherift.com.
   Loaded by one line in Squarespace: Settings > Advanced > Code Injection > Footer
     <script src="https://app.unravelingtherift.com/holiday-popup.js" defer></script>

   - Shows 5 seconds after a page opens, once per visit (moving to another page
     doesn't show it again in the same visit).
   - The homepage, tracker and membership page have their own pop-ups, so this
     one stays off those pages. All of them share "seen this visit", so nobody
     gets the same pop-up twice in one visit.
   - Counts "shown", "closed", "Join the Club" and "Go VIP" in the anonymous
     click counter, with the page it showed on (e.g. "pop/lore"). No user id,
     email, IP or cookie.
   - Turns itself off when the sale ends. */
(function () {
  var SALE_ENDS = Date.parse('2026-12-27T07:59:59Z');
  var DELAY = 5000;
  var SEEN_KEY = 'urtrHolidaySeen';
  var SKIP = ['/', '/collection-bound/tracker', '/membership-page', '/under-maintenance'];
  var SUPABASE_URL = 'https://jnxgkasdbzobwzyxiumg.supabase.co';
  var KEY = 'sb_publishable_cnsyWSOCpek5R1fjhf4o6Q_NP4rWyJI';

  if (window.__urtrHolidayPopup) return;            // pasted twice
  window.__urtrHolidayPopup = true;
  if (Date.now() >= SALE_ENDS) return;
  if (!/(^|\.)unravelingtherift\.com$/.test(location.hostname)) return;  // not in the Squarespace editor
  try { if (window.top !== window.self) return; } catch (e) { return; }
  var path = location.pathname.replace(/\/+$/, '').toLowerCase() || '/';
  if (SKIP.indexOf(path) !== -1) return;
  try { if (sessionStorage.getItem(SEEN_KEY)) return; } catch (e) {}

  var source = ('pop' + path).replace(/[^a-z0-9/_-]/g, '').slice(0, 60);
  function count(event) {
    try {
      fetch(SUPABASE_URL + '/rest/v1/click_events', {
        method: 'POST', keepalive: true,
        headers: { 'apikey': KEY, 'Authorization': 'Bearer ' + KEY, 'Content-Type': 'application/json', 'Prefer': 'return=minimal' },
        body: JSON.stringify({ event: event, source: source })
      }).catch(function () {});
    } catch (e) {}
  }

  var css = '' +
    '.urhp-ov{position:fixed;inset:0;z-index:2147483000;display:flex;align-items:center;justify-content:center;padding:16px;box-sizing:border-box;background:rgba(10,4,20,.62);backdrop-filter:blur(3px);animation:urhpFade .3s ease;font-family:inherit}' +
    '@keyframes urhpFade{from{opacity:0}to{opacity:1}}' +
    '.urhp-box{position:relative;overflow:hidden;width:100%;max-width:560px;max-height:calc(100vh - 32px);overflow-y:auto;box-sizing:border-box;border-radius:22px;padding:44px 24px 22px;text-align:center;color:#fff;' +
      'background:radial-gradient(120% 90% at 85% 0%,rgba(191,233,255,.28) 0%,transparent 55%),radial-gradient(90% 80% at 0% 100%,rgba(255,159,210,.25) 0%,transparent 60%),linear-gradient(160deg,#1d1046 0%,#3a1450 55%,#5b1a5c 100%);' +
      'border:1px solid rgba(191,233,255,.4);box-shadow:0 24px 60px rgba(0,0,0,.5),inset 0 0 60px rgba(191,233,255,.12);animation:urhpPop .35s cubic-bezier(.2,.9,.3,1.2)}' +
    '@keyframes urhpPop{from{transform:translateY(16px) scale(.96);opacity:0}to{transform:none;opacity:1}}' +
    '.urhp-box *{box-sizing:border-box}' +
    '.urhp-x{position:absolute;top:10px;right:12px;z-index:3;width:40px;height:40px;border-radius:50%;border:0;background:rgba(255,255,255,.12);color:#fff;font-size:24px;line-height:1;cursor:pointer}' +
    '.urhp-x:hover,.urhp-x:focus-visible{background:rgba(255,255,255,.25);outline:none}' +
    '.urhp-lights{position:absolute;top:0;left:0;right:0;height:30px;display:flex;justify-content:space-around;pointer-events:none;z-index:1}' +
    '.urhp-lights i{width:9px;height:9px;border-radius:50%;margin-top:9px;animation:urhpTw 2.4s ease-in-out infinite}' +
    '.urhp-lights i:nth-child(3n+2){margin-top:14px}.urhp-lights i:nth-child(3n){margin-top:5px}' +
    '@keyframes urhpTw{50%{opacity:.35}}' +
    '.urhp-in{position:relative;z-index:2}' +
    '.urhp-tag{display:inline-block;font-size:12px;font-weight:800;letter-spacing:1.3px;text-transform:uppercase;color:#1d1046;background:#bfe9ff;padding:5px 13px;border-radius:999px}' +
    '.urhp-title{font-size:clamp(26px,6vw,36px);font-weight:800;line-height:1.1;margin:12px 0 6px;color:#fff;text-shadow:0 0 18px rgba(191,233,255,.55)}' +
    '.urhp-title b{background:linear-gradient(180deg,#fff 10%,#bfe9ff 60%,#8fd3ff 100%);-webkit-background-clip:text;background-clip:text;color:transparent}' +
    '.urhp-sub{margin:0 auto 16px;max-width:430px;font-size:15px;line-height:1.45;color:rgba(255,255,255,.88)}' +
    '.urhp-deals{display:flex;gap:12px;justify-content:center;flex-wrap:wrap}' +
    '.urhp-deal{flex:1 1 200px;max-width:240px;padding:14px 12px;border-radius:16px;background:rgba(255,255,255,.08);border:1px solid rgba(255,255,255,.18)}' +
    '.urhp-vip{border-color:rgba(255,209,102,.6);background:rgba(255,209,102,.1)}' +
    '.urhp-name{font-weight:800;font-size:15px}' +
    '.urhp-price{font-size:30px;font-weight:800;margin:4px 0 10px}.urhp-price small{font-size:14px;font-weight:600;opacity:.8}' +
    '.urhp-was{font-size:16px;opacity:.6;text-decoration:line-through;margin-right:6px}' +
    '.urhp-btn{display:block;padding:11px 12px;border-radius:999px;font-weight:800;font-size:15px;text-decoration:none;color:#1d1046;background:#bfe9ff}' +
    '.urhp-vip .urhp-btn{background:#ffd166}' +
    '.urhp-btn:hover{filter:brightness(1.08)}' +
    '.urhp-count{margin-top:14px;font-size:14px;color:rgba(255,255,255,.85)}.urhp-count b{color:#bfe9ff}' +
    '.urhp-fine{margin:8px 0 0;font-size:12px;color:rgba(255,255,255,.6)}' +
    '@media (prefers-reduced-motion:reduce){.urhp-ov,.urhp-box,.urhp-lights i{animation:none}}';

  var lights = '', colors = ['#ffd166', '#ff9fd2', '#7ef0c8', '#bfe9ff'];
  for (var i = 0; i < 12; i++) {
    var c = colors[i % 4];
    lights += '<i style="background:' + c + ';box-shadow:0 0 8px ' + c + ';animation-delay:' + ((i % 5) * 0.45) + 's"></i>';
  }
  var join = '/collection-bound/tracker?from=site-popup';

  function show() {
    if (Date.now() >= SALE_ENDS) return;
    try { if (sessionStorage.getItem(SEEN_KEY)) return; sessionStorage.setItem(SEEN_KEY, String(Date.now())); } catch (e) {}
    var st = document.createElement('style');
    st.textContent = css;
    document.head.appendChild(st);
    var ov = document.createElement('div');
    ov.className = 'urhp-ov';
    ov.innerHTML =
      '<div class="urhp-box" role="dialog" aria-modal="true" aria-labelledby="urhpTitle">' +
        '<button class="urhp-x" type="button" aria-label="Close the holiday sale message">&times;</button>' +
        '<div class="urhp-lights" aria-hidden="true">' + lights + '</div>' +
        '<div class="urhp-in">' +
          '<span class="urhp-tag">\u2744 Holiday Rift Sale \u2744</span>' +
          '<h2 class="urhp-title" id="urhpTitle">We <b>froze</b> the prices.</h2>' +
          '<p class="urhp-sub">Join Collection-Bound before December 26 and your price stays frozen for as long as you\u2019re a member. No January thaw.</p>' +
          '<div class="urhp-deals">' +
            '<div class="urhp-deal"><div class="urhp-name">Collector Club</div><div class="urhp-price"><span class="urhp-was">$5</span>$3<small>/mo</small></div><a class="urhp-btn" data-ev="popup_club" href="' + join + '#join-club">Join the Club</a></div>' +
            '<div class="urhp-deal urhp-vip"><div class="urhp-name">\uD83D\uDC51 VIP Collector</div><div class="urhp-price"><span class="urhp-was">$12</span>$10<small>/mo</small></div><a class="urhp-btn" data-ev="popup_vip" href="' + join + '#join-vip">Go VIP</a></div>' +
          '</div>' +
          '<div class="urhp-count">Prices thaw in <b class="d"></b> days <b class="h"></b> hrs <b class="m"></b> min</div>' +
          '<p class="urhp-fine">Monthly memberships only. Sale ends Dec 26 at 11:59 PM Pacific.</p>' +
        '</div>' +
      '</div>';
    document.body.appendChild(ov);
    count('popup_shown');

    function tick() {
      var left = Math.max(0, SALE_ENDS - Date.now());
      ov.querySelector('.d').textContent = Math.floor(left / 864e5);
      ov.querySelector('.h').textContent = Math.floor(left / 36e5) % 24;
      ov.querySelector('.m').textContent = Math.floor(left / 6e4) % 60;
    }
    tick();
    var timer = setInterval(tick, 30000);
    var prevOverflow = document.documentElement.style.overflow;
    document.documentElement.style.overflow = 'hidden';
    var opener = document.activeElement;
    function close() {
      clearInterval(timer);
      document.removeEventListener('keydown', esc);
      document.documentElement.style.overflow = prevOverflow;
      if (ov.parentNode) ov.parentNode.removeChild(ov);
      if (opener && opener.focus) { try { opener.focus(); } catch (e) {} }
    }
    function esc(e) { if (e.key === 'Escape') { count('popup_close'); close(); } }
    document.addEventListener('keydown', esc);
    ov.addEventListener('click', function (e) { if (e.target === ov) { count('popup_close'); close(); } });
    var x = ov.querySelector('.urhp-x');
    x.addEventListener('click', function () { count('popup_close'); close(); });
    var btns = ov.querySelectorAll('.urhp-btn');
    for (var b = 0; b < btns.length; b++) {
      btns[b].addEventListener('click', function () { count(this.getAttribute('data-ev')); });
    }
    try { x.focus(); } catch (e) {}
  }

  // Count only time the page is actually on screen.
  var shownFor = 0;
  var wait = setInterval(function () {
    if (document.hidden) return;
    shownFor += 500;
    if (shownFor < DELAY) return;
    clearInterval(wait);
    if (document.body) show();
  }, 500);
})();

/* Keeps returning visitors on the newest code.
   jsDelivr tells browsers to keep a file for 7 days, so after a merge a phone could run last
   week's tracker. This asks for the current copy of each of our code files on the page (a tiny
   "has it changed?" check when nothing is new). If one changed, the saved copy is replaced and
   the page reloads once, or shows a Refresh bar if the visitor has already started using it. */
(function () {
  if (window.__cbKeepFresh || !window.fetch) return;
  window.__cbKeepFresh = true;
  var touched = false, KEY = 'cbFreshReload';
  ['pointerdown', 'keydown', 'wheel', 'touchmove'].forEach(function (e) { window.addEventListener(e, function () { touched = true; }, { passive: true, once: true }); });
  function text(url, mode) { return fetch(url, { cache: mode, credentials: 'omit' }).then(function (r) { if (!r.ok) throw new Error(r.status); return r.text(); }); }
  function bar() {
    if (document.getElementById('cbFreshBar')) return;
    var b = document.createElement('div'); b.id = 'cbFreshBar'; b.setAttribute('role', 'status');
    b.style.cssText = 'position:fixed;left:50%;bottom:16px;transform:translateX(-50%);z-index:2147483000;display:flex;gap:12px;align-items:center;max-width:92vw;padding:10px 14px;border-radius:12px;background:#1b0d2e;color:#f3f0ff;border:1px solid #ffc94d;font:15px/1.4 Arial,sans-serif;box-shadow:0 6px 24px rgba(0,0,0,.5)';
    b.innerHTML = '<span>This page has been updated.</span><button type="button" style="background:#ffc94d;color:#1b0d2e;border:0;border-radius:8px;padding:8px 14px;font:bold 15px Arial,sans-serif;cursor:pointer">Refresh</button>';
    b.querySelector('button').onclick = function () { location.reload(); };
    document.body.appendChild(b);
  }
  function check() {
    var urls = [];
    document.querySelectorAll('script[src*="/collect-bound-data@main/"],link[rel="stylesheet"][href*="/collect-bound-data@main/"]').forEach(function (el) {
      var u = el.src || el.href; if (urls.indexOf(u) < 0) urls.push(u);
    });
    Promise.all(urls.map(function (u) {
      return text(u, 'force-cache').then(function (had) { return text(u, 'no-cache').then(function (now) { return now !== had && !(/CB-LOADER/.test(now) && /CB-LOADER/.test(had)); }); }).catch(function () { return false; });
    })).then(function (changed) {
      if (changed.indexOf(true) < 0) return;
      // Never reload during a sign-in, password reset or checkout return.
      if (/access_token|refresh_token|type=recovery|[?&]code=|error_description/.test(location.href)) return;
      var last = 0; try { last = +sessionStorage.getItem(KEY) || 0; } catch (e) { touched = true; }
      if (touched || Date.now() - last < 10 * 60 * 1000) { bar(); return; }
      try { sessionStorage.setItem(KEY, String(Date.now())); } catch (e) { bar(); return; }
      location.reload();
    });
  }
  if (document.readyState === 'complete') setTimeout(check, 300); else window.addEventListener('load', function () { setTimeout(check, 300); });
})();

/* Support pop-up for unravelingtherift.com (Collection-Bound memberships + Patreon).
   The file keeps its old name (it was the holiday sale pop-up) so the line already in
   Squarespace keeps working: Settings > Advanced > Code Injection > Footer
     <script src="https://app.unravelingtherift.com/holiday-popup.js" defer></script>

   - Shows on the pages listed in PAGES (Starter Handbook, Lore Codex, Music), after 5 seconds of the page
     actually being on screen. On the Lore pages it waits while a quiz or region scroll is open.
   - On the Play Simulator it never interrupts a game: it shows a moment after the first game of the
     visit ends.
   - Every visit: once on each listed page per visit (so reloading the same page in the same visit
     doesn't repeat it, but the next visit shows it again).
   - Never on review/preview copies of pages (window.UTRQ_NOMEMBER, or "preview"/"review" in
     the address), in the Squarespace editor, or inside another page.
   - Counts "shown", "closed", "memberships" and "Patreon" in the anonymous click counter,
     with the page it showed on (e.g. "pop/starter-handbook"). No user id, email, IP or cookie.
   To add another page, add its address and opening line to PAGES. */
(function () {
  var DELAY = 5000;
  var SEEN_KEY = 'urtrSupportPopSeen:';       // + page: shown on this page during this visit
  var PAGES = {
    '/starter-handbook': 'Enjoying the Starter Handbook?',
    '/lore': 'Enjoying the lore?',
    '/lore-codex-music': 'Enjoying the music of Runeterra?',
    '/riftbound-play-tutorial-simulator': 'Enjoying the Play Simulator?'
  };
  var AFTER_GAME = { '/riftbound-play-tutorial-simulator': 1 };  // these wait for a finished game instead of 5 seconds
  var MEMBERSHIP = '/membership-page?from=site-popup';
  var PATREON = 'https://www.patreon.com/c/UnravelingtheRift';
  var IMG = 'https://app.unravelingtherift.com/popup/';
  var SUPABASE_URL = 'https://jnxgkasdbzobwzyxiumg.supabase.co';
  var KEY = 'sb_publishable_cnsyWSOCpek5R1fjhf4o6Q_NP4rWyJI';

  if (window.__urtrSupportPopup) return;      // pasted twice
  window.__urtrSupportPopup = true;
  if (!/(^|\.)unravelingtherift\.com$/.test(location.hostname)) return;
  try { if (window.top !== window.self) return; } catch (e) { return; }
  if (window.UTRQ_NOMEMBER) return;
  if (/preview|review/i.test(location.pathname)) return;
  var path = location.pathname.replace(/\/+$/, '').toLowerCase() || '/';
  var opener = PAGES[path];
  if (!opener) return;
  try { if (sessionStorage.getItem(SEEN_KEY + path)) return; } catch (e) {}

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
    '.ursp-ov{position:fixed;inset:0;z-index:2147483000;display:flex;align-items:center;justify-content:center;padding:16px;box-sizing:border-box;background:rgba(8,6,16,.62);backdrop-filter:blur(3px);animation:urspFade .3s ease}' +
    '@keyframes urspFade{from{opacity:0}to{opacity:1}}' +
    '.ursp-box{position:relative;width:100%;max-width:500px;max-height:calc(100vh - 32px);overflow-y:auto;box-sizing:border-box;border-radius:20px;padding:0 0 24px;text-align:center;color:#ece6f5;font-family:Georgia,"Times New Roman",serif;' +
      'background:radial-gradient(120% 90% at 50% 0%,rgba(227,193,126,.16) 0%,transparent 55%),linear-gradient(165deg,#241f2b 0%,#16131b 100%);' +
      'border:1px solid rgba(227,193,126,.55);box-shadow:0 24px 60px rgba(0,0,0,.6),inset 0 0 50px rgba(227,193,126,.07);animation:urspPop .35s cubic-bezier(.2,.9,.3,1.2)}' +
    '@keyframes urspPop{from{transform:translateY(16px) scale(.96);opacity:0}to{transform:none;opacity:1}}' +
    '.ursp-box *{box-sizing:border-box}' +
    '.ursp-hero{display:block;width:100%;aspect-ratio:3/2;max-height:250px;object-fit:cover;object-position:50% 40%;border-bottom:1px solid rgba(227,193,126,.45);margin-bottom:-14px}' +
    '.ursp-body{padding:0 26px}' +
    '.ursp-coffeerow{display:flex;align-items:center;gap:14px;max-width:400px;margin:18px auto 0;text-align:left;padding:12px 14px;border-radius:16px;border:1px solid rgba(227,193,126,.35);background:rgba(227,193,126,.06)}' +
    '.ursp-coffeerow img{width:72px;height:72px;border-radius:50%;flex:none;box-shadow:0 4px 14px rgba(0,0,0,.45)}' +
    '.ursp-coffeerow .ursp-or{margin:0 0 8px;text-align:left}' +
    '.ursp-x{position:absolute;z-index:2;top:10px;right:12px;width:40px;height:40px;border-radius:50%;border:0;background:rgba(10,8,16,.55);color:#fff;font-size:24px;line-height:1;cursor:pointer}' +
    '.ursp-x:hover,.ursp-x:focus-visible{background:rgba(255,255,255,.22);outline:none}' +
    '.ursp-tag{display:inline-block;font:700 11px/1 ui-monospace,Menlo,monospace;letter-spacing:1.5px;text-transform:uppercase;color:#1a1406;background:linear-gradient(135deg,#f7dc82,#e0a93f);padding:6px 12px;border-radius:999px}' +
    '.ursp-title{font-size:clamp(24px,5.5vw,31px);line-height:1.15;margin:14px 0 8px;color:#f7dc82;font-weight:700}' +
    '.ursp-sub{margin:0 auto 18px;max-width:410px;font:15px/1.5 system-ui,-apple-system,Segoe UI,sans-serif;color:rgba(236,230,245,.88)}' +
    '.ursp-btn{display:block;margin:0 auto 10px;max-width:330px;padding:13px 16px;border-radius:999px;font:800 15px/1.2 system-ui,-apple-system,Segoe UI,sans-serif;text-decoration:none;color:#1a1406;background:linear-gradient(180deg,#fff0b8 0%,#f7dc82 55%,#e0a93f 100%)}' +
    '.ursp-btn:hover{filter:brightness(1.06)}' +
    '.ursp-or{margin:16px auto 8px;max-width:410px;font:14px/1.5 system-ui,-apple-system,Segoe UI,sans-serif;color:rgba(236,230,245,.8)}' +
    '.ursp-coffee{display:inline-block;padding:10px 16px;border-radius:999px;font:700 14px/1.2 system-ui,-apple-system,Segoe UI,sans-serif;text-decoration:none;color:#f7dc82;border:1px solid rgba(227,193,126,.6);background:rgba(227,193,126,.08)}' +
    '.ursp-coffee:hover{background:rgba(227,193,126,.18)}' +
    '@media (prefers-reduced-motion:reduce){.ursp-ov,.ursp-box{animation:none}}';

  function show() {
    try {
      if (sessionStorage.getItem(SEEN_KEY + path)) return;
      sessionStorage.setItem(SEEN_KEY + path, '1');
    } catch (e) {}
    var st = document.createElement('style');
    st.textContent = css;
    document.head.appendChild(st);
    var ov = document.createElement('div');
    ov.className = 'ursp-ov';
    ov.innerHTML =
      '<div class="ursp-box" role="dialog" aria-modal="true" aria-labelledby="urspTitle">' +
        '<button class="ursp-x" type="button" aria-label="Close">&times;</button>' +
        '<img class="ursp-hero" src="' + IMG + 'poro-scholar.webp" alt="">' +
        '<div class="ursp-body">' +
        '<span class="ursp-tag" style="position:relative">Unraveling the Rift</span>' +
        '<h2 class="ursp-title" id="urspTitle">' + opener + '</h2>' +
        '<p class="ursp-sub">Keep your whole collection in one place with Collection-Bound: every card, promo and product, in four languages. Memberships unlock the full tracker and help keep this site growing.</p>' +
        '<a class="ursp-btn" data-ev="popup_membership" href="' + MEMBERSHIP + '">See memberships</a>' +
        '<div class="ursp-coffeerow"><img src="' + IMG + 'poro-coffee.webp" alt=""><div>' +
          '<p class="ursp-or">Enjoying the content? Buying us a coffee on Patreon is always appreciated.</p>' +
          '<a class="ursp-coffee" data-ev="popup_patreon" href="' + PATREON + '" target="_blank" rel="noopener">\u2615 Buy us a coffee</a>' +
        '</div></div>' +
        '</div>' +
      '</div>';
    document.body.appendChild(ov);
    count('popup_shown');

    var prevOverflow = document.documentElement.style.overflow;
    document.documentElement.style.overflow = 'hidden';
    var focusBack = document.activeElement;
    function close() {
      document.removeEventListener('keydown', esc);
      document.documentElement.style.overflow = prevOverflow;
      if (ov.parentNode) ov.parentNode.removeChild(ov);
      if (focusBack && focusBack.focus) { try { focusBack.focus(); } catch (e) {} }
    }
    function esc(e) { if (e.key === 'Escape') { count('popup_close'); close(); } }
    document.addEventListener('keydown', esc);
    ov.addEventListener('click', function (e) { if (e.target === ov) { count('popup_close'); close(); } });
    var x = ov.querySelector('.ursp-x');
    x.addEventListener('click', function () { count('popup_close'); close(); });
    var links = ov.querySelectorAll('[data-ev]');
    for (var i = 0; i < links.length; i++) {
      links[i].addEventListener('click', function () { count(this.getAttribute('data-ev')); close(); });
    }
    try { x.focus(); } catch (e) {}
  }

  // Play Simulator: wait until a game finishes (the simulator sends "rb:gameend"), then give the
  // player a moment to see the result before showing.
  if (AFTER_GAME[path]) {
    window.addEventListener('rb:gameend', function () { setTimeout(function () { if (document.body) show(); }, 2500); });
    return;
  }

  // Count only time the page is actually on screen.
  var shownFor = 0;
  var wait = setInterval(function () {
    if (document.hidden) return;
    if (document.querySelector('.utrq-ov.utrq-on, .utrr-tip.utrr-show')) return;  // never interrupt a Lore quiz or region scroll
    shownFor += 500;
    if (shownFor < DELAY) return;
    clearInterval(wait);
    if (document.body) show();
  }, 500);
})();

/* Collection-Bound app: top bar for moving between sections.
 *
 * Tracker (index.html), Handbook (handbook.html), Play Simulator (simulator.html),
 * Game Table (game-table.html), Lore Codex (lore.html) and Membership (membership.html).
 *
 * Height is exposed as --cb-appbar-h so pages can leave room for it.
 */
(function () {
    var ITEMS = [
    { label: 'Tracker',   href: '/',               page: 'tracker'  },
    { label: 'Handbook',  href: '/handbook.html',  page: 'handbook' },
    { label: 'Lore',      href: '/lore.html',      page: 'lore' },
    { label: 'Simulator', href: '/simulator.html', page: 'simulator' },
    { label: 'Game Table', href: '/game-table.html', page: 'table' },
    { label: 'Membership', href: '/membership.html', page: 'membership' }
  ];

  var current = /handbook/.test(location.pathname) ? 'handbook'
    : /simulator/.test(location.pathname) ? 'simulator'
    : /game-table/.test(location.pathname) ? 'table'
    : /lore/.test(location.pathname) ? 'lore'
    : /membership/.test(location.pathname) ? 'membership'
    : 'tracker';

  var css = document.createElement('style');
  css.textContent =
    ':root{--cb-appbar-h:calc(46px + env(safe-area-inset-top));}' +
    'body{padding-top:var(--cb-appbar-h) !important;}' +
    '#cb-appbar{position:fixed;top:0;left:0;right:0;z-index:90;height:var(--cb-appbar-h);' +
      'padding:env(safe-area-inset-top) env(safe-area-inset-right) 0 env(safe-area-inset-left);box-sizing:border-box;' +
      'display:flex;align-items:stretch;background:rgba(10,13,24,.96);border-bottom:1px solid rgba(212,175,95,.35);' +
      'backdrop-filter:blur(6px);-webkit-backdrop-filter:blur(6px);font-family:Cinzel,Georgia,serif;}' +
    /* Even gaps between labels: every tab gets an auto margin on its left, the last one on its right too.
       Auto margins drop to 0 if the bar ever gets too tight, and it can then scroll sideways. */
    '#cb-appbar{overflow-x:auto;scrollbar-width:none;}#cb-appbar::-webkit-scrollbar{display:none;}' +
    '#cb-appbar a{flex:0 0 auto;margin-left:auto;padding:0 4px;white-space:nowrap;display:flex;align-items:center;justify-content:center;gap:3px;text-decoration:none;' +
      'color:#bdb6a4;font-size:13px;font-weight:700;letter-spacing:.04em;border-bottom:2px solid transparent;}' +
    '#cb-appbar a:last-child{margin-right:auto;}' +
    '#cb-appbar a.on{color:#f0cd72;border-bottom-color:#f0cd72;}' +
    '#cb-appbar a .ext{font-size:10px;opacity:.7;}' +
    /* Six tabs: on phones, two-word labels (Game Table) stack on two lines so every
       label keeps a readable size and still fits. */
    '@media (max-width:480px){#cb-appbar a{font-size:11.5px;letter-spacing:0;padding:0 2px;width:min-content;' +
      'white-space:normal;text-align:center;line-height:1.1;}}';
  document.head.appendChild(css);

  function build() {
    if (document.getElementById('cb-appbar')) return;
    var bar = document.createElement('nav');
    bar.id = 'cb-appbar';
    bar.setAttribute('aria-label', 'Sections');
    ITEMS.forEach(function (it) {
      var a = document.createElement('a');
      a.href = it.href;
      a.textContent = it.label;
      if (it.external) {
        a.target = '_blank';
        a.rel = 'noopener';
        var e = document.createElement('span');
        e.className = 'ext';
        e.textContent = '↗';
        a.appendChild(e);
      }
      if (it.page === current) { a.className = 'on'; a.setAttribute('aria-current', 'page'); }
      bar.appendChild(a);
    });
    document.body.insertBefore(bar, document.body.firstChild);
  }

  /* Chrome's "Desktop site" setting makes the installed app draw at desktop width
     (about 980px) and shrink everything. A web app can't switch that off, so spot it
     and tell the person how to fix it. Phone screens report their real width in
     screen.width even when the page itself is drawn wide. */
  function desktopModeOnPhone() {
    var touch = (navigator.maxTouchPoints || 0) > 0;
    var sw = Math.min(screen.width, screen.height);
    return touch && sw < 820 && window.innerWidth > sw * 1.5;
  }

  function hint() {
    if (!desktopModeOnPhone() || document.getElementById('cb-desktop-hint')) return;
    try { if (sessionStorage.getItem('cbDesktopHintClosed')) return; } catch (_) {}
    var z = Math.max(1, window.innerWidth / Math.min(screen.width, screen.height));
    var box = document.createElement('div');
    box.id = 'cb-desktop-hint';
    box.setAttribute('role', 'alert');
    box.style.cssText = 'position:fixed;left:0;right:0;bottom:0;z-index:2147483000;zoom:' + z.toFixed(2) + ';' +
      'background:#0e111e;border-top:2px solid #d4af5f;color:#e9e2cf;font:15px/1.45 Georgia,serif;' +
      'padding:14px 16px calc(14px + env(safe-area-inset-bottom));box-shadow:0 -6px 20px rgba(0,0,0,.5);';
    box.innerHTML =
      '<div style="font:700 15px Cinzel,Georgia,serif;color:#f0cd72;margin-bottom:6px">Everything tiny?</div>' +
      'Chrome\'s <b>Desktop site</b> setting is on, and it shrinks the app too. To fix it, open <b>Chrome</b> &rarr; &#8942; &rarr; ' +
      '<b>Settings</b> &rarr; <b>Site settings</b> &rarr; <b>Desktop site</b> and turn it off. Then close and reopen Collection-Bound.' +
      '<div style="text-align:right;margin-top:10px"><button type="button" style="background:#d4af5f;color:#0e111e;' +
      'border:0;border-radius:6px;padding:9px 18px;font:700 14px Georgia,serif">Got it</button></div>';
    box.querySelector('button').onclick = function () {
      box.remove();
      try { sessionStorage.setItem('cbDesktopHintClosed', '1'); } catch (_) {}
    };
    document.body.appendChild(box);
  }

  /* Footer on every page: the website's Privacy Policy and Terms of Service,
     opened in the phone's browser. */
  function footer() {
    if (document.getElementById('cb-app-footer') || /site\.html/.test(location.pathname)) return;
    var SITE = 'https://www.unravelingtherift.com';
    var f = document.createElement('footer');
    f.id = 'cb-app-footer';
    f.style.cssText = 'position:relative;z-index:5;text-align:center;padding:22px 16px calc(22px + env(safe-area-inset-bottom));' +
      'font:14px Georgia,serif;color:#8f8a7d;background:rgba(10,13,24,.9);border-top:1px solid rgba(212,175,95,.25);';
    var a1 = '<a href="' + SITE + '/privacy-policy" target="_blank" rel="noopener" style="color:#d4af5f;text-decoration:none">Privacy Policy</a>';
    var a2 = '<a href="' + SITE + '/terms-service" target="_blank" rel="noopener" style="color:#d4af5f;text-decoration:none">Terms of Service</a>';
    /* Contact bubble: mailto opens whichever email app the person picks. */
    var MAIL = 'customerservice@unravelingtherift.com';
    var bubble = '<a href="mailto:' + MAIL + '?subject=' + encodeURIComponent('Collection-Bound app') + '" ' +
      'style="display:inline-flex;align-items:center;gap:12px;max-width:100%;box-sizing:border-box;margin:0 auto 20px;' +
      'padding:14px 20px;border-radius:999px;text-decoration:none;text-align:left;' +
      'background:linear-gradient(135deg,#2a1f45,#3b2a12);border:2px solid #f0cd72;' +
      'box-shadow:0 0 0 4px rgba(240,205,114,.12),0 6px 22px rgba(240,205,114,.28);">' +
      '<span aria-hidden="true" style="flex:0 0 auto;width:38px;height:38px;border-radius:50%;background:#f0cd72;color:#1b0d2e;' +
      'display:flex;align-items:center;justify-content:center;font-size:20px;">&#9993;</span>' +
      '<span style="min-width:0"><span style="display:block;font:700 15px Cinzel,Georgia,serif;color:#f0cd72;letter-spacing:.03em">Having problems? Contact us</span>' +
      '<span style="display:block;font:13px Georgia,serif;color:#e9e2cf;word-break:break-all">' + MAIL + '</span></span></a>';
    f.innerHTML = bubble + '<div>' + a1 + '<span style="margin:0 10px">&middot;</span>' + a2 + '</div>';
    document.body.appendChild(f);
  }

  function start() { build(); hint(); footer(); }
  if (document.body) start();
  else document.addEventListener('DOMContentLoaded', start);
})();

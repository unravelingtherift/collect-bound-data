/* CB-LOADER: starts the newest Collection-Bound tracker.
   In the PUBLIC repo this small file sits at tracker-app/tracker-preview.js on main (the address the website's
   page already uses). It asks which version is current (version.txt, at most about 5 minutes old) and
   loads the real tracker from that exact version. Exact versions never go stale, so updates no longer
   wait for jsDelivr to clear its saved copy. Written by the "Sync public repo" job from
   tools/site_loader.js; edit it there. The tracker itself is edited in tracker-app/ as always. */
(function () {
  var REPO = 'unravelingtherift/collect-bound-data', FILE = 'tracker-preview.js', BUILT = '49366f404138425ef71312cec879aa5d023e22d6', KEY = 'cbSiteVersion';
  var OK = /^[0-9a-f]{40}$/, started = false;
  function start(sha) {
    if (started) return; started = true;
    var base = 'https://cdn.jsdelivr.net/gh/' + REPO + '@' + sha + '/tracker-app/';
    var old = document.querySelector('link[rel="stylesheet"][href*="/tracker-app/tracker.css"]');
    if (old && old.href.indexOf(sha) < 0) {          // same styles version as the tracker, swapped without a flash
      var l = document.createElement('link'); l.rel = 'stylesheet'; l.href = base + 'tracker.css';
      l.onload = function () { old.remove(); }; old.parentNode.insertBefore(l, old.nextSibling);
    }
    var s = document.createElement('script'); s.src = base + FILE;
    s.onerror = function () {                        // that version couldn't load: use the one this file was built with
      if (sha === BUILT) return;
      var b = document.createElement('script'); b.src = s.src.replace(sha, BUILT); document.body.appendChild(b);
    };
    document.body.appendChild(s);
  }
  function saved() { try { var v = localStorage.getItem(KEY); return OK.test(v) ? v : BUILT; } catch (e) { return BUILT; } }
  function go() {
    var timer = setTimeout(function () { start(saved()); }, 4000);
    fetch('https://raw.githubusercontent.com/' + REPO + '/main/version.txt', { cache: 'no-cache' })
      .then(function (r) { if (!r.ok) throw new Error(r.status); return r.text(); })
      .then(function (t) { t = t.trim(); if (!OK.test(t)) throw new Error('version'); try { localStorage.setItem(KEY, t); } catch (e) {} return t; })
      .catch(saved)
      .then(function (sha) { clearTimeout(timer); start(sha); });
  }
  if (document.body && document.readyState !== 'loading') go(); else document.addEventListener('DOMContentLoaded', go);
})();

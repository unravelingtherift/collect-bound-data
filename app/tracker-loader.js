/* Starts the newest Collection-Bound tracker on the website.
   The tracker page in Squarespace loads this file from our own address, so nothing depends on
   jsDelivr refreshing a saved copy. It asks the database which version is newest and loads exactly
   that version. The tracker is edited in tracker-app/ as always; this file rarely changes.
   Squarespace: Tracker page > Settings > Advanced > Code Injection
     <script src="https://app.unravelingtherift.com/tracker-loader.js"></script>
   Same steps as tools/site_loader.js. BUILT is only the last resort when nothing else answers. */
(function () {
  var REPO = 'unravelingtherift/collect-bound-data', FILE = 'tracker.js', BUILT = '7e6b1e8c46e3ccc8f8493bd2e34a8aaaec871abd', KEY = 'cbSiteVersion';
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
  function newest() {
    var good = function (t) { t = String(t || '').trim(); if (!OK.test(t)) throw new Error('version'); return t; };
    return fetch('https://jnxgkasdbzobwzyxiumg.supabase.co/rest/v1/site_version?select=sha', { cache: 'no-store', headers: { apikey: 'sb_publishable_cnsyWSOCpek5R1fjhf4o6Q_NP4rWyJI' } })
      .then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
      .then(function (d) { return good(d[0] && d[0].sha); })
      .catch(function () {
        return fetch('https://raw.githubusercontent.com/' + REPO + '/main/version.txt', { cache: 'no-cache' })
          .then(function (r) { if (!r.ok) throw new Error(r.status); return r.text(); }).then(good);
      });
  }
  function go() {
    var timer = setTimeout(function () { start(saved()); }, 4000);
    newest()
      .then(function (t) { try { localStorage.setItem(KEY, t); } catch (e) {} return t; })
      .catch(saved)
      .then(function (sha) { clearTimeout(timer); start(sha); });
  }
  if (document.body && document.readyState !== 'loading') go(); else document.addEventListener('DOMContentLoaded', go);
})();

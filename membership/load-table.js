/* Unraveling the Rift: puts the membership pricing table (membership/membership-table.html)
   into the Membership page's Code Block. The Code Block only holds membership/squarespace-loader.html,
   so table changes happen here in GitHub and never need pasting into Squarespace. */
(function () {
  var slot = document.getElementById('utr-membership-slot');
  if (!slot || slot.dataset.loaded) return;
  slot.dataset.loaded = '1';
  var URL = 'https://cdn.jsdelivr.net/gh/unravelingtherift/collect-bound-data@main/membership/membership-table.html';
  fetch(URL, { cache: 'no-cache' })
    .then(function (r) { if (!r.ok) throw new Error(r.status); return r.text(); })
    .then(function (html) {
      if (html.indexOf('id="utr-membership-table"') === -1) throw new Error('not the table');
      slot.innerHTML = html;
      slot.style.minHeight = '';
    })
    .catch(function () {
      slot.style.minHeight = '';
      slot.innerHTML = '<p style="text-align:center;color:#fff;padding:24px">The membership table didn\'t load. ' +
        '<a href="/collection-bound/tracker#join" style="color:#ffd166">See the memberships on the tracker &rarr;</a></p>';
    });
})();

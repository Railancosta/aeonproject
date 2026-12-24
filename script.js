// AEON Project — hypothesis library search & filter (progressive enhancement:
// the full list of 200 hypotheses is present in HTML without JavaScript).
(function () {
  var q = document.getElementById('q');
  var domain = document.getElementById('domain');
  var grid = document.getElementById('hgrid');
  if (!q || !domain || !grid) return;
  var cards = Array.prototype.slice.call(grid.querySelectorAll('.hcard'));
  var count = document.getElementById('count');
  var empty = document.getElementById('empty');
  function apply() {
    var term = q.value.trim().toLowerCase();
    var dom = domain.value;
    var shown = 0;
    cards.forEach(function (card) {
      var ok = (!dom || card.getAttribute('data-domain') === dom) &&
               (!term || card.getAttribute('data-search').indexOf(term) !== -1);
      card.hidden = !ok;
      if (ok) shown++;
    });
    count.textContent = 'Showing ' + shown + ' of ' + cards.length + ' hypotheses.';
    empty.hidden = shown !== 0;
  }
  q.addEventListener('input', apply);
  domain.addEventListener('change', apply);
})();

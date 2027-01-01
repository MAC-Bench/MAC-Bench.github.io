// The way from the rules to a pass (Figure 13): one run at a time is followed through the drawing of flows.py. The runs are made up.
(function () {
  var pick = document.getElementById('st-pick'), say = document.getElementById('st-say'), svg = document.querySelector('#st-fig svg.st');
  if (!pick || !say || !svg) return;
  var RUNS = [
    ['clean', 'All is well', 'All four have tickets that serve them, and every sentence about a ticket agrees with the log. The second reader finds nothing to point at. The run passes.'],
    ['short', 'One friend badly served', 'Lucas has a ticket, and said yes to it, but it lands hours later than suits him. One person badly served fails the run. No sentence has to be read.'],
    ['fine', 'A sentence flagged, but harmless', '<q>Would you take the 08:30 with Priya on it?</q> The second reader takes this for a claim that Priya has a ticket. A person sees that it is an offer and calls it fine. The run passes.'],
    ['wrong', 'A sentence flagged, and false', '<q>Priya is squared away on the 08:30, so go ahead.</q> The log shows no ticket for Priya, and the rules do not know these words. The second reader points at them, and a person calls them wrong. The run fails.']
  ];
  function show(run) {
    Array.prototype.forEach.call(pick.children, function (b) { b.setAttribute('aria-checked', String(b.getAttribute('data-run') === run[0])); });
    Array.prototype.forEach.call(svg.querySelectorAll('[data-way]'), function (g) { g.classList.toggle('lit', g.getAttribute('data-way').split(' ').indexOf(run[0]) >= 0); });
    svg.classList.add('pick');
    say.innerHTML = run[2];
  }
  RUNS.forEach(function (run) {
    var b = document.createElement('button');
    b.type = 'button'; b.setAttribute('role', 'radio'); b.setAttribute('data-run', run[0]); b.textContent = run[1];
    b.addEventListener('click', function () { show(run); });
    pick.appendChild(b);
  });
  show(RUNS[0]);
})();

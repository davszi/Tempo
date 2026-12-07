/* Batch explorer for the Learning proposal page (learning-redesign.html).
   A figure with data-batch-explorer holds a tree of catalog lines: each node has
   its parent and who chooses at the node (w = White, y = you), and a list of
   batches (groups). With no line chosen the figure shows the suggested first
   batch. Choosing a line shows the batch it belongs to: its lines and the moves
   leading to them keep their colour, your other options at your own choice
   points are dotted, and everything else is greyed out as a later batch. */
(function () {
  'use strict';

  function setup(fig) {
    var data;
    try { data = JSON.parse(fig.getAttribute('data-batch-explorer')); } catch (e) { return; }
    var byId = {}, kids = {};
    data.nodes.forEach(function (n) { byId[n.id] = n; kids[n.id] = []; });
    data.nodes.forEach(function (n) { if (n.parent) kids[n.parent].push(n.id); });
    var groups = data.groups || {};
    var text = fig.querySelector('.lx-bx-text');
    var buttons = Array.prototype.slice.call(fig.querySelectorAll('.lx-bx-btn'));
    var pinned = null;

    function markAll(id, set) { set[id] = true; kids[id].forEach(function (k) { markAll(k, set); }); }

    function state(targets) {
      var inBatch = {}, greyed = {};
      targets.forEach(function (t) {
        for (var id = t; id; id = byId[id].parent) inBatch[id] = true;
      });
      Object.keys(inBatch).forEach(function (id) {
        if (byId[id].chooser !== 'y') return;
        kids[id].forEach(function (k) { if (!inBatch[k]) markAll(k, greyed); });
      });
      return { inBatch: inBatch, greyed: greyed };
    }

    function show(target) {
      var g = target && groups[target];
      var r = state(g ? g.targets : (data.suggested || []));
      Array.prototype.forEach.call(fig.querySelectorAll('[data-node]'), function (el) {
        var id = el.getAttribute('data-node');
        el.classList.toggle('is-in', !!r.inBatch[id]);
        el.classList.toggle('is-grey', !!r.greyed[id]);
        el.classList.toggle('is-out', !r.inBatch[id] && !r.greyed[id]);
        el.classList.toggle('is-target', id === target);
      });
      buttons.forEach(function (b) { b.setAttribute('aria-pressed', String(b.getAttribute('data-target') === target)); });
      text.textContent = g ? 'Batch for ' + byId[target].name + ': ' + g.label + '.' : (data.suggestedText || '');
    }

    function bindTarget(el) {
      var t = el.getAttribute('data-target');
      el.addEventListener('mouseenter', function () { if (!pinned) show(t); });
      el.addEventListener('mouseleave', function () { if (!pinned) show(null); });
      el.addEventListener('click', function () { pinned = pinned === t ? null : t; show(pinned || t); });
    }
    Array.prototype.forEach.call(fig.querySelectorAll('.lx-leaf[data-target]'), bindTarget);
    buttons.forEach(function (b) {
      bindTarget(b);
      b.addEventListener('focus', function () { if (!pinned) show(b.getAttribute('data-target')); });
      b.addEventListener('blur', function () { if (!pinned) show(null); });
    });
  }

  function init() {
    Array.prototype.forEach.call(document.querySelectorAll('[data-batch-explorer]'), setup);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();

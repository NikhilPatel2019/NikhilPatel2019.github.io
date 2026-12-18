// Theme switch, token tooltips and the phone menu. No dependencies.
(function () {
  'use strict';

  var root = document.documentElement;

  function initTheme() {
    var btn = document.querySelector('.theme-toggle');
    if (!btn) return;

    function render() {
      var dark = root.getAttribute('data-theme') === 'dark';
      btn.setAttribute('aria-pressed', String(dark));
      btn.textContent = dark ? 'Dark' : 'Light';
      var meta = document.querySelector('meta[name="theme-color"]');
      if (meta) meta.setAttribute('content', dark ? '#071417' : '#f6f7f9');
    }

    btn.addEventListener('click', function () {
      var next = root.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
      root.setAttribute('data-theme', next);
      try { localStorage.setItem('theme', next); } catch (e) { /* storage blocked: keep for this visit only */ }
      render();
    });
    render();
  }

  function initTokens() {
    var group = document.querySelector('.tokens');
    if (!group) return;
    var tokens = Array.prototype.slice.call(group.querySelectorAll('.tk'));
    var current = -1;

    function show(i) {
      if (current >= 0) tokens[current].classList.remove('on');
      current = i;
      if (i >= 0) tokens[i].classList.add('on');
    }

    if (window.matchMedia && window.matchMedia('(hover: none)').matches) {
      var verb = document.querySelector('.hint-verb');
      if (verb) verb.textContent = 'tap';
    }

    tokens.forEach(function (tk, i) {
      tk.addEventListener('mouseenter', function () { show(i); });
      tk.addEventListener('mouseleave', function () { if (current === i) show(-1); });
      tk.addEventListener('pointerdown', function (e) {
        if (e.pointerType !== 'mouse') show(current === i ? -1 : i);
      });
    });

    // Keyboard: the group is one tab stop; arrows move between tokens.
    group.setAttribute('tabindex', '0');
    group.addEventListener('focus', function () { if (current < 0) show(0); });
    group.addEventListener('blur', function () { show(-1); });
    group.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowRight' || e.key === 'ArrowDown') { show(Math.min(current + 1, tokens.length - 1)); e.preventDefault(); }
      else if (e.key === 'ArrowLeft' || e.key === 'ArrowUp') { show(Math.max(current - 1, 0)); e.preventDefault(); }
      else if (e.key === 'Home') { show(0); e.preventDefault(); }
      else if (e.key === 'End') { show(tokens.length - 1); e.preventDefault(); }
      else if (e.key === 'Escape') { show(-1); }
    });

    document.addEventListener('pointerdown', function (e) {
      if (!group.contains(e.target)) show(-1);
    });
  }

  function initMenu() {
    var nav = document.querySelector('.nav');
    var btn = nav && nav.querySelector('.menu-toggle');
    if (!btn) return;

    function set(open) {
      nav.classList.toggle('open', open);
      btn.setAttribute('aria-expanded', String(open));
    }

    btn.addEventListener('click', function () { set(!nav.classList.contains('open')); });
    nav.addEventListener('click', function (e) { if (e.target.closest('a')) set(false); });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && nav.classList.contains('open')) { set(false); btn.focus(); }
    });
    document.addEventListener('pointerdown', function (e) {
      if (!nav.contains(e.target)) set(false);
    });
  }

  document.addEventListener('DOMContentLoaded', function () {
    initTheme();
    initTokens();
    initMenu();
  });
})();

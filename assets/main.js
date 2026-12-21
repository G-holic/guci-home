(function () {
  'use strict';

  var root = document.documentElement;
  var themeToggle = document.getElementById('theme-toggle');
  var themeMeta = document.getElementById('theme-color');
  var themeColors = {
    dark: '#070a10',
    light: '#f7f5f0'
  };

  function applyTheme(theme) {
    var next = theme === 'light' ? 'light' : 'dark';
    root.dataset.theme = next;

    if (themeMeta) {
      themeMeta.setAttribute('content', themeColors[next]);
    }

    if (themeToggle) {
      var label = next === 'dark' ? '切换到浅色主题' : '切换到深色主题';
      themeToggle.setAttribute('aria-label', label);
      themeToggle.setAttribute('title', label);
    }
  }

  function storedTheme() {
    try {
      return localStorage.getItem('guci-theme');
    } catch (error) {
      return null;
    }
  }

  applyTheme(root.dataset.theme || 'dark');

  if (themeToggle) {
    themeToggle.addEventListener('click', function () {
      var next = root.dataset.theme === 'dark' ? 'light' : 'dark';
      applyTheme(next);

      try {
        localStorage.setItem('guci-theme', next);
      } catch (error) {
        /* localStorage can be unavailable in private mode */
      }
    });
  }

  if (window.matchMedia) {
    var colorScheme = window.matchMedia('(prefers-color-scheme: light)');

    if (colorScheme.addEventListener) {
      colorScheme.addEventListener('change', function (event) {
        if (!storedTheme()) {
          applyTheme(event.matches ? 'light' : 'dark');
        }
      });
    }
  }

  /* Header border on scroll */
  var header = document.getElementById('site-header');

  if (header) {
    var updateHeader = function () {
      header.classList.toggle('is-scrolled', window.scrollY > 8);
    };

    updateHeader();
    window.addEventListener('scroll', updateHeader, { passive: true });
  }

  /* Current year in footer */
  var year = document.getElementById('year');

  if (year) {
    year.textContent = String(new Date().getFullYear());
  }

  /* Reveal on scroll */
  var revealItems = document.querySelectorAll('.reveal');
  var reduceMotion = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  if (!('IntersectionObserver' in window) || reduceMotion) {
    revealItems.forEach(function (item) {
      item.classList.add('is-visible');
    });
  } else {
    var observer = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          entry.target.classList.add('is-visible');
          observer.unobserve(entry.target);
        }
      });
    }, {
      threshold: 0.12,
      rootMargin: '0px 0px -6% 0px'
    });

    revealItems.forEach(function (item) {
      observer.observe(item);
    });
  }

  /* Subtle pointer spotlight on project cards */
  if (window.matchMedia && window.matchMedia('(hover: hover) and (pointer: fine)').matches) {
    document.querySelectorAll('.project').forEach(function (card) {
      card.addEventListener('pointermove', function (event) {
        var rect = card.getBoundingClientRect();
        card.style.setProperty('--mx', (event.clientX - rect.left) + 'px');
        card.style.setProperty('--my', (event.clientY - rect.top) + 'px');
      });
    });
  }
})();

'use strict';

(() => {
  const root = document.documentElement;
  const navToggle = document.getElementById('nav-toggle');
  const navMenu = document.getElementById('nav-menu');
  const progressBar = document.getElementById('scroll-progress');
  const motionToggle = document.getElementById('motion-toggle');

  // Preserve legacy /#wallpapers redirect (on load and on hashchange)
  const checkWallpaperHash = () => {
    if (
      (window.location.pathname === '/' || window.location.pathname === '/index.html') &&
      window.location.hash.toLowerCase() === '#wallpapers'
    ) {
      window.location.replace('/wallpapers/');
      return true;
    }
    return false;
  };
  if (checkWallpaperHash()) return;
  window.addEventListener('hashchange', checkWallpaperHash);

  // Mobile navigation drawer
  if (navToggle && navMenu) {
    const mobileMQ = window.matchMedia('(max-width: 1080px)');

    const syncDrawerInert = () => {
      const open = navMenu.classList.contains('is-open');
      navMenu.inert = mobileMQ.matches && !open;
    };

    const closeNav = () => {
      navMenu.classList.remove('is-open');
      navToggle.setAttribute('aria-expanded', 'false');
      syncDrawerInert();
    };

    syncDrawerInert();
    mobileMQ.addEventListener('change', () => {
      if (!mobileMQ.matches) closeNav();
      else syncDrawerInert();
    });

    navToggle.addEventListener('click', () => {
      const next = !navMenu.classList.contains('is-open');
      navMenu.classList.toggle('is-open', next);
      navToggle.setAttribute('aria-expanded', String(next));
      syncDrawerInert();
    });

    navMenu.querySelectorAll('a').forEach((link) => {
      link.addEventListener('click', closeNav);
    });

    document.addEventListener('keydown', (e) => {
      if (e.key === 'Escape' && navMenu.classList.contains('is-open')) {
        closeNav();
        navToggle.focus();
      }
    });
  }

  // Reduced motion preference
  const STORAGE_KEY = 'njd-reduced-motion';
  const prefersReduced = () =>
    root.dataset.reducedMotion === 'true' ||
    window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  const applyMotion = (reduced) => {
    root.dataset.reducedMotion = String(reduced);
    if (motionToggle) {
      motionToggle.setAttribute('aria-pressed', String(reduced));
      motionToggle.textContent = reduced ? 'Motion reduced' : 'Reduce motion';
    }
    if (progressBar && reduced) {
      progressBar.style.width = '0';
    }
  };

  try {
    const saved = localStorage.getItem(STORAGE_KEY);
    if (saved === 'true') applyMotion(true);
  } catch {
    // Ignore storage errors in restricted contexts
  }

  if (motionToggle) {
    motionToggle.addEventListener('click', () => {
      const next = root.dataset.reducedMotion !== 'true';
      applyMotion(next);
      try {
        localStorage.setItem(STORAGE_KEY, String(next));
      } catch {
        // Ignore storage errors
      }
    });
  }

  // Scroll progress bar
  if (progressBar) {
    let ticking = false;
    const updateProgress = () => {
      ticking = false;
      if (prefersReduced()) return;
      const doc = document.documentElement;
      const max = doc.scrollHeight - window.innerHeight;
      const pct = max > 0 ? Math.min(100, Math.max(0, (window.scrollY / max) * 100)) : 0;
      progressBar.style.width = `${pct.toFixed(1)}%`;
    };
    window.addEventListener(
      'scroll',
      () => {
        if (!ticking) {
          ticking = true;
          requestAnimationFrame(updateProgress);
        }
      },
      { passive: true }
    );
  }
})();

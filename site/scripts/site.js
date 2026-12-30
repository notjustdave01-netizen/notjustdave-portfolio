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

  // Subtle editorial scroll reveals (immediately visible if reduced motion)
  const revealNodes = Array.from(document.querySelectorAll('[data-reveal]'));
  if (revealNodes.length) {
    if (prefersReduced() || !('IntersectionObserver' in window)) {
      revealNodes.forEach((n) => n.classList.add('is-visible'));
    } else {
      const io = new IntersectionObserver(
        (entries) => {
          entries.forEach((entry) => {
            if (entry.isIntersecting) {
              entry.target.classList.add('is-visible');
              io.unobserve(entry.target);
            }
          });
        },
        { threshold: 0.08, rootMargin: '0px 0px -30px 0px' }
      );
      revealNodes.forEach((n) => io.observe(n));
    }
  }

  // Live Time-Zone Overlap Widget (Abuja WAT / UTC+1 vs visitor local time)
  const tzClock = document.getElementById('tz-clock');
  const tzDot = document.getElementById('tz-dot');
  const tzStatus = document.getElementById('tz-status-text');
  const tzOverlap = document.getElementById('tz-overlap');

  if (tzClock && tzOverlap) {
    const updateTimezone = () => {
      const now = new Date();
      try {
        const abujaTime = new Intl.DateTimeFormat('en-GB', {
          timeZone: 'Africa/Lagos',
          hour: '2-digit',
          minute: '2-digit',
          hour12: true,
        }).format(now);
        const abujaHour = Number(
          new Intl.DateTimeFormat('en-GB', {
            timeZone: 'Africa/Lagos',
            hour: '2-digit',
            hour12: false,
          }).format(now)
        );
        tzClock.textContent = `${abujaTime.toUpperCase()} WAT`;

        const inHours = abujaHour >= 8 && abujaHour < 19;
        if (tzDot) tzDot.classList.toggle('is-away', !inHours);
        if (tzStatus) {
          tzStatus.textContent = inHours
            ? 'Studio open now · Abuja (UTC+1)'
            : 'After hours in Abuja · Replies next morning';
        }

        // Compute working-hours overlap (09:00–18:00 WAT vs visitor 09:00–18:00 local)
        // Africa/Lagos is UTC+1 year-round (offset = +60 min). getTimezoneOffset() is UTC - local.
        const visitorOffsetMin = -now.getTimezoneOffset();
        const diffHours = Math.round((60 - visitorOffsetMin) / 60);
        const overlap = Math.max(0, 9 - Math.abs(diffHours));
        const visitorTz = Intl.DateTimeFormat().resolvedOptions().timeZone || 'your time zone';
        const shortTz = visitorTz.split('/').pop().replace(/_/g, ' ');

        if (diffHours === 0) {
          tzOverlap.textContent = `Same time zone as ${shortTz} — full 9-hour daily working overlap.`;
        } else if (overlap > 0) {
          const relation = diffHours > 0 ? `${diffHours}h ahead of` : `${Math.abs(diffHours)}h behind`;
          tzOverlap.textContent = `Abuja is ${relation} ${shortTz} — ~${overlap} hrs of daily live working overlap.`;
        } else {
          tzOverlap.textContent = `Async-friendly delivery across time zones (${shortTz} ↔ Abuja WAT) with scheduled overlap calls.`;
        }
      } catch {
        tzClock.textContent = 'WAT (UTC+1)';
        tzOverlap.textContent = 'Collaborating smoothly across UK, Europe, US, Middle East, and Africa.';
      }
    };
    updateTimezone();
    setInterval(updateTimezone, 30000);
  }

  // Interactive Project Brief Builder -> pre-fills Netlify contact form
  const briefBuilder = document.getElementById('brief-builder');
  const applyBriefBtn = document.getElementById('apply-brief');
  const briefStatus = document.getElementById('brief-status');
  const projectTypeSelect = document.getElementById('project-type-select');
  const messageField = document.getElementById('contact-message');

  if (briefBuilder && applyBriefBtn && messageField) {
    briefBuilder.querySelectorAll('.chip-row').forEach((row) => {
      const isMulti = row.dataset.multi === 'true';
      row.querySelectorAll('.chip-btn').forEach((btn) => {
        btn.addEventListener('click', () => {
          if (isMulti) {
            const next = btn.getAttribute('aria-pressed') !== 'true';
            btn.setAttribute('aria-pressed', String(next));
          } else {
            row.querySelectorAll('.chip-btn').forEach((b) => b.setAttribute('aria-pressed', 'false'));
            btn.setAttribute('aria-pressed', 'true');
          }
          const picked = Array.from(
            briefBuilder.querySelectorAll('[data-brief-group="disciplines"] .chip-btn[aria-pressed="true"]')
          ).map((b) => b.dataset.value);
          if (briefStatus) {
            briefStatus.textContent = picked.length
              ? `${picked.length} discipline${picked.length > 1 ? 's' : ''} selected — ready to pre-fill.`
              : 'Select disciplines above to build a structured brief.';
          }
        });
      });
    });

    applyBriefBtn.addEventListener('click', () => {
      const disciplines = Array.from(
        briefBuilder.querySelectorAll('[data-brief-group="disciplines"] .chip-btn[aria-pressed="true"]')
      ).map((b) => b.dataset.value);
      const mode =
        briefBuilder.querySelector('[data-brief-group="mode"] .chip-btn[aria-pressed="true"]')?.dataset.value ||
        'Remote (Worldwide)';
      const timeline =
        briefBuilder.querySelector('[data-brief-group="timeline"] .chip-btn[aria-pressed="true"]')?.dataset.value ||
        'Standard (3–6 weeks)';

      if (projectTypeSelect) {
        if (disciplines.length === 1) {
          const match = Array.from(projectTypeSelect.options).find((o) => o.value === disciplines[0]);
          if (match) projectTypeSelect.value = match.value;
        } else {
          projectTypeSelect.value = 'Multi-Discipline / Campaign';
        }
      }

      const summary = [
        `Disciplines: ${disciplines.length ? disciplines.join(', ') : 'Multi-Discipline / Open to recommendation'}`,
        `Collaboration Mode: ${mode}`,
        `Target Timeline: ${timeline}`,
        '',
        'Project overview & deliverables:',
        '',
      ].join('\n');

      messageField.value = summary;
      messageField.focus();
      if (briefStatus) {
        briefStatus.textContent = 'Brief added to the form below — add your details and send.';
      }
    });
  }
})();

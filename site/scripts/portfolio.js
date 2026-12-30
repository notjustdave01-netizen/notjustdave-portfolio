'use strict';

(() => {
  const FILTERS = [
    'Featured',
    'Videography',
    'Film & Direction',
    'Motion & 3D',
    'Brand & Design',
    'Photography',
    'Web & App Dev',
    'UN & Development',
    'All Work',
  ];

  const PAGE_SIZE = 14;

  let projects = [];
  let byId = new Map();
  let activeFilter = 'Featured';
  let query = '';
  let visibleLimit = PAGE_SIZE;
  let lastFocus = null;
  let filterButtons = [];

  // Lightbox state
  let lightboxItems = [];
  let lightboxIndex = 0;
  let lightboxLastFocus = null;

  const filtersEl = document.getElementById('filters');
  const searchEl = document.getElementById('search');
  const countEl = document.getElementById('result-count');
  const gridEl = document.getElementById('portfolio');
  const moreEl = document.getElementById('show-more');
  const impactEl = document.getElementById('impact-projects');
  const allImpactBtn = document.getElementById('all-impact');
  const photoShowcaseEl = document.getElementById('photo-showcase');

  const dialog = document.getElementById('project-dialog');
  const detailEl = document.getElementById('project-detail');
  const closeDialogBtn = document.getElementById('close-dialog');

  const lightbox = document.getElementById('lightbox-dialog');
  const lightboxImg = document.getElementById('lightbox-img');
  const lightboxCaption = document.getElementById('lightbox-caption');
  const lightboxPrev = document.getElementById('lightbox-prev');
  const lightboxNext = document.getElementById('lightbox-next');
  const closeLightboxBtn = document.getElementById('close-lightbox');

  const el = (tag, cls, text) => {
    const node = document.createElement(tag);
    if (cls) node.className = cls;
    if (text !== undefined && text !== null) node.textContent = text;
    return node;
  };

  const safeUrl = (u) => {
    try {
      const url = new URL(u, window.location.href);
      return ['https:', 'http:', 'mailto:'].includes(url.protocol) ? url.href : '#';
    } catch {
      return '#';
    }
  };

  const prefersReduced = () =>
    document.documentElement.dataset.reducedMotion === 'true' ||
    window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  // Modern Web Guidance: fallback light-dismiss for browsers without <dialog closedby="any">
  const attachBackdropFallback = (dlg) => {
    if (!dlg || 'closedBy' in HTMLDialogElement.prototype) return;
    dlg.addEventListener('click', (event) => {
      if (event.target !== dlg) return;
      const rect = dlg.getBoundingClientRect();
      const inside =
        rect.top <= event.clientY &&
        event.clientY <= rect.top + rect.height &&
        rect.left <= event.clientX &&
        event.clientX <= rect.left + rect.width;
      if (!inside) dlg.close();
    });
  };

  attachBackdropFallback(dialog);
  attachBackdropFallback(lightbox);

  const buildEditorialCover = (project) => {
    const box = el('div', 'cover-editorial');
    box.append(
      el('span', 'cover-num', project.coverNumber || '—'),
      el('strong', null, project.title)
    );
    return box;
  };

  const buildCover = (project) => {
    const cover = el('div', 'card-cover');
    if (project.logos && project.logos.length) {
      const stage = el('div', 'cover-logos');
      project.logos.forEach((logo) => {
        const img = el('img');
        img.src = logo.src;
        img.alt = logo.alt || project.title;
        img.loading = 'lazy';
        stage.append(img);
      });
      cover.append(stage);
    } else if (project.image) {
      const img = el('img', 'cover-img');
      img.src = project.image;
      img.alt = project.title;
      img.loading = 'lazy';
      img.addEventListener('error', () => {
        img.replaceWith(buildEditorialCover(project));
      });
      cover.append(img);
    } else {
      cover.append(buildEditorialCover(project));
    }

    cover.append(el('span', 'card-badge', project.category));
    if (project.caseStudy) {
      cover.append(el('span', 'case-badge', 'Case Study'));
    }
    const isVideo = Boolean(project.driveId && !project.isDocument && !project.gallery);
    cover.append(el('span', 'card-play', isVideo ? '▶' : '↗'));
    return cover;
  };

  const buildCard = (project) => {
    const card = el('a', 'project-card');
    card.href = `#project=${encodeURIComponent(project.id)}`;
    card.append(buildCover(project));

    const body = el('div', 'card-body');
    body.append(el('span', 'card-format', project.format || project.category));
    body.append(el('h3', 'card-title', project.title));
    if (project.description) {
      body.append(el('p', 'card-desc', project.description));
    }
    card.append(body);
    return card;
  };

  const matchesFilter = (project) => {
    if (query) {
      // Avoid duplicate photography results across photography + photo-* sub-collections
      if ((activeFilter === 'Featured' || activeFilter === 'All Work') && project.id.startsWith('photo-')) {
        return false;
      }
      if (activeFilter === 'Photography' && project.id === 'photography') {
        return false;
      }
      const hay = [
        project.title,
        project.category,
        ...(project.categories || []),
        project.format,
        project.description,
        project.agency,
      ]
        .filter(Boolean)
        .join(' ')
        .toLowerCase();
      if (!hay.includes(query)) return false;
      if (activeFilter === 'Featured' || activeFilter === 'All Work') return true;
      return (project.categories || [project.category]).includes(activeFilter);
    }

    if (activeFilter === 'Featured') return Boolean(project.featured);
    if (activeFilter === 'All Work') return !project.id.startsWith('photo-');
    if (activeFilter === 'Photography') {
      return project.category === 'Photography' && project.id !== 'photography';
    }
    return (project.categories || [project.category]).includes(activeFilter);
  };

  const initFilters = () => {
    if (!filtersEl || filterButtons.length) return;
    filterButtons = FILTERS.map((name) => {
      const btn = el('button', 'filter-btn', name);
      btn.type = 'button';
      btn.dataset.filterName = name;
      btn.addEventListener('click', () => {
        activeFilter = name;
        visibleLimit = PAGE_SIZE;
        renderPortfolio();
      });
      filtersEl.append(btn);
      return btn;
    });
  };

  const syncFilters = () => {
    filterButtons.forEach((btn) => {
      const isActive = btn.dataset.filterName === activeFilter;
      btn.classList.toggle('active', isActive);
      btn.setAttribute('aria-pressed', String(isActive));
    });
  };

  const renderPortfolio = () => {
    initFilters();
    syncFilters();
    if (!gridEl) return;

    const filtered = projects.filter(matchesFilter);
    const shown = filtered.slice(0, visibleLimit);

    gridEl.replaceChildren();
    if (!shown.length) {
      const empty = el('div', 'empty-state');
      empty.append(
        el('p', null, 'No matching projects found. Try another keyword or switch to All Work.')
      );
      gridEl.append(empty);
    } else {
      const frag = document.createDocumentFragment();
      shown.forEach((p) => frag.append(buildCard(p)));
      gridEl.append(frag);
    }

    if (countEl) {
      const label = query
        ? `Showing ${shown.length} of ${filtered.length} results for “${query}”`
        : activeFilter === 'Featured'
          ? `Showing ${shown.length} curated projects (2 from each discipline)`
          : `Showing ${shown.length} of ${filtered.length} projects in ${activeFilter}`;
      countEl.textContent = label;
    }

    if (moreEl) {
      moreEl.hidden = shown.length >= filtered.length;
    }
  };

  const renderImpactSpotlight = () => {
    if (!impactEl) return;
    const spotlightIds = [
      '1Q14SWp7pJ8BIR_pgG_ioAlB1oEEnFV-J',
      'unicef-co-creation',
      'world-bank',
      'ecowas',
      'iom',
      'msi',
    ];
    const picked = spotlightIds.map((id) => byId.get(id)).filter(Boolean);
    const frag = document.createDocumentFragment();
    picked.forEach((p) => frag.append(buildCard(p)));
    impactEl.replaceChildren(frag);
  };

  const openLightbox = (items, index, trigger) => {
    if (!lightbox || !lightboxImg || !items.length) return;
    lightboxItems = items;
    lightboxIndex = ((index % items.length) + items.length) % items.length;
    lightboxLastFocus = trigger || document.activeElement;
    updateLightboxFrame();
    if (!lightbox.open) lightbox.showModal();
  };

  const updateLightboxFrame = () => {
    const item = lightboxItems[lightboxIndex];
    if (!item || !lightboxImg) return;
    lightboxImg.src = item.image;
    lightboxImg.alt = item.title || 'Photograph by NotJustDave';
    if (lightboxCaption) {
      lightboxCaption.textContent = `${item.title || 'Photograph'} (${lightboxIndex + 1} / ${lightboxItems.length})`;
    }
  };

  const renderPhotoShowcase = () => {
    if (!photoShowcaseEl) return;
    const photoProject = byId.get('photography');
    const gallery = photoProject?.gallery || [];
    const preferredIds = [
      '14Y8VJB0cyDvQPGu7ZLm7JVkON05gNzMd',
      '1T48iMCmw8tpzleFUslAp_4hnXrBXIx70',
      '1fNUyl8fwlcPhZat__hh0GDpo1IYD9anA',
      '1fAfCiZmi-VQUaDleAWVwNTuFy1QCHNdy',
      '1lHusjShL70GGOsTgLm82xBndausSV2iq',
      '1pZY3N7_AKdfNcdpbbclJlzrpMf_891a5',
      '1_16W2N9gK_4dtnwHIrE3V2dtotqXUa1v',
      '1mgxKXXPf_ayh_G6XSTAcjCa2jWT1F6J_',
    ];
    const picked = preferredIds
      .map((did) => gallery.find((g) => g.driveId === did))
      .filter(Boolean);
    const frames = picked.length >= 4 ? picked : gallery.slice(0, 8);

    const frag = document.createDocumentFragment();
    frames.forEach((frame, idx) => {
      const btn = el('button', 'photo-tile');
      btn.type = 'button';
      btn.setAttribute('aria-label', `Inspect ${frame.title}`);
      const img = el('img');
      img.src = frame.image;
      img.alt = frame.title;
      img.loading = 'lazy';
      btn.append(img, el('span', 'photo-tile-caption', frame.title));
      btn.addEventListener('click', () =>
        openLightbox(gallery, gallery.indexOf(frame) >= 0 ? gallery.indexOf(frame) : idx, btn)
      );
      frag.append(btn);
    });
    photoShowcaseEl.replaceChildren(frag);
  };

  const openProjectModal = (project) => {
    if (!dialog || !detailEl || !project) return;
    if (lightbox?.open) lightbox.close();
    if (!dialog.open) {
      lastFocus = document.activeElement;
    }
    detailEl.replaceChildren();
    dialog.scrollTop = 0;

    const meta = el('div', 'detail-meta');
    (project.categories || [project.category]).forEach((cat) => {
      meta.append(el('span', 'detail-pill', cat));
    });
    if (project.format && project.format !== project.category) {
      meta.append(el('span', 'impact-pill', project.format));
    }
    detailEl.append(meta);

    const title = el('h2', 'detail-title', project.title);
    title.id = 'project-title';
    detailEl.append(title);

    if (project.description) {
      detailEl.append(el('p', 'detail-desc', project.description));
    }

    if (project.caseStudy) {
      const cs = project.caseStudy;
      const box = el('section', 'case-study-box');
      box.setAttribute('aria-label', 'Case study overview');

      const metaRow = el('div', 'case-study-meta');
      const addMeta = (k, v) => {
        if (!v) return;
        const s = el('span');
        s.append(el('strong', null, `${k}: `), document.createTextNode(v));
        metaRow.append(s);
      };
      addMeta('Client', cs.client);
      addMeta('Role', cs.role);
      addMeta('Deliverables', cs.deliverables);
      box.append(metaRow);

      const grid = el('div', 'case-study-grid');
      [
        ['Challenge', cs.challenge],
        ['Approach', cs.approach],
        ['Outcome', cs.outcome],
      ].forEach(([heading, text]) => {
        if (!text) return;
        const col = el('div', 'case-study-col');
        col.append(el('h3', null, heading), el('p', null, text));
        grid.append(col);
      });
      box.append(grid);
      detailEl.append(box);
    }

    if (project.unavailable) {
      const notice = el('div', 'empty-state');
      notice.style.marginBottom = '1.25rem';
      notice.append(
        el(
          'p',
          null,
          'Viewing copy available on request. Due to client confidentiality or archive permissions, this project is shared directly upon enquiry.'
        )
      );
      const reqBtn = el('a', 'btn btn-primary', 'Request viewing copy ↗');
      reqBtn.style.marginTop = '0.9rem';
      reqBtn.href = `mailto:notjustdave01@gmail.com?subject=${encodeURIComponent(`Viewing copy request — ${project.title}`)}`;
      notice.append(reqBtn);
      detailEl.append(notice);
    } else if (project.driveId) {
      const iframe = el('iframe', 'detail-embed');
      iframe.src = `https://drive.google.com/file/d/${encodeURIComponent(project.driveId)}/preview`;
      iframe.title = project.title;
      iframe.allow = 'autoplay; fullscreen';
      iframe.allowFullscreen = true;
      iframe.referrerPolicy = 'strict-origin-when-cross-origin';
      iframe.loading = 'lazy';
      detailEl.append(iframe);
      if (project.previewNote) {
        detailEl.append(el('p', 'form-note', project.previewNote));
      }
    } else if (project.image && (!project.gallery || !project.gallery.length)) {
      const img = el('img', 'detail-hero-img');
      img.src = project.image;
      img.alt = project.title;
      detailEl.append(img);
    }

    // Multi-image gallery
    if (project.gallery && project.gallery.length) {
      const gal = el('div', 'detail-gallery');
      project.gallery.forEach((g, idx) => {
        const btn = el('button', 'detail-gallery-btn');
        btn.type = 'button';
        btn.setAttribute('aria-label', `View ${g.title || project.title}`);
        const img = el('img');
        img.src = g.image;
        img.alt = g.title || project.title;
        img.loading = 'lazy';
        btn.append(img);
        btn.addEventListener('click', () => openLightbox(project.gallery, idx, btn));
        gal.append(btn);
      });
      detailEl.append(gal);
    }

    // Links (skip dead Drive links when unavailable)
    const linkRow = el('div', 'detail-links');
    if (project.url && !project.unavailable) {
      const a = el('a', 'btn btn-primary', 'Open project link ↗');
      a.href = safeUrl(project.url);
      a.target = '_blank';
      a.rel = 'noopener noreferrer';
      linkRow.append(a);
    }
    if (!project.unavailable) {
      (project.links || []).forEach((lnk) => {
        const a = el('a', 'btn btn-secondary', `${lnk.title} ↗`);
        a.href = safeUrl(lnk.url);
        a.target = '_blank';
        a.rel = 'noopener noreferrer';
        linkRow.append(a);
      });
      (project.items || []).forEach((sub) => {
        if (!sub.url) return;
        const a = el('a', 'btn btn-secondary', `${sub.title || 'View item'} ↗`);
        a.href = safeUrl(sub.url);
        a.target = '_blank';
        a.rel = 'noopener noreferrer';
        linkRow.append(a);
      });
    }

    if (linkRow.childElementCount) {
      detailEl.append(linkRow);
    }

    if (!dialog.open) dialog.showModal();
  };

  const clearProjectHash = () => {
    if (window.location.hash.startsWith('#project=')) {
      history.replaceState(null, '', window.location.pathname + window.location.search);
    }
  };

  const handleHashRoute = () => {
    const hash = window.location.hash || '';
    if (!hash.startsWith('#project=')) {
      if (dialog?.open) dialog.close();
      return;
    }
    let id = '';
    try {
      id = decodeURIComponent(hash.slice('#project='.length));
    } catch {
      clearProjectHash();
      if (dialog?.open) dialog.close();
      return;
    }
    const project = byId.get(id);
    if (!project) {
      clearProjectHash();
      if (dialog?.open) dialog.close();
      return;
    }
    openProjectModal(project);
  };

  if (searchEl) {
    searchEl.addEventListener('input', (e) => {
      query = e.target.value.trim().toLowerCase();
      visibleLimit = PAGE_SIZE;
      renderPortfolio();
    });
  }

  if (moreEl) {
    moreEl.addEventListener('click', () => {
      visibleLimit += PAGE_SIZE;
      renderPortfolio();
    });
  }

  if (closeDialogBtn && dialog) {
    closeDialogBtn.addEventListener('click', () => dialog.close());
  }

  if (dialog) {
    dialog.addEventListener('close', () => {
      detailEl?.replaceChildren();
      clearProjectHash();
      if (lastFocus && typeof lastFocus.focus === 'function' && lastFocus.isConnected) {
        lastFocus.focus();
      }
    });
  }

  if (closeLightboxBtn && lightbox) {
    closeLightboxBtn.addEventListener('click', () => lightbox.close());
  }

  if (lightboxPrev) {
    lightboxPrev.addEventListener('click', () => {
      if (!lightboxItems.length) return;
      lightboxIndex = (lightboxIndex - 1 + lightboxItems.length) % lightboxItems.length;
      updateLightboxFrame();
    });
  }

  if (lightboxNext) {
    lightboxNext.addEventListener('click', () => {
      if (!lightboxItems.length) return;
      lightboxIndex = (lightboxIndex + 1) % lightboxItems.length;
      updateLightboxFrame();
    });
  }

  if (lightbox) {
    lightbox.addEventListener('keydown', (e) => {
      if (e.key === 'ArrowLeft') {
        e.preventDefault();
        lightboxPrev?.click();
      }
      if (e.key === 'ArrowRight') {
        e.preventDefault();
        lightboxNext?.click();
      }
    });
    lightbox.addEventListener('close', () => {
      if (lightboxLastFocus && typeof lightboxLastFocus.focus === 'function' && lightboxLastFocus.isConnected) {
        lightboxLastFocus.focus();
      }
    });
  }

  const jumpToDiscipline = (discipline) => {
    activeFilter = discipline;
    query = '';
    if (searchEl) searchEl.value = '';
    visibleLimit = PAGE_SIZE;
    renderPortfolio();
    document.getElementById('work')?.scrollIntoView({
      behavior: prefersReduced() ? 'auto' : 'smooth',
    });
  };

  document.querySelectorAll('[data-filter]').forEach((btn) => {
    btn.addEventListener('click', () => jumpToDiscipline(btn.dataset.filter));
  });

  if (allImpactBtn) {
    allImpactBtn.addEventListener('click', () => jumpToDiscipline('UN & Development'));
  }

  // ⌘K / "/" Quick-Jump Command Palette
  const cmdDialog = document.getElementById('cmd-dialog');
  const cmdTrigger = document.getElementById('cmd-trigger');
  const cmdInput = document.getElementById('cmd-input');
  const cmdResults = document.getElementById('cmd-results');
  const closeCmdBtn = document.getElementById('close-cmd');
  attachBackdropFallback(cmdDialog);

  let cmdIndex = 0;
  let cmdEntries = [];

  const getCommandItems = (term) => {
    const q = term.trim().toLowerCase();
    const baseActions = [
      { label: 'Filter: Videography', sub: 'Discipline', run: () => jumpToDiscipline('Videography') },
      { label: 'Filter: Film & Direction', sub: 'Discipline', run: () => jumpToDiscipline('Film & Direction') },
      { label: 'Filter: Motion & 3D', sub: 'Discipline', run: () => jumpToDiscipline('Motion & 3D') },
      { label: 'Filter: Brand & Design', sub: 'Discipline', run: () => jumpToDiscipline('Brand & Design') },
      { label: 'Filter: Photography', sub: 'Discipline', run: () => jumpToDiscipline('Photography') },
      { label: 'Filter: Web & App Development', sub: 'Discipline', run: () => jumpToDiscipline('Web & App Dev') },
      { label: 'Filter: UN & Development', sub: 'Discipline', run: () => jumpToDiscipline('UN & Development') },
      { label: 'Start a Project / Quick Brief Builder', sub: 'Section', run: () => { window.location.hash = '#contact'; } },
      { label: 'Download Capabilities Deck (PDF)', sub: 'Media Kit', run: () => { window.open('/assets/notjustdave-capabilities-deck.pdf', '_blank', 'noopener'); } },
      { label: 'Open Free Designer Wallpapers', sub: 'Page', run: () => { window.location.href = '/wallpapers/'; } },
      {
        label: 'Copy email: notjustdave01@gmail.com',
        sub: 'Action',
        run: () => { navigator.clipboard?.writeText('notjustdave01@gmail.com').catch(() => {}); },
      },
    ];

    const projectItems = projects
      .filter((p) => !p.id.startsWith('photo-'))
      .map((p) => ({
        label: p.title,
        sub: p.category,
        hay: `${p.title} ${p.category} ${(p.categories || []).join(' ')} ${p.agency || ''} ${p.format || ''}`.toLowerCase(),
        run: () => { window.location.hash = `#project=${encodeURIComponent(p.id)}`; },
      }));

    if (!q) {
      return [...baseActions.slice(0, 6), ...projectItems.slice(0, 6), ...baseActions.slice(6)];
    }

    const matchedActions = baseActions.filter((a) => `${a.label} ${a.sub}`.toLowerCase().includes(q));
    const matchedProjects = projectItems.filter((p) => p.hay.includes(q)).slice(0, 12);
    return [...matchedProjects, ...matchedActions];
  };

  const renderCmdResults = () => {
    if (!cmdResults) return;
    cmdEntries = getCommandItems(cmdInput ? cmdInput.value : '');
    cmdIndex = Math.min(cmdIndex, Math.max(0, cmdEntries.length - 1));
    cmdResults.replaceChildren();

    if (!cmdEntries.length) {
      cmdResults.append(el('div', 'empty-state', 'No matching projects or actions.'));
      return;
    }

    const frag = document.createDocumentFragment();
    cmdEntries.forEach((item, i) => {
      const btn = el('button', `cmd-item${i === cmdIndex ? ' is-selected' : ''}`);
      btn.type = 'button';
      btn.role = 'option';
      btn.setAttribute('aria-selected', String(i === cmdIndex));
      btn.append(el('span', null, item.label), el('span', 'cmd-item-sub', item.sub));
      btn.addEventListener('click', () => {
        cmdDialog?.close();
        item.run();
      });
      frag.append(btn);
    });
    cmdResults.append(frag);
  };

  const openCmdPalette = () => {
    if (!cmdDialog) return;
    cmdIndex = 0;
    if (cmdInput) cmdInput.value = '';
    renderCmdResults();
    if (!cmdDialog.open) cmdDialog.showModal();
    cmdInput?.focus();
  };

  if (cmdTrigger) cmdTrigger.addEventListener('click', openCmdPalette);
  if (closeCmdBtn && cmdDialog) closeCmdBtn.addEventListener('click', () => cmdDialog.close());

  if (cmdInput) {
    cmdInput.addEventListener('input', () => {
      cmdIndex = 0;
      renderCmdResults();
    });
    cmdInput.addEventListener('keydown', (e) => {
      if (e.key === 'ArrowDown') {
        e.preventDefault();
        if (cmdEntries.length) {
          cmdIndex = (cmdIndex + 1) % cmdEntries.length;
          renderCmdResults();
        }
      } else if (e.key === 'ArrowUp') {
        e.preventDefault();
        if (cmdEntries.length) {
          cmdIndex = (cmdIndex - 1 + cmdEntries.length) % cmdEntries.length;
          renderCmdResults();
        }
      } else if (e.key === 'Enter' && cmdEntries[cmdIndex]) {
        e.preventDefault();
        const chosen = cmdEntries[cmdIndex];
        cmdDialog?.close();
        chosen.run();
      }
    });
  }

  document.addEventListener('keydown', (e) => {
    if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k') {
      e.preventDefault();
      if (cmdDialog?.open) cmdDialog.close();
      else openCmdPalette();
      return;
    }
    if (
      e.key === '/' &&
      !cmdDialog?.open &&
      !dialog?.open &&
      !lightbox?.open &&
      !['INPUT', 'TEXTAREA', 'SELECT'].includes(document.activeElement?.tagName)
    ) {
      e.preventDefault();
      openCmdPalette();
    }
  });

  window.addEventListener('hashchange', handleHashRoute);

  fetch('projects.json')
    .then((res) => {
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      return res.json();
    })
    .then((data) => {
      projects = Array.isArray(data) ? data : [];
      byId = new Map(projects.map((p) => [p.id, p]));
      renderPortfolio();
      renderImpactSpotlight();
      renderPhotoShowcase();
      handleHashRoute();
    })
    .catch(() => {
      if (gridEl) {
        gridEl.replaceChildren(
          el('div', 'empty-state', 'Portfolio items could not be loaded right now. Please refresh the page.')
        );
      }
    });
})();

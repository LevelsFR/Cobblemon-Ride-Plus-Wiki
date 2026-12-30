(() => {
  'use strict';
  const themeKey = 'rideplus-wiki-theme';
  try {
    document.documentElement.dataset.theme = localStorage.getItem(themeKey) === 'light' ? 'light' : 'dark';
  } catch {}
  document.addEventListener('DOMContentLoaded', () => {
    const $ = id => document.getElementById(id);
    const body = document.body;
    const lang = body.dataset.language || 'en';
    const root = body.dataset.root || '';
    const normalize = value => String(value).normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().trim();
    const menu = $('menu-button');
    const closeMenu = () => {
      body.classList.remove('menu-open');
      menu?.setAttribute('aria-expanded', 'false');
    };
    menu?.addEventListener('click', () => {
      const open = body.classList.toggle('menu-open');
      menu.setAttribute('aria-expanded', String(open));
    });
    $('overlay')?.addEventListener('click', closeMenu);
    document.querySelectorAll('#sidebar a').forEach(a => a.addEventListener('click', closeMenu));
    $('theme-toggle')?.addEventListener('click', () => {
      const next = document.documentElement.dataset.theme === 'light' ? 'dark' : 'light';
      document.documentElement.dataset.theme = next;
      try { localStorage.setItem(themeKey, next); } catch {}
    });

    document.querySelectorAll('pre').forEach(pre => {
      const button = document.createElement('button');
      button.type = 'button';
      button.className = 'copy-code';
      const label = lang === 'fr' ? 'Copier' : 'Copy';
      button.textContent = label;
      button.addEventListener('click', async () => {
        try {
          await navigator.clipboard.writeText(pre.querySelector('code')?.textContent || '');
          button.textContent = lang === 'fr' ? 'Copié' : 'Copied';
        } catch {
          button.textContent = lang === 'fr' ? 'Copie indisponible' : 'Copy unavailable';
        }
        setTimeout(() => { button.textContent = label; }, 1800);
      });
      pre.append(button);
    });

    const query = $('query');
    const mode = $('mode');
    if (query && mode) {
      const cards = [...document.querySelectorAll('.card')];
      const update = () => {
        const term = normalize(query.value);
        let count = 0;
        cards.forEach(card => {
          const visible = normalize(card.dataset.name).includes(term)
            && (!mode.value || card.dataset.modes.split(' ').includes(mode.value));
          card.hidden = !visible;
          if (visible) count++;
        });
        $('count').textContent = count;
        $('empty').hidden = count !== 0;
      };
      query.addEventListener('input', update);
      mode.addEventListener('change', update);
      update();
    }

    const search = $('search');
    const results = $('search-results');
    let index = [];
    let loaded = false;
    const closeSearch = () => {
      if (!results) return;
      results.hidden = true;
      results.replaceChildren();
      search?.setAttribute('aria-expanded', 'false');
    };
    function draw() {
      if (!search || !results) return;
      const term = normalize(search.value);
      results.replaceChildren();
      if (term.length < 2) { closeSearch(); return; }
      const matches = index.filter(entry => entry.lang === lang)
        .map(entry => ({entry, score: (normalize(entry.title).includes(term) ? 20 : 0)
          + (normalize(entry.text).includes(term) ? 2 : 0)}))
        .filter(item => item.score > 0)
        .sort((a,b) => b.score - a.score).slice(0, 9);
      if (!matches.length) {
        const empty = document.createElement('div');
        empty.className = 'search-empty';
        empty.textContent = !loaded ? (lang === 'fr' ? 'Recherche indisponible' : 'Search unavailable')
          : (lang === 'fr' ? 'Aucun résultat' : 'No results');
        results.append(empty);
      }
      matches.forEach(({entry}) => {
        if (!/^(?:fr\/)?(?:mounts\/[a-z0-9_]+|index|guide|contribute)\.html$/.test(entry.url)) return;
        const a = document.createElement('a');
        a.href = root + entry.url;
        const strong = document.createElement('strong');
        strong.textContent = entry.title;
        a.append(strong);
        results.append(a);
      });
      results.hidden = false;
      search.setAttribute('aria-expanded', 'true');
    }
    if (search) {
      fetch(root + 'search-index.json').then(response => {
        if (!response.ok) throw new Error('Search unavailable');
        return response.json();
      }).then(data => {
        index = Array.isArray(data) ? data : [];
        loaded = true;
        if (document.activeElement === search) draw();
      }).catch(() => {});
      search.addEventListener('input', draw);
      search.addEventListener('keydown', event => {
        if (event.key === 'Escape') { closeSearch(); search.blur(); }
        if (event.key === 'Enter') {
          const first = results?.querySelector('a');
          if (first) location.href = first.href;
        }
      });
    }
    document.addEventListener('click', event => {
      if (!event.target.closest('.search-wrap')) closeSearch();
    });
    document.addEventListener('keydown', event => {
      if ((event.ctrlKey || event.metaKey) && event.key.toLowerCase() === 'k') {
        event.preventDefault();
        search?.focus();
        search?.select();
      }
      if (event.key === 'Escape') { closeMenu(); closeSearch(); }
    });

    const progress = document.querySelector('#reading-progress span');
    const top = $('back-to-top');
    const tocLinks = [...document.querySelectorAll('#page-toc a')];
    const headings = tocLinks.map(a => document.getElementById(a.hash.slice(1)));
    let scheduled = false;
    function updateScroll() {
      scheduled = false;
      const height = Math.max(0, document.documentElement.scrollHeight - window.innerHeight);
      const ratio = height ? Math.max(0, Math.min(1, window.scrollY / height)) : 0;
      if (progress) progress.style.transform = 'scaleX(' + ratio + ')';
      body.classList.toggle('long-article', height > 450);
      top?.classList.toggle('is-visible', window.scrollY > 400);
      let active = -1;
      headings.forEach((heading, i) => {
        if (heading && heading.getBoundingClientRect().top <= 110) active = i;
      });
      tocLinks.forEach((a, i) => a.classList.toggle('is-active', i === active));
    }
    const schedule = () => {
      if (!scheduled) { scheduled = true; requestAnimationFrame(updateScroll); }
    };
    addEventListener('scroll', schedule, {passive:true});
    addEventListener('resize', schedule);
    top?.addEventListener('click', () => scrollTo({top:0, behavior:'smooth'}));
    updateScroll();
  });
})();

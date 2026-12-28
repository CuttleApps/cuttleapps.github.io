/* The newest build of each app, from releases.json (scripts/releases.py keeps it up to date).

   On any page:  <p data-release="angelfish"></p>
   becomes "Build 100 · 24 December 2026 · 225 MB · What's new", followed by a "Check your download"
   button that opens the file's SHA-256 over the page. If anything goes wrong it stays empty and out of sight.
   On news.html it also draws the list of changes, in place of the plain links in the page.

   Release notes are someone else's text: they only ever go in through textContent. */
(() => {
  const here = document.currentScript.src;
  const root = new URL('../', here);
  const list = document.getElementById('news');
  const lines = document.querySelectorAll('[data-release]');
  if (!list && !lines.length) return;

  if (!document.querySelector('link[href*="assets/news.css"]')) {
    const css = document.createElement('link');
    css.rel = 'stylesheet';
    css.href = new URL('assets/news.css' + new URL(here).search, root);
    document.head.append(css);
  }

  const longDate = new Intl.DateTimeFormat(undefined, { dateStyle: 'long' });
  const date = iso => longDate.format(new Date(iso));
  const size = bytes => new Intl.NumberFormat(undefined, { style: 'unit', unit: 'megabyte', maximumFractionDigits: 0 }).format(bytes / 1e6);
  const ours = url => /^https:\/\/github\.com\/[\w-]+\/(squill|angelfish|butterflyfish|shoal|cuttlenotes|cuttletube|cuttlefeed|cuttle-apps)\/releases\//.test(url) ? url : null;

  function make(tag, props = {}, ...children) {
    const el = Object.assign(document.createElement(tag), props);
    el.append(...children.filter(Boolean));
    return el;
  }
  function when(iso) {
    return make('time', { dateTime: iso, textContent: date(iso) });
  }
  function link(url, text, className = '') {
    return ours(url) && make('a', { href: url, textContent: text, className });
  }

  /* The file the big button gives: the small one for most phones if there is one, or else the only one. */
  const main = app => app.latest.phone && ours(app.latest.phone.url) ? app.latest.phone : app.latest;

  /* One line about the newest build */
  const icons = {
    print: 'M17.81 4.47c-.08 0-.16-.02-.23-.06C15.66 3.42 14 3 12.01 3c-1.98 0-3.86.47-5.57 1.41-.24.13-.54.04-.68-.2a.506.506 0 0 1 .2-.68C7.82 2.52 9.86 2 12.01 2c2.13 0 3.99.47 6.03 1.52.25.13.34.43.21.67a.49.49 0 0 1-.44.28zM3.5 9.72a.499.499 0 0 1-.41-.79c.99-1.4 2.25-2.5 3.75-3.27C9.98 4.04 14 4.03 17.15 5.65c1.5.77 2.76 1.86 3.75 3.25a.5.5 0 0 1-.12.7c-.23.16-.54.11-.7-.12a9.388 9.388 0 0 0-3.39-2.94c-2.87-1.47-6.54-1.47-9.4.01-1.36.7-2.5 1.7-3.4 2.96-.08.14-.23.21-.39.21zm6.25 12.07a.47.47 0 0 1-.35-.15c-.87-.87-1.34-1.43-2.01-2.64-.69-1.23-1.05-2.73-1.05-4.34 0-2.97 2.54-5.39 5.66-5.39s5.66 2.42 5.66 5.39c0 .28-.22.5-.5.5s-.5-.22-.5-.5c0-2.42-2.09-4.39-4.66-4.39s-4.66 1.97-4.66 4.39c0 1.44.32 2.77.93 3.85.64 1.15 1.08 1.64 1.85 2.42.19.2.19.51 0 .71-.11.1-.24.15-.37.15zm7.17-1.85c-1.19 0-2.24-.3-3.1-.89-1.49-1.01-2.38-2.65-2.38-4.39 0-.28.22-.5.5-.5s.5.22.5.5c0 1.41.72 2.74 1.94 3.56.71.48 1.54.71 2.54.71.24 0 .64-.03 1.04-.1.27-.05.53.13.58.41.05.27-.13.53-.41.58-.57.11-1.07.12-1.21.12zM14.91 22c-.04 0-.09-.01-.13-.02-1.59-.44-2.63-1.03-3.72-2.1a7.297 7.297 0 0 1-2.17-5.22c0-1.62 1.38-2.94 3.08-2.94s3.08 1.32 3.08 2.94c0 1.07.93 1.94 2.08 1.94s2.08-.87 2.08-1.94c0-3.77-3.25-6.83-7.25-6.83-2.84 0-5.44 1.58-6.61 4.03-.39.81-.59 1.76-.59 2.8 0 .78.07 2.01.67 3.61.1.26-.03.55-.29.64-.26.1-.55-.04-.64-.29a11.14 11.14 0 0 1-.73-3.96c0-1.2.23-2.29.68-3.24 1.33-2.79 4.28-4.6 7.51-4.6 4.55 0 8.25 3.51 8.25 7.83 0 1.62-1.38 2.94-3.08 2.94s-3.08-1.32-3.08-2.94c0-1.07-.93-1.94-2.08-1.94s-2.08.87-2.08 1.94c0 1.71.66 3.31 1.87 4.51.95.94 1.86 1.46 3.27 1.85.27.07.42.35.35.61-.05.23-.26.38-.47.38z',
    copy: 'M15 20H5V7c0-.55-.45-1-1-1s-1 .45-1 1v13c0 1.1.9 2 2 2h10c.55 0 1-.45 1-1s-.45-1-1-1zm5-4V4c0-1.1-.9-2-2-2H9c-1.1 0-2 .9-2 2v12c0 1.1.9 2 2 2h9c1.1 0 2-.9 2-2zm-2 0H9V4h9v12z',
    done: 'M9 16.17 5.53 12.7a.996.996 0 1 0-1.41 1.41l4.18 4.18c.39.39 1.02.39 1.41 0L20.29 7.71a.996.996 0 1 0-1.41-1.41L9 16.17z',
    close: 'M18.3 5.71a.996.996 0 0 0-1.41 0L12 10.59 7.11 5.7A.996.996 0 1 0 5.7 7.11L10.59 12 5.7 16.89a.996.996 0 1 0 1.41 1.41L12 13.41l4.89 4.89a.996.996 0 1 0 1.41-1.41L13.41 12l4.89-4.89c.38-.38.38-1.02 0-1.4z',
  };
  function svg(viewBox, className, ...paths) {
    const el = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
    el.setAttribute('viewBox', viewBox);
    el.setAttribute('class', className);
    el.setAttribute('aria-hidden', 'true');
    for (const d of paths) {
      const path = document.createElementNS('http://www.w3.org/2000/svg', 'path');
      path.setAttribute('d', d);
      el.append(path);
    }
    return el;
  }
  const icon = name => svg('0 0 24 24', `check-icon check-icon-${name}`, icons[name]);
  const still = () => matchMedia('(prefers-reduced-motion: reduce)').matches || document.documentElement.dataset.motion === 'off';

  /* "Check your download": a button that flows open into a sheet over the page, so nothing below it moves. */
  function checksum(files, app) {
    const good = files.filter(({ sha256 }) => /^[0-9a-f]{64}$/.test(sha256));
    if (!good.length) return null;
    const button = make('button', { type: 'button', className: 'release-check' }, icon('print'), 'Check your download');
    button.setAttribute('aria-haspopup', 'dialog');
    button.addEventListener('click', () => openCheck(button, good, app));
    return button;
  }

  /* Two waves, each drawn twice as wide as the sheet and repeating, so they can drift sideways without a seam. */
  function waves() {
    const wave = (y, h) => `M0 ${y}` + `q50 ${-h} 100 0t100 0`.repeat(8) + 'V60H0Z';
    return make('div', { className: 'check-waves' },
      svg('0 0 1600 60', 'check-wave', wave(26, 26)), svg('0 0 1600 60', 'check-wave', wave(38, 20)));
  }
  function drift(dialog) {
    if (still()) return;
    // They slow down and stop within five seconds, so nothing keeps moving beside the codes.
    dialog.querySelectorAll('.check-wave').forEach((el, i) => el.animate(
      { transform: i ? ['translateX(0)', 'translateX(-50%)'] : ['translateX(-50%)', 'translateX(0)'] },
      { duration: 4800, easing: 'cubic-bezier(.15, .6, .3, 1)' }));
  }

  function openCheck(button, files, app) {
    const title = make('h2', { id: 'check-title', textContent: 'Check your download' });
    const shut = make('button', { type: 'button', className: 'check-close' }, icon('close'));
    shut.setAttribute('aria-label', 'Close');
    const dialog = make('dialog', { className: 'check' }, make('div', { className: 'check-inside' },
      make('header', {}, make('div', {}, title, make('p', { textContent: `${app.name}, build ${app.latest.build}` })), shut, waves()),
      make('div', { className: 'check-body' },
        make('p', {}, 'Every file has its own code, called a SHA-256. If the code of your file is the same as the one here, it’s exactly the file we published. ',
          make('a', { href: new URL('help.html#checksum', root).href, textContent: 'How to find your file’s code' })),
        ...files.map(file => sum(file, files.length > 1 && (file === files[0] ? 'For most phones' : 'For every device'), dialogDrift)))));
    function dialogDrift() { drift(dialog); }
    dialog.setAttribute('aria-labelledby', title.id);
    document.body.append(dialog);
    dialog.showModal();

    /* The sheet starts as the button, in its place and at its size, and grows from there. */
    const frames = () => {
      const from = button.getBoundingClientRect();
      const to = dialog.getBoundingClientRect();
      const x = from.x + from.width / 2 - to.x - to.width / 2;
      const y = from.y + from.height / 2 - to.y - to.height / 2;
      const inset = `inset(${Math.max(0, (to.height - from.height) / 2)}px ${Math.max(0, (to.width - from.width) / 2)}px round ${from.height / 2}px)`;
      return [
        { transform: `translate(${x}px, ${y}px)`, clipPath: inset },
        { transform: 'none', clipPath: `inset(0px 0px round ${getComputedStyle(dialog).borderRadius})` },
      ];
    };
    const easing = 'cubic-bezier(.2, 0, 0, 1)';
    if (!still()) {
      dialog.animate(frames(), { duration: 550, easing });
      dialog.animate({ opacity: [0, 1] }, { duration: 550, easing, pseudoElement: '::backdrop' });
      dialog.firstChild.animate({ opacity: [0, 1] }, { duration: 250, delay: 80, fill: 'backwards' });
      drift(dialog);
    }

    let closing = false;
    const close = async () => {
      if (closing) return;
      closing = true;
      if (!still() && button.isConnected) {
        const how = { duration: 300, easing, fill: 'forwards' };
        dialog.firstChild.animate({ opacity: [1, 0] }, { duration: 220, fill: 'forwards' });
        dialog.animate({ opacity: [1, 0] }, { ...how, pseudoElement: '::backdrop' });
        await dialog.animate(frames().reverse(), how).finished.catch(() => {});
      }
      dialog.close();
    };
    shut.addEventListener('click', close);
    dialog.addEventListener('cancel', event => { event.preventDefault(); close(); });
    dialog.addEventListener('click', event => { if (event.target === dialog) close(); });
    dialog.addEventListener('close', () => dialog.remove());
  }

  function sum({ sha256, url }, label, onCopy) {
    const file = url.split('/').pop();
    // In groups of four, which are much easier to compare by eye.
    const code = make('code', {}, ...sha256.match(/.{4}/g).map((four, i) => {
      const group = make('span', { textContent: four });
      group.style.setProperty('--i', i);
      return group;
    }));
    // Selected by hand, it still copies as one unbroken code.
    code.addEventListener('copy', event => {
      if (getSelection().toString().replace(/\s/g, '') !== sha256) return;
      event.clipboardData.setData('text/plain', sha256);
      event.preventDefault();
    });
    const word = make('span', { textContent: 'Copy' });
    const said = make('span', { className: 'check-hidden' });
    said.setAttribute('role', 'status');
    const copy = make('button', { type: 'button', className: 'check-copy' }, icon('copy'), icon('done'), word,
      make('span', { className: 'check-hidden', textContent: ` the code for ${file}` }));
    const box = make('section', { className: 'check-file' },
      make('div', { className: 'check-name' }, make('div', {}, label && make('h3', { textContent: label }), make('p', { textContent: file })), copy, said), code);
    let timer;
    copy.addEventListener('click', async () => {
      let done = true;
      try {
        await navigator.clipboard.writeText(sha256);
      } catch {
        // No clipboard here: select it, ready to copy by hand.
        getSelection().selectAllChildren(code);
        done = false;
      }
      clearTimeout(timer);
      box.classList.toggle('copied', done);
      word.textContent = done ? 'Copied' : 'Selected';
      said.textContent = done ? 'Copied' : 'Selected, ready to copy';
      if (done) onCopy();
      timer = setTimeout(() => { box.classList.remove('copied'); word.textContent = 'Copy'; said.textContent = ''; }, 3000);
    });
    return box;
  }
  function fill(el, app, slug) {
    const { build, date: iso, url } = app.latest;
    if (!ours(url)) return;
    const file = main(app);
    const bytes = file.size;
    const parts = [make('span', { textContent: `Build ${build}` }), when(iso), make('span', { textContent: size(bytes) })];
    if (!list) {
      const more = make('a', { href: new URL(`news.html#${slug}`, root).href, textContent: 'What’s new' });
      more.setAttribute('aria-label', `What’s new in ${app.name}`);
      parts.push(more);
    }
    el.replaceChildren(...parts.flatMap((part, i) => i ? [' · ', part] : [part]));
    el.classList.add('release-line');
    el.hidden = false;
    const every = file !== app.latest && make('p', { className: 'release-every' },
      'This one is for most phones. If it won’t install, ',
      link(url, `get the one for every device (${size(app.latest.size)})`), '.');
    const extra = [every, checksum(every ? [file, app.latest] : [file], app)].filter(Boolean);
    // A paragraph can't hold these, so they go straight after it.
    el.localName === 'p' ? el.after(...extra) : el.append(...extra);
  }

  function show(slug, app) {
    for (const el of lines) if (el.dataset.release === slug) fill(el, app, slug);
    // The links in the page use a file name that always exists; swap in the newest build itself.
    for (const el of document.querySelectorAll('a[data-apk]')) {
      const url = el.dataset.apk === slug && ours(main(app).url);
      if (url) el.href = url;
    }
  }
  /* releases.json can be hours behind, as GitHub runs its schedule when it has time. So the home page asks
     GitHub itself, which already serves this page, and shows anything newer. If that fails, nothing changes. */
  function newest(apps) {
    for (const [slug, app] of Object.entries(apps)) {
      // The repository's address comes from the last known build, so it follows a rename.
      const [, repo] = app.latest.url.match(/^https:\/\/github\.com\/([\w-]+\/[\w-]+)\//) || [];
      if (!repo) continue;
      fetch(`https://api.github.com/repos/${repo}/releases/latest`)
        .then(response => response.ok ? response.json() : null)
        .then(release => {
          const build = Number(/^build-(\d+)$/.exec(release?.tag_name)?.[1]);
          if (!(build > app.latest.build)) return;
          const file = old => {
            const found = old && release.assets.find(a => a.name === old.url.split('/').pop() && a.state === 'uploaded');
            return found && ours(found.browser_download_url)
              && { url: found.browser_download_url, size: found.size, sha256: (found.digest || '').replace(/^sha256:/, '') };
          };
          const every = file(app.latest);
          if (!every) return;
          show(slug, { ...app, latest: { ...every, build, date: release.published_at, page: release.html_url, phone: file(app.latest.phone) } });
        })
        .catch(() => {});
    }
  }

  /* The list on news.html */
  function entry(app, slug, note) {
    const items = make('ul', {}, ...note.items.map(item => make('li', {},
      item.title && make('strong', { textContent: item.body ? `${item.title}:` : item.title }),
      item.title && item.body && ' ',
      item.body && make('span', { textContent: item.body }))));
    const newest = note.build === app.latest.build;
    return make('article', { className: 'news-entry' },
      make('h3', {}, app.name, ' ', make('span', { className: 'news-build', textContent: `build ${note.build}` })),
      items,
      make('p', { className: 'news-links' },
        link(app.latest.url, newest ? `Download ${app.name}` : `Download the newest ${app.name}, build ${app.latest.build}`),
        link(note.page, `Build ${note.build} on GitHub`)));
  }
  function empty(app, slug) {
    const releases = app.latest.page.replace(/releases\/.*/, 'releases/');
    return make('div', { className: 'news-entry' },
      make('p', {}, `No notes for ${app.name} yet. The newest is build ${app.latest.build}, from `, when(app.latest.date), '.'),
      make('p', { className: 'news-links' },
        link(app.latest.url, `Download ${app.name}`), link(releases, `Every ${app.name} build on GitHub`)));
  }
  function news(apps) {
    const slugs = Object.keys(apps);
    const all = slugs
      .flatMap(slug => apps[slug].notes.map(note => ({ slug, note })))
      .sort((a, b) => b.note.date.localeCompare(a.note.date));
    const status = document.getElementById('news-status');
    const buttons = [...document.querySelectorAll('[data-filter]')];
    const wanted = () => { const slug = location.hash.slice(1); return Object.hasOwn(apps, slug) ? slug : ''; };

    function show(announce) {
      const slug = wanted();
      for (const button of buttons) button.setAttribute('aria-pressed', String(button.dataset.filter === slug));
      const shown = all.filter(one => !slug || one.slug === slug);
      const out = [];
      let day = null, group = null;
      for (const one of shown) {
        if (date(one.note.date) !== day) {
          day = date(one.note.date);
          group = make('section', {}, make('h2', {}, when(one.note.date)));
          out.push(group);
        }
        group.append(entry(apps[one.slug], one.slug, one.note));
      }
      if (!shown.length && slug) out.push(empty(apps[slug], slug));
      list.replaceChildren(...out);
      if (announce) {
        status.textContent = `${shown.length} ${shown.length === 1 ? 'update' : 'updates'} for ${slug ? apps[slug].name : 'every app'}`;
      }
    }
    for (const button of buttons) button.addEventListener('click', () => {
      // Not location.hash: choosing a filter shouldn't fill up the Back button.
      history.replaceState(null, '', button.dataset.filter ? `#${button.dataset.filter}` : location.pathname + location.search);
      show(true);
    });
    addEventListener('hashchange', () => show(true));
    show(false);
    document.getElementById('news-filter').hidden = false;
  }

  fetch(new URL('releases.json', root), { cache: 'no-cache' })
    .then(response => { if (!response.ok) throw new Error(response.status); return response.json(); })
    .then(apps => {
      for (const slug of Object.keys(apps)) show(slug, apps[slug]);
      if (list) news(apps);
      else newest(apps);
    })
    .catch(error => console.warn('Couldn’t load the newest builds.', error));
})();

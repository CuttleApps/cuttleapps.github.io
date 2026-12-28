(() => {
  const root = document.documentElement;
  // Progressive enhancement only: navigation itself is ordinary HTML anchors.
  const menu = document.querySelector('.mobile-menu');
  menu?.querySelectorAll('a').forEach(link => link.addEventListener('click', () => { menu.open = false; }));
  menu?.addEventListener('keydown', event => {
    if (event.key === 'Escape') { menu.open = false; menu.querySelector('summary').focus(); }
  });
  // Mark the part of the page being read in the rail.
  const rail = new Map([...document.querySelectorAll('.rail nav a[href^="#"]')].map(link => [link.hash.slice(1), link]));
  if (rail.size && 'IntersectionObserver' in window) {
    const reading = new IntersectionObserver(entries => {
      for (const { target, isIntersecting } of entries) {
        if (isIntersecting) rail.get(target.id).setAttribute('aria-current', 'true');
        else rail.get(target.id).removeAttribute('aria-current');
      }
    }, { rootMargin: '-45% 0px -55%' });
    for (const id of rail.keys()) reading.observe(document.getElementById(id));
  }
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const button = document.getElementById('motion-toggle');
  let choice = null;
  try { choice = localStorage.getItem('shoal-motion'); } catch {}
  const cleanups = new Set();
  const canAnimate = () => root.dataset.motion !== 'off' && !reduced.matches;
  function clearEffects() { cleanups.forEach(fn => fn()); }
  function apply() {
    const enabled = !reduced.matches && choice !== 'off';
    root.dataset.motion = enabled ? 'on' : 'off';
    button.setAttribute('aria-pressed', String(enabled));
    button.disabled = reduced.matches;
    button.textContent = reduced.matches ? 'Reduced motion' : enabled ? 'Pause animations' : 'Play animations';
    if (!enabled) clearEffects();
  }
  button.addEventListener('click', () => {
    choice = root.dataset.motion === 'off' ? 'on' : 'off';
    try { localStorage.setItem('shoal-motion', choice); } catch {}
    apply();
  });
  reduced.addEventListener('change', apply);
  apply();
  // Screens and icons spring into place the first time they're scrolled to. They only wait out of place
  // while they're below the window, and never if animations are off.
  const spring = CSS.supports('animation-timing-function', 'linear(0, 1)')
    ? 'linear(0, .009, .035, .141, .281, .723, .938, 1.017, 1.041, 1.036, 1.014, 1.004, .999, 1)' : 'cubic-bezier(.2, 0, 0, 1)';
  if (canAnimate() && 'IntersectionObserver' in window) {
    const arriving = new IntersectionObserver(entries => {
      for (const { target, isIntersecting } of entries) {
        if (!isIntersecting) continue;
        arriving.unobserve(target);
        waiting.get(target).forEach(move => move.play());
      }
    }, { rootMargin: '0px 0px -18%' });
    const waiting = new Map();
    for (const panel of document.querySelectorAll('.phones, .crop, .app-copy')) {
      if (panel.getBoundingClientRect().top < innerHeight) continue;
      const icon = panel.matches('.app-copy');
      const moves = [...panel.querySelectorAll(icon ? '.icon-source' : '.phone .scr')].map((el, i) => {
        const move = el.animate(
          { transform: [icon ? 'scale(.3) rotate(-90deg)' : `translateY(${45 + i * 20}%)`, 'none'] },
          { duration: icon ? 900 : 1000 + i * 150, easing: spring, fill: 'backwards' });
        move.pause();
        cleanups.add(() => move.finish());
        return move;
      });
      waiting.set(panel, moves);
      arriving.observe(panel);
    }
  }
})();

// Clams on the sea floor: one for each person following us on GitHub.
(async () => {
  const section = document.getElementById('clams');
  const bed = document.getElementById('clam-bed');
  if (!section || !bed) return;
  const MOST = 200;
  let people = [];
  try {
    const response = await fetch('followers.json', { cache: 'no-cache' });
    if (!response.ok) return;
    people = await response.json();
  } catch { return; }
  if (!Array.isArray(people)) return;
  // Only GitHub's own addresses: this file decides where links and pictures point.
  people = people.filter(p => p && typeof p.login === 'string'
    && /^https:\/\/github\.com\/[\w.-]+$/.test(p.url) && /^https:\/\/avatars\.githubusercontent\.com\//.test(p.avatar));
  if (!people.length) return;

  // One shell, in two halves with the pearl between them. The colours come from ocean.css.
  const SHELLS = `<svg class="clam-sprite" aria-hidden="true" focusable="false">
    <symbol id="clam-lid" viewBox="0 0 160 150"><path class="clam-outside" d="M18.3 93.5A14.4 14.4 0 0 1 26.3 69.0A14.4 14.4 0 0 1 43.6 49.8A14.4 14.4 0 0 1 67.1 39.4A14.4 14.4 0 0 1 92.9 39.4A14.4 14.4 0 0 1 116.4 49.8A14.4 14.4 0 0 1 133.7 69.0A14.4 14.4 0 0 1 141.7 93.5Q122 112 80 112Q38 112 18.3 93.5z"/><path class="clam-inside" d="M27.3 94.5A12.3 12.3 0 0 1 34.1 73.5A12.3 12.3 0 0 1 48.8 57.1A12.3 12.3 0 0 1 69.0 48.2A12.3 12.3 0 0 1 91.0 48.2A12.3 12.3 0 0 1 111.2 57.1A12.3 12.3 0 0 1 125.9 73.5A12.3 12.3 0 0 1 132.7 94.5Q116 108 80 108Q44 108 27.3 94.5z"/><path class="clam-rib" d="M59.2 88.0L38.4 76.0M65.9 80.6L51.8 61.2M75.0 76.5L70.0 53.0M85.0 76.5L90.0 53.0M94.1 80.6L108.2 61.2M100.8 88.0L121.6 76.0"/></symbol>
    <symbol id="clam-bowl" viewBox="0 0 160 150"><path class="clam-outside" d="M14 97Q23.4 87 32.9 97Q42.3 87 51.7 97Q61.1 87 70.6 97Q80.0 87 89.4 97Q98.9 87 108.3 97Q117.7 87 127.1 97Q136.6 87 146.0 97C144 126 116 143 80 143C44 143 16 126 14 97z"/><path class="clam-rib" d="M64.0 133.6Q42.3 121.1 36.2 103M70.4 134.2Q57.4 121.4 53.7 103M76.8 134.7Q72.5 121.8 71.2 103M83.2 134.7Q87.5 121.8 88.8 103M89.6 134.2Q102.6 121.4 106.3 103M96.0 133.6Q117.7 121.1 123.8 103"/></symbol></svg>`;
  function seeded(text) {
    let h = 2166136261;
    for (const c of text) h = Math.imul(h ^ c.codePointAt(0), 16777619);
    return () => { h = Math.imul(h ^ (h >>> 15), 2246822507) ^ Math.imul(h ^ (h >>> 13), 3266489909); return ((h ^= h >>> 16) >>> 0) / 4294967296; };
  }
  function alignName(link) {
    const name = link.querySelector('.clam-name');
    name.style.setProperty('--name-shift', '0px');
    const bounds = name.getBoundingClientRect();
    const shift = Math.max(8 - bounds.left, Math.min(0, document.documentElement.clientWidth - 8 - bounds.right));
    name.style.setProperty('--name-shift', `${shift}px`);
  }
  bed.insertAdjacentHTML('beforebegin', SHELLS);
  function half(name) {
    const holder = document.createElement('span');
    holder.className = `clam-${name}`;
    holder.innerHTML = `<svg viewBox="0 0 160 150" aria-hidden="true" focusable="false"><use href="#clam-${name}"/></svg>`;
    return holder;
  }
  // Each person's clam always has the same size, tilt and colour, and breathes in its own time.
  const clams = people.slice(0, MOST).map(person => {
    const random = seeded(person.login);
    const link = document.createElement('a');
    link.className = `clam ${['leaf', 'coral', 'sun'][Math.floor(random() * 3)]}`;
    link.href = person.url;
    link.setAttribute('aria-label', `${person.login} on GitHub`);
    link.style.setProperty('--size', (.86 + random() * .28).toFixed(2));
    link.style.setProperty('--tilt', `${(random() * 12 - 6).toFixed(1)}deg`);
    link.style.setProperty('--sink', `${Math.round(random() * 14)}px`);
    link.style.setProperty('--wait', `${(-random() * 6).toFixed(2)}s`);
    const pearl = document.createElement('span');
    pearl.className = 'clam-pearl';
    pearl.setAttribute('aria-hidden', 'true');
    const face = new Image();
    face.src = `${person.avatar}${person.avatar.includes('?') ? '&' : '?'}s=160`;
    face.alt = '';
    face.width = face.height = 80;
    face.loading = 'lazy';
    face.decoding = 'async';
    face.referrerPolicy = 'no-referrer';
    face.addEventListener('error', () => { face.hidden = true; });
    pearl.append(face);
    const name = document.createElement('span');
    name.className = 'clam-name';
    name.textContent = person.login;
    const shell = document.createElement('span');
    shell.className = 'clam-shell';
    shell.append(half('lid'), pearl, half('bowl'));
    link.append(shell, name);
    link.addEventListener('pointerenter', () => alignName(link));
    link.addEventListener('focus', () => alignName(link));
    bed.append(link);
    return link;
  });
  if (people.length > MOST) {
    const more = document.createElement('a');
    more.className = 'clam-more';
    more.href = 'https://github.com/orgs/CuttleApps/followers';
    more.textContent = `and ${people.length - MOST} more`;
    bed.append(more);
  }
  const note = document.getElementById('clams-title');
  note.textContent = people.length === 1 ? 'One pearl on our sea floor. ' : `${people.length} pearls on our sea floor. `;
  const join = document.createElement('a');
  join.href = 'https://github.com/CuttleApps';
  join.textContent = 'Follow us on GitHub to add yours';
  note.append(join);
  section.hidden = false;
  window.addEventListener('resize', () => {
    bed.querySelectorAll('.clam:hover, .clam:focus').forEach(alignName);
  });

  // They open one after another when they're first scrolled to.
  if (!('IntersectionObserver' in window)) return;
  clams.forEach(clam => clam.classList.add('shut'));
  const opening = new IntersectionObserver(entries => {
    entries.filter(entry => entry.isIntersecting).forEach(({ target }, i) => {
      opening.unobserve(target);
      setTimeout(() => target.classList.remove('shut'), 150 + Math.min(i, 12) * 110);
    });
  }, { threshold: .4 });
  clams.forEach(clam => opening.observe(clam));
})();

// The QR code grows out of its place to the middle of the window, and goes back with a click or Escape.
(() => {
  const small = document.querySelector('.qr-open');
  small?.addEventListener('click', () => {
    const dialog = document.createElement('dialog');
    dialog.className = 'qr-big';
    dialog.setAttribute('aria-label', 'QR code');
    const button = document.createElement('button');
    button.type = 'button';
    button.setAttribute('aria-label', 'Close the QR code');
    const code = small.querySelector('svg').cloneNode(true);
    button.append(code);
    dialog.append(button);
    const logo = svg => svg.getAnimations({ subtree: true }).filter(a => /^qr-/.test(a.animationName));
    const times = logo(small.querySelector('svg')).map(a => a.currentTime);
    document.body.append(dialog);
    dialog.showModal();
    logo(code).forEach((a, i) => { a.currentTime = times[i] ?? 0; }); // so the logo carries on where it was
    small.setAttribute('aria-expanded', 'true');
    const still = window.shoalTheme.still();
    const place = () => {
      const from = small.getBoundingClientRect(), to = dialog.getBoundingClientRect();
      const x = from.x + from.width / 2 - to.x - to.width / 2, y = from.y + from.height / 2 - to.y - to.height / 2;
      return `translate(${x}px, ${y}px) scale(${from.width / to.width})`;
    };
    if (!still) {
      dialog.animate({ transform: [place(), 'none'] }, { duration: 650, easing: 'cubic-bezier(.3, 1.25, .5, 1)' });
      dialog.animate({ opacity: [0, 1] }, { duration: 400, pseudoElement: '::backdrop' });
    }
    let closing = false;
    async function close() {
      if (closing) return;
      closing = true;
      if (!still) {
        const how = { duration: 380, easing: 'cubic-bezier(.2, 0, 0, 1)', fill: 'forwards' };
        dialog.animate({ opacity: [1, 0] }, { ...how, pseudoElement: '::backdrop' });
        await dialog.animate({ transform: ['none', place()] }, how).finished.catch(() => {});
      }
      small.removeAttribute('aria-expanded');
      dialog.close();
    }
    dialog.addEventListener('click', close);
    dialog.addEventListener('cancel', event => { event.preventDefault(); close(); });
    dialog.addEventListener('close', () => { small.removeAttribute('aria-expanded'); dialog.remove(); small.focus({ preventScroll: true }); });
  });
})();

// The drawn phones show this device's own time, date, battery and connection. It all stays in this page.
(() => {
  const all = selector => document.querySelectorAll(selector);
  const put = (selector, text) => all(selector).forEach(el => { if (el.textContent !== text) el.textContent = text; });
  const clock = new Intl.DateTimeFormat(undefined, { hour: 'numeric', minute: '2-digit' });
  const day = new Intl.DateTimeFormat('en-GB', { dateStyle: 'long' });
  let timer;
  function tell() {
    const now = new Date();
    // Like Android's status bar, without "am" or "pm".
    put('.scn .now', clock.formatToParts(now).filter(part => part.type !== 'dayPeriod').map(part => part.value).join('').trim());
    put('.scn .today', day.format(now));
    clearTimeout(timer);
    if (!document.hidden) timer = setTimeout(tell, 60000 - now % 60000 + 50);
  }
  document.addEventListener('visibilitychange', tell);
  tell();

  const faint = (id, off) => document.getElementById(id).setAttribute('opacity', off ? .3 : 1);
  const link = navigator.connection;
  function signal() {
    let bars = 3;
    if (link?.effectiveType) bars = { 'slow-2g': 1, '2g': 1, '3g': 2 }[link.effectiveType] ?? (link.downlink < 3 ? 2 : 3);
    if (!navigator.onLine) bars = 0;
    const mobile = link?.type === 'cellular';
    [1, 2, 3].forEach(bar => { faint(`wifi-${bar}`, mobile || bars < bar); faint(`signal-${bar}`, (mobile || !bars) && bars < bar); });
  }
  signal();
  link?.addEventListener?.('change', signal);
  addEventListener('online', signal);
  addEventListener('offline', signal);

  // Only Chromium browsers share the battery level. Elsewhere it stays full.
  navigator.getBattery?.().then(battery => {
    function charge() {
      const height = 20 * battery.level;
      const fill = document.getElementById('battery-fill');
      fill.setAttribute('y', 22 - height);
      fill.setAttribute('height', height);
      document.getElementById('battery-bolt').setAttribute('visibility', battery.charging && battery.level < 1 ? 'visible' : 'hidden');
    }
    charge();
    battery.addEventListener('levelchange', charge);
    battery.addEventListener('chargingchange', charge);
  }).catch(() => {});
})();

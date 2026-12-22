/* Public and private portals share this read-only view. All data stays with the caller. */
(() => {
  'use strict';
  const labels = {
    tree: ['淘汰签表', 'Tournament bracket', 'Turnierbaum'],
    left: ['左侧', 'Left', 'Links'],
    right: ['右侧', 'Right', 'Rechts'],
    centre: ['决赛区', 'Finals', 'Finalspiele'],
    fit: ['全览', 'Fit', 'Übersicht'],
    plus: ['放大', 'Zoom in', 'Vergrößern'],
    minus: ['缩小', 'Zoom out', 'Verkleinern'],
    champion: ['冠军', 'Champion', 'Turniersieger'],
    final: ['决赛', 'Final', 'Finale'],
    third: ['三四名赛', 'Third place', 'Platz 3'],
    semifinal: ['半决赛', 'Semi-finals', 'Halbfinale'],
    quarterfinal: ['八强', 'Quarter-finals', 'Viertelfinale'],
    round16: ['十六强', 'Round of 16', 'Achtelfinale'],
    pending: ['待定', 'TBD', 'Offen'],
    bye: ['轮空', 'Bye', 'Freilos'],
    scheduled: ['待开赛', 'Scheduled', 'Angesetzt'],
    running: ['直播', 'Live', 'Live'],
    replay: ['回放', 'Replay', 'Wiederholung'],
    held: ['直播暂停', 'Live paused', 'Live pausiert'],
    paused: ['暂停', 'Paused', 'Pausiert'],
    queued: ['准备中', 'Starting', 'Startet'],
    failed: ['中断', 'Interrupted', 'Unterbrochen'],
    finished: ['已结束', 'Finished', 'Beendet'],
    forfeit: ['弃权判定', 'Forfeit', 'Aufgabe'],
    through: ['已晋级', 'Advanced', 'Weiter']
  };
  const instances = new WeakMap();
  const element = (tag, cls, text) => {
    const el = document.createElement(tag);
    if (cls) el.className = cls;
    if (text != null) el.textContent = text;
    return el;
  };
  const svg = tag => document.createElementNS('http://www.w3.org/2000/svg', tag);
  const key = (round, slot) => round + '-' + slot;
  const sides = ['red', 'blue'];
  const opposite = colour => colour === 'red' ? 'blue' : 'red';
  const bye = m => m && (m.reason === 'bye' || (!m.blue_id && m.blue === 'BYE'));
  const won = m => m?.status === 'finished' && sides.includes(m.winner) ? m.winner : null;
  function team(m, side) {
    if (!m?.[side] || (side === 'blue' && bye(m))) return null;
    return {name: String(m[side]), id: String(m[side + '_id'] || m[side])};
  }
  function result(m, loser = false) {
    const win = won(m);
    return win ? team(m, loser ? opposite(win) : win) : null;
  }
  function extent(size, games) {
    if ([2, 4, 8, 16, 32, 64].includes(+size)) return +size;
    const first = games.filter(m => +m.round === 1);
    return [1, 2, 4, 8, 16, 32].includes(first.length) ? first.length * 2 : 16;
  }
  function render(root, {matches = [], lang = 'zh', size = 16, champion = null, teams = [], assetOrigin = location.origin, onMatch} = {}) {
    const games = matches.filter(m => m.kind === 'official');
    const logos = new Map();
    for (const entry of teams || []) {
      const url = entry.icon_url;
      if (typeof url !== 'string') continue;
      if (/^\/badge-[1-6]\.svg$/.test(url)) logos.set(String(entry.id), '.'+url);
      else if (/^\/api\/public\/icons\/[a-zA-Z0-9_-]+\/[a-f0-9]{64}\.webp$/.test(url)
               && (assetOrigin === location.origin || /^https:\/\/[\w.-]+(:\d+)?$/.test(assetOrigin))) {
        logos.set(String(entry.id), assetOrigin+url);
      }
    }
    const count = extent(size, games);
    const rounds = Math.log2(count);
    const language = /^de/i.test(lang) ? 2 : /^en/i.test(lang) ? 1 : 0;
    const t = id => labels[id][language];
    const records = new Map(games.map(m => [key(+m.round, +m.slot), m]));
    const old = instances.get(root);
    old?.observer?.disconnect();
    const previous = old?.count === count ? old : null;
    const focus = root.contains(document.activeElement) && document.activeElement.dataset.ktFocus;
    const host = element('section', 'kt');
    host.setAttribute('aria-label', t('tree'));
    host.lang = ['zh-CN', 'en', 'de'][language];
    const tools = element('div', 'kt-tools');
    const view = element('div', 'kt-view');
    view.tabIndex = 0;
    view.dataset.ktFocus = 'viewport';
    view.setAttribute('role', 'region');
    view.setAttribute('aria-label', t('tree'));
    const space = element('div', 'kt-space');
    const board = element('div', 'kt-board');
    const lines = svg('svg');
    lines.setAttribute('aria-hidden', 'true');
    board.append(lines);
    space.append(board);
    view.append(space);
    host.append(tools, view);
    const layout = {count, view, zoom: previous?.zoom ?? null, arrivals: new Map()};
    instances.set(root, layout);

    const cardW = 164, cardH = 104, centreW = 212, gap = 36, margin = 18;
    const width = 2 * (margin + (rounds - 1) * (cardW + gap)) + centreW;
    const height = Math.max(528, 72 + 136 * count / 4);
    const cx = width / 2, cy = height / 2 + 14;
    const positions = new Map();
    const byTeam = new Map();
    board.style.width = width + 'px';
    board.style.height = height + 'px';
    lines.setAttribute('width', width);
    lines.setAttribute('height', height);

    function place(el, x, y, w, h) {
      Object.assign(el.style, {left: x + 'px', top: y + 'px', width: w + 'px', height: h + 'px'});
      board.append(el);
    }
    function trace(el, who) {
      if (!who) return;
      if (!byTeam.has(who.id)) byTeam.set(who.id, []);
      byTeam.get(who.id).push(el);
      el.dataset.ktTeam = who.id;
    }
    function entered(el, location, who) {
      if (!who) return;
      trace(el, who);
      layout.arrivals.set(location, who.id);
      if (previous && previous.arrivals.get(location) !== who.id) el.classList.add('kt-enter');
    }
    function wire(d, who, bronze, destination) {
      const path = svg('path');
      path.setAttribute('d', d);
      if (who) path.classList.add('kt-made');
      if (bronze) path.classList.add('kt-bronze');
      lines.append(path);
      entered(path, destination + '-edge', who);
    }
    const rowY = (p, row) => p.y + (row ? 84 : 47);
    function connect(from, dest, index, who, bronze, location) {
      const right = from.x > dest.x;
      const x1 = from.x + (right ? 0 : from.w), x2 = dest.x + (right ? dest.w : 0);
      const y1 = from.y + 60, y2 = rowY(dest, index);
      // Consolation paths leave the bottom of each semi-final, away from the gold paths.
      const route = bronze
        ? 'M' + (from.x + from.w / 2) + ' ' + (from.y + cardH) + 'V' + y2 + 'H' + x2
        : 'M' + x1 + ' ' + y1 + 'H' + (x1 + x2) / 2 + 'V' + y2 + 'H' + x2;
      wire(route, who, bronze, location);
    }
    function fixture(round, slot, x, y, w, caption, bronze = false) {
      const address = key(round, slot), m = records.get(address);
      const p = {x, y, w};
      positions.set(address, p);
      const live = m?.status === 'running';
      const stream = live || m?.status === 'paused';
      const forfeit = m?.status === 'finished' && m.reason === 'forfeit';
      const replay = !forfeit && m?.status === 'finished' && !!m.can_replay;
      const clickable = !bye(m) && (stream || replay) && typeof onMatch === 'function';
      const card = element(clickable ? 'button' : 'div', 'kt-card');
      card.dataset.ktSlot = address;
      card.dataset.ktRole = bronze ? 'third' : round === rounds ? 'final' : 'match';
      if (clickable) {
        card.type = 'button';
        card.dataset.ktFocus = address;
        card.addEventListener('click', () => onMatch(m));
      }
      if (live) card.classList.add('kt-live');
      if (won(m)) card.classList.add('kt-done');
      if (!m) card.classList.add('kt-waiting');
      const label = element('span', 'kt-cap');
      label.append(element('span', '', round === rounds ? caption : String(slot).padStart(2, '0')));
      const status = forfeit ? 'forfeit'
        : clickable && replay ? 'replay'
        : clickable && !live ? 'held'
        : won(m) ? (round === rounds ? 'finished' : 'through')
        : m?.status === 'waiting' ? 'queued'
        : ['scheduled','running','paused','queued','failed'].includes(m?.status) ? m.status : 'pending';
      label.append(element('span', 'kt-state', t(status)));
      if (clickable) card.dataset.ktWatch = replay ? 'replay' : 'live';
      card.append(label);
      const names = [];
      const scores = m && !forfeit && !bye(m) && (won(m) || live || m.status === 'paused' || m.elapsed > 0);
      for (const [index, colour] of sides.entries()) {
        const location = address + '-' + colour;
        // The API creates a match only once both teams have qualified. Show each
        // confirmed winner (or semi-final loser) as soon as that team is known.
        const sourceKey = key(round - 1, bronze ? index + 1 : (slot - 1) * 2 + index + 1);
        const source = positions.get(sourceKey);
        const qualifier = result(records.get(sourceKey), bronze);
        const who = team(m, colour) || (!m ? qualifier : null);
        if (source) connect(source, p, index, qualifier, bronze, location);
        const walkover = index === 1 && bye(m);
        const text = who?.name || (walkover ? t('bye') : '—');
        const row = element('span', 'kt-row');
        if (who) entered(row, location, who);
        else row.classList.add('kt-blank');
        if (won(m) && who) row.classList.add(won(m) === colour ? 'kt-won' : 'kt-lost');
        const score = scores && Number.isInteger(m.scores?.[colour]) ? String(m.scores[colour]) : '';
        row.append(element('i', who ? 'kt-' + colour : ''));
        const logo = logos.get(who?.id);
        if (logo) {
          const img = element('img', 'kt-badge');
          img.alt = ''; img.referrerPolicy = 'no-referrer';
          img.addEventListener('error', () => img.remove(), {once: true});
          img.src = logo;
          row.append(img);
        }
        row.append(element('span', 'kt-name', text));
        if (score) row.append(element('b', 'kt-score', score));
        row.title = text;
        names.push((who || walkover ? text : t('pending')) + (score ? ' ' + score : ''));
        card.append(row);
      }
      const title = [caption, ...names, t(status)].join(' · ');
      card.setAttribute('aria-label', title);
      card.title = title;
      place(card, x, y, w, cardH);
    }
    for (let round = 1; round < rounds; round++) {
      const slots = count / 2 ** round, rows = slots / 2;
      const label = ({2:'semifinal',4:'quarterfinal',8:'round16'})[slots];
      const caption = label ? t(label) : String(slots * 2);
      const x = margin + (round - 1) * (cardW + gap);
      const xs = [x, width - x - cardW];
      for (const pos of xs) place(element('div', 'kt-round', caption), pos, 18, cardW, 26);
      for (let slot = 1; slot <= slots; slot++) {
        const row = (slot - 1) % rows;
        const y = cy + ((row + 0.5) / rows - 0.5) * (height - 72) - cardH / 2;
        fixture(round, slot, xs[slot > rows ? 1 : 0], y, cardW, caption);
      }
    }
    const centralX = cx - centreW / 2;
    const finalY = cy - 102;
    fixture(rounds, 1, centralX, finalY, centreW, t('final'));
    if (count >= 4) fixture(rounds, 2, centralX, cy + 92, centreW, t('third'), true);
    const winner = result(records.get(key(rounds, 1)));
    const first = champion ? {name: String(champion), id: winner?.id || String(champion)} : winner;
    const crown = element('div', 'kt-crown');
    const trophy = svg('svg'), icon = svg('path');
    trophy.setAttribute('viewBox', '0 0 28 28');
    trophy.setAttribute('aria-hidden', 'true');
    icon.setAttribute('d', 'M7 4h14v7a7 7 0 0 1-14 0ZM7 6H3v3a5 5 0 0 0 5 5M21 6h4v3a5 5 0 0 1-5 5M14 18v6M9 24h10');
    trophy.append(icon);
    const heading = element('span', '', t('champion'));
    heading.prepend(trophy);
    crown.append(heading, element('strong', '', first?.name || t('pending')));
    if (first) crown.title = first.name;
    entered(crown, 'champion', first);
    place(crown, centralX, finalY - 121, centreW, 85);
    wire('M' + cx + ' ' + finalY + 'V' + (finalY - 36), first, false, 'champion');

    let highlighted = [];
    function highlight(id) {
      for (const item of highlighted) item.classList.remove('kt-lit');
      highlighted = byTeam.get(id) || [];
      for (const item of highlighted) item.classList.add('kt-lit');
    }
    board.addEventListener('pointerover', e => {
      const path = e.target.closest('[data-kt-team]');
      highlight(path?.dataset.ktTeam);
    });
    board.addEventListener('pointerleave', () => highlight(null));
    board.addEventListener('focusin', e => {
      const row = e.target.querySelector('.kt-won') || e.target.querySelector('[data-kt-team]');
      highlight(row?.dataset.ktTeam);
    });
    board.addEventListener('focusout', () => highlight(null));

    const control = (name, text, execute) => {
      const button = element('button', 'kt-control', text);
      button.type = 'button';
      button.setAttribute('aria-label', t(name));
      button.title = t(name);
      button.dataset.ktFocus = name;
      button.addEventListener('click', execute);
      tools.append(button);
      return button;
    };
    let scale = 1;
    const min = () => Math.min(1, (view.clientWidth || width) / width);
    const position = () => (view.scrollLeft + view.clientWidth / 2) / (width * scale);
    // Choose complete columns instead of clipping text at both edges. Phones
    // open on the two central matches; each wing button frames its outer rounds.
    function framed(wing) {
      const available = view.clientWidth || width;
      if (available >= width * 0.78) return Math.min(1, available / width);
      for (let depth = rounds - 1; depth > 0; depth--) {
        const visible = (cardW + gap) * depth;
        const target = wing ? visible - gap + 2 * margin : centreW + 2 * (visible + margin);
        if (available >= target * 0.78) return Math.min(1.65, available / target);
      }
      return Math.min(1.65, available / (centreW + 2 * gap - 4));
    }
    function resize(fraction = 0.5) {
      const fit = min();
      const requested = typeof layout.zoom === 'number' ? layout.zoom : framed(layout.zoom === 'wing');
      scale = layout.zoom === 'fit' ? fit : Math.max(fit, Math.min(1.65, requested));
      board.style.transform = 'scale(' + scale + ')';
      space.style.width = width * scale + 'px';
      space.style.height = height * scale + 'px';
      view.scrollLeft = width * scale * fraction - view.clientWidth / 2;
      layout.scale = scale;
      host.classList.toggle('kt-overflow', scale > fit + 0.001);
      minus.disabled = scale <= fit + 0.001;
      plus.disabled = scale >= 1.649;
    }
    function zoom(amount) {
      const focus = position();
      layout.zoom = Math.max(min(), Math.min(1.65, scale + amount));
      resize(focus);
    }
    for (const [name, point] of [['left', 0], ['centre', 0.5], ['right', 1]]) {
      control(name, t(name), () => {
        layout.zoom = min() >= 0.78 ? scale : name === 'centre' ? null : 'wing';
        resize(point);
      }).classList.add('kt-pan');
    }
    const minus = control('minus', '−', () => zoom(-0.18));
    control('fit', t('fit'), () => { layout.zoom = 'fit'; resize(); });
    const plus = control('plus', '+', () => zoom(0.18));
    // Use native touch scrolling. On a desktop, dragging anywhere on the board
    // also pans it. Do not turn the end of a drag into a match click.
    let drag = null, moved = false;
    view.addEventListener('pointerdown', e => {
      moved = false;
      if (e.pointerType === 'mouse' && e.button === 0) drag = {x:e.clientX, left:view.scrollLeft};
    });
    view.addEventListener('pointermove', e => {
      if (!drag || !e.buttons) return;
      if (!moved && Math.abs(e.clientX - drag.x) > 5) {
        moved = true;
        view.setPointerCapture(e.pointerId);
      }
      if (moved) view.scrollLeft = drag.left + drag.x - e.clientX;
    });
    for (const name of ['pointercancel', 'pointerup']) view.addEventListener(name, () => { drag = null; });
    view.addEventListener('click', e => {
      if (moved && e.detail) { e.stopPropagation(); moved = false; }
    }, true);
    const offset = previous?.centre?.() ?? 0.5;
    root.replaceChildren(host);
    resize(offset);
    layout.centre = position;
    if (focus) {
      const target = [...root.querySelectorAll('[data-kt-focus]')].find(el => el.dataset.ktFocus === focus);
      target?.focus({preventScroll:true});
    }
    if (typeof ResizeObserver === 'function') {
      let last = view.clientWidth;
      layout.observer = new ResizeObserver(() => {
        if (view.clientWidth === last) return;
        const centre = last ? (view.scrollLeft + last / 2) / (width * scale) : 0.5;
        last = view.clientWidth;
        resize(centre);
      });
      layout.observer.observe(view);
    }
  }
  window.KinetikTree = Object.freeze({render});
})();

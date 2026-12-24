(() => {
  'use strict';
  const groups = ['A', 'B', 'C', 'D'];
  const text = {
    group: ['小组赛', 'Group stage', 'Gruppenphase'],
    knockout: ['淘汰赛', 'Knockout stage', 'K.-o.-Runde'],
    draw: ['待抽签', 'Draw pending', 'Auslosung steht aus'],
    rank: ['名次', 'Rank', 'Platz'], team: ['队伍', 'Team', 'Team'],
    played: ['赛', 'P', 'Sp'], won: ['胜', 'W', 'S'], tied: ['平', 'D', 'U'], lost: ['负', 'L', 'N'],
    goals: ['进 / 失', 'GF / GA', 'Tore'], gd: ['净胜', 'GD', 'Diff.'], pts: ['积分', 'Pts', 'Pkt.'],
    advance: ['前两名晋级八强', 'Top two advance to the quarter-finals', 'Die ersten zwei erreichen das Viertelfinale'],
    through: ['晋级', 'Qualified', 'Weiter'], lots: ['待抽签决出名次', 'Tie awaiting draw', 'Losentscheid ausstehend'],
    live: ['直播', 'Live', 'Live'], replay: ['回放', 'Replay', 'Replay'],
    qf: ['四分之一决赛', 'Quarter-finals', 'Viertelfinale'],
    sf: ['半决赛', 'Semi-finals', 'Halbfinale'],
    F: ['决赛', 'Final', 'Finale'], P3: ['季军赛', 'Third place', 'Platz 3'],
    champion: ['冠军', 'Champion', 'Turniersieger'],
    winner: ['胜者', 'Winner', 'Sieger'], loser: ['负者', 'Loser', 'Verlierer'],
    pending: ['待定', 'TBD', 'Offen'], decision: ['决胜', 'Tiebreak', 'Entscheidung'],
    done: ['已结束', 'Finished', 'Beendet'], schedule: ['赛程', 'Fixtures', 'Spielplan']
  };
  function el(tag, cls, label) {
    const result = document.createElement(tag);
    if (cls) result.className = cls;
    if (label != null) result.textContent = label;
    return result;
  }
  function watch(url) {
    if (typeof url !== 'string' || !/^https:\/\/[^/\s\\]/i.test(url)) return;
    try {
      const target = new URL(url);
      if (target.username || target.password || !target.hostname.includes('.')) return;
      return target.href;
    } catch { return; }
  }
  function game(data, id, teams, placeholders, knockout = false) {
    const g = {id, teams, placeholders};
    const input = data.matches?.[id];
    if (!teams.every(Boolean) || !Array.isArray(input?.teams) ||
        !teams.every((n,i) => input.teams[i] === n)) return g;
    const scores = input.score;
    if (Array.isArray(scores) && scores.length === 2 &&
        scores.every(n => Number.isSafeInteger(n) && n >= 0 && n < 1000)) g.score = scores;
    if (input.live === true) g.live = true;
    else if (g.score && (input.live == null || input.live === false)) {
      const [a,b] = scores;
      if (a !== b) g.winner = teams[Number(a < b)];
      else if (knockout && teams.includes(input.winner)) {
        g.winner = input.winner;
        g.decided = true;
      }
      g.done = !knockout || !!g.winner;
      if (g.winner) g.loser = teams.find(n => n !== g.winner);
    } else delete g.score;
    if (g.live || g.done) g.url = watch(input.url);
    return g;
  }
  function stats(teams, games) {
    const map = new Map(teams.map(name => [name, {name, played:0, won:0, tied:0, lost:0, gf:0, ga:0, gd:0, pts:0}]));
    for (const g of games) {
      if (!g.done || !g.teams.every(name => map.has(name))) continue;
      g.teams.forEach((name,i) => {
        const row = map.get(name), a = g.score[i], b = g.score[1-i];
        row.played++;
        row[a > b ? 'won' : a < b ? 'lost' : 'tied']++;
        row.gf += a; row.ga += b; row.gd += a-b;
        row.pts += a > b ? 3 : a < b ? 0 : 1;
      });
    }
    return map;
  }
  // Partition tied rows before applying the next criterion. An ambiguous rank
  // is shared on screen and never filled into the next round by array order.
  function partition(names, table) {
    const compare = (a,b) => {
      const l = table.get(a), r = table.get(b);
      return r.pts-l.pts || r.gd-l.gd || r.gf-l.gf;
    };
    const parts = [];
    for (const name of [...names].sort(compare)) {
      const prev = parts.at(-1);
      if (prev && compare(prev[0], name) === 0) prev.push(name);
      else parts.push([name]);
    }
    return parts;
  }
  function standings(data, key, names) {
    const slots = [0,1,2].map(i => key+(i+1));
    const games = slots.map((id,i) => {
      const j = (i+1)%3;
      return game(data, id, [names[i],names[j]], [slots[i],slots[j]]);
    });
    const complete = games.every(g => g.done);
    const rows = [], places = [];
    if (!names.length) return {key,games,places,rows:slots.map(label => ({label}))};
    const table = stats(names, games);
    const order = data.lots?.[key];
    let unresolved = false;
    for (const same of partition(names, table)) {
      const mini = stats(same, games);
      for (let tied of partition(same, mini)) {
        const drawn = complete && tied.length > 1 && Array.isArray(order) &&
          tied.every(n => order.filter(v => v === n).length === 1);
        if (drawn) tied = [...tied].sort((a,b) => order.indexOf(a)-order.indexOf(b));
        const fixed = complete && (tied.length === 1 || drawn);
        if (complete && !fixed) unresolved = true;
        const first = rows.length;
        for (const name of tied) {
          const pos = fixed ? rows.length : first;
          if (fixed && pos < 2) places[pos] = name;
          rows.push({...table.get(name), rank:pos+1, through:fixed && pos < 2});
        }
      }
    }
    return {key,games,places,rows,complete,unresolved};
  }
  function compute(data = {}) {
    const entries = groups.map(key => data.groups?.[key]);
    const names = entries.filter(Array.isArray).flat();
    const tables = groups.map((key,i) => {
      const list = entries[i];
      const valid = Array.isArray(list) && list.length === 3 && list.every(n =>
        typeof n === 'string' && n.trim() && names.indexOf(n) === names.lastIndexOf(n));
      return standings(data,key,valid ? list : []);
    });
    const qualifier = code => tables[groups.indexOf(code[0])].places[Number(code[1])-1];
    const games = new Map();
    function add(id, tags, teams) {
      games.set(id, game(data, id, teams, tags, true));
    }
    [['A1','B2'],['C1','D2'],['B1','A2'],['D1','C2']].forEach((tags,i) =>
      add('QF'+(i+1), tags, tags.map(qualifier)));
    for (const [id,tags] of [['SF1',['QF1','QF2']], ['SF2',['QF3','QF4']],
                            ['F',['SF1','SF2']], ['P3',['SF1','SF2']]]) {
      add(id, tags, tags.map(k => games.get(k)[id === 'P3' ? 'loser' : 'winner']));
    }
    return {tables, games};
  }
  function render(root, lang = 'zh', data = window.KINETIK_RESULTS) {
    if (!root) return;
    const loc = /^de/i.test(lang) ? 2 : /^en/i.test(lang) ? 1 : 0;
    const t = key => text[key][loc];
    const groupName = k => [k+' 组','Group '+k,'Gruppe '+k][loc];
    const {tables,games} = compute(data);
    const all = tables.flatMap(table => table.games).concat([...games.values()]);
    const status = document.getElementById('draw-status');
    const done = all.filter(g => g.done).length;
    const live = all.filter(g => g.live).length;
    if (status) status.textContent = live ? t('live')+' · '+live :
      done ? t('done')+' · '+done+' / '+all.length :
      tables.some(table => table.rows[0].name) ? '' : t('draw');
    function fixture(g, cls) {
      const node = el(g.url ? 'a' : 'div', 'fx-game '+cls);
      node.dataset.game = g.id;
      let label = '';
      if (g.url) {
        node.href = g.url;
        node.rel = 'noopener noreferrer';
        node.target = '_blank';
        label = t(g.live ? 'live' : 'replay')+' ↗';
      } else if (g.live) label = t('live');
      if (g.live) node.classList.add('fx-live');
      node.append(el('span','fx-watch',label));
      return node;
    }
    const tabs = el('div','fx-tabs');
    const stages = [el('div','fx-stage'),el('div','fx-stage fx-stage-ko')];
    const grid = el('div','fx-groups');
    stages[0].append(el('div','fx-advance',t('advance')), grid);
    const slot = label => [label[0]+' 组签位 '+label[1], label[0]+' · Slot '+label[1],label[0]+' · Los '+label[1]][loc];
    const keys = ['played','won','tied','lost','goals','gd','pts'];
    for (const {key,games:rounds,rows,unresolved} of tables) {
      const group = el('div','fx-group');
      const table = el('table','fx-table');
      const head = table.createTHead().insertRow();
      const heading = el('th','fx-heading',groupName(key));
      head.append(el('th','fx-order','#'),heading);
      for (const k of keys) head.append(el('th','fx-'+k,t(k)));
      table.setAttribute('aria-label',groupName(key));
      const body = table.createTBody();
      for (const row of rows) {
        const tr = body.insertRow();
        const waiting = !row.name;
        const rank = el('td','fx-rank',row.rank ?? '–');
        const name = el('th','fx-team',row.name || slot(row.label));
        name.scope = 'row';
        if (waiting) tr.classList.add('fx-unknown');
        if (row.through) {
          tr.classList.add('fx-through');
          rank.title = t('through');
          rank.setAttribute('aria-label',row.rank+' · '+t('through'));
        }
        tr.append(rank,name);
        for (const k of keys) {
          const value = k === 'goals' ? row.gf+'–'+row.ga :
            k === 'gd' && row.gd > 0 ? '+'+row.gd : row[k];
          tr.append(el('td','fx-'+k,waiting ? '–' : value));
        }
      }
      group.append(table);
      if (unresolved) group.append(el('div','fx-lots',t('lots')));
      const list = el('div','fx-list');
      for (const g of rounds) {
        const item = fixture(g,'fx-pair');
        item.prepend(el('span','fx-id',g.id[0]+'-M'+g.id[1]),
          el('span','fx-left',g.teams[0] || slot(g.placeholders[0])),
          el('b','fx-score',g.score ? g.score.join(' – ') : 'vs'),
          el('span','fx-right',g.teams[1] || slot(g.placeholders[1])));
        list.append(item);
      }
      group.append(list);
      grid.append(group);
    }

    // A mirrored eight-team path. Coordinates match the 1000 × 420 SVG.
    const view = el('div','fx-view'), board = el('div','fx-board');
    view.tabIndex = 0;
    view.setAttribute('role','region');
    view.setAttribute('aria-label',t('knockout'));
    view.append(board);
    const svg = document.createElementNS('http://www.w3.org/2000/svg','svg');
    svg.setAttribute('viewBox','0 0 1000 420');
    svg.setAttribute('preserveAspectRatio','none');
    svg.setAttribute('aria-hidden','true');
    board.append(svg);
    function wire(d, name, third = false) {
      const edge = document.createElementNS(svg.namespaceURI,'path');
      edge.setAttribute('d',d);
      if (third) edge.classList.add('fx-third');
      if (name) edge.dataset.name = name;
      svg.append(edge);
    }
    const pos = {QF1:[0,72], QF2:[0,270], QF3:[824,72], QF4:[824,270],
                 SF1:[206,171], SF2:[618,171], F:[412,151], P3:[412,296]};
    for (const [id,g] of games) {
      const node = fixture(g,'fx-match');
      const [x,y] = pos[id];
      node.style.left = x/10+'%';
      node.style.top = y+'px';
      const key = id.startsWith('Q') ? 'qf' : id.startsWith('S') ? 'sf' : null;
      if (key && !['QF2','QF4'].includes(id)) {
        const round = el('div','fx-round',t(key));
        round.style.left = x/10+'%';
        board.append(round);
      }
      node.prepend(el('span','fx-cap',key ? id : t(id)));
      g.teams.forEach((name,i) => {
        const tag = g.placeholders[i];
        const slot = key === 'qf' ?
          [tag[0]+' 组第 '+tag[1]+' 名',tag[0]+(tag[1] === '1' ? ' winner' : ' runner-up'),tag[1]+'. Gruppe '+tag[0]][loc] :
          (loc ? t(id === 'P3' ? 'loser' : 'winner')+' '+tag : tag+' '+t(id === 'P3' ? 'loser' : 'winner'));
        const side = el('span','fx-side');
        side.title = name || slot;
        if (name) side.dataset.name = name;
        if (name && name === g.winner) side.classList.add('fx-winner');
        if (g.decided && name === g.winner) side.title += ' · '+t('decision');
        side.append(el('span','',name || slot), el('b','',g.score?.[i]));
        node.append(side);
        if (key === 'qf') return;
        const [fromX,fromY] = pos[tag], right = fromX > x;
        const end = x+(right ? 176 : 0), endY = y+51+i*34;
        const start = fromX+(right ? 0 : 176);
        wire(id === 'P3' ? 'M'+(fromX+88)+' '+(fromY+106)+'V'+endY+'H'+end :
          'M'+start+' '+(fromY+53)+'H'+((end+start)/2)+'V'+endY+'H'+end, name,id === 'P3');
      });
      board.append(node);
    }
    const champion = games.get('F').winner;
    wire('M500 151V108',champion);
    const crown = el('div','fx-crown');
    if (champion) crown.dataset.name = champion;
    crown.append(el('span','',t('champion')),el('b','',champion || t('pending')));
    board.append(crown);
    const mark = name => board.querySelectorAll('[data-name]').forEach(n =>
      n.classList.toggle('fx-mark', !!name && n.dataset.name === name));
    board.addEventListener('pointerover',e => mark(e.target.closest('[data-name]')?.dataset.name));
    board.addEventListener('pointerleave',() => mark(null));
    const pan = el('div','fx-pan');
    function scroll(part) { view.scrollLeft = (view.scrollWidth-view.clientWidth)*part; }
    for (const [label,part] of [['QF 1–2',0],[t('F'),.5],['QF 3–4',1]]) {
      const jump = el('button','',label);
      jump.type = 'button';
      jump.addEventListener('click',() => scroll(part));
      pan.append(jump);
    }
    stages[1].append(pan,view);
    tabs.setAttribute('role','tablist');
    tabs.setAttribute('aria-label',t('schedule'));
    function select(index,focus) {
      root.dataset.stage = String(index);
      stages.forEach((panel,i) => {
        const chosen = index === i, btn = tabs.children[i];
        btn.setAttribute('aria-selected',String(chosen));
        btn.tabIndex = chosen ? 0 : -1;
        panel.hidden = !chosen;
      });
      if (focus) tabs.children[index].focus();
      if (index === 1) scroll(.5);
    }
    stages.forEach((panel,i) => {
      const key = i ? 'knockout' : 'group';
      const tab = el('button','',t(key));
      tab.type = 'button';
      tab.id = 'fx-tab-'+key;
      panel.id = 'fx-panel-'+key;
      tab.setAttribute('role','tab');
      panel.setAttribute('role','tabpanel');
      panel.setAttribute('aria-labelledby',tab.id);
      tab.setAttribute('aria-controls',panel.id);
      panel.tabIndex = 0;
      tab.addEventListener('click',() => select(i,false));
      tab.addEventListener('keydown',e => {
        if (!['ArrowLeft','ArrowRight','Home','End'].includes(e.key)) return;
        e.preventDefault();
        select(e.key === 'Home' ? 0 : e.key === 'End' ? 1 : 1-i,true);
      });
      tabs.append(tab);
    });
    root.classList.add('fx');
    root.replaceChildren(tabs,...stages);
    select(root.dataset.stage === '1' ? 1 : 0,false);
  }
  window.Fixtures = Object.freeze({render,compute});
})();

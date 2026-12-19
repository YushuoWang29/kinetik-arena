(() => {
  'use strict';
  const copy = {
    draw:['Bracket','Turnierbaum'],rules:['Rulebook','Regelwerk'],team:['Player resources','Teilnahme'],
    workspace:['Team space','Teambereich'],line1:['China–Germany','China–Deutschland'],
    line2:['Robot Soccer Cup','Roboterfußball'],
    watch:['Watch exhibition','Spiel ansehen'],live:['Match centre','Spielzentrum'],
    start:['Get started','Mitspielen'],format:['Competition format','Turniermodus'],
    game:['On the pitch','Spielform'],
    gameText:['Each team fields one attacker and one defender. Both halves play simultaneously, each with its own ball.','Jedes Team stellt einen Angreifer und einen Verteidiger. Auf jeder Spielfeldhälfte wird gleichzeitig und unabhängig mit einem eigenen Ball gespielt.'],
    score:['Scoring','Wertung'],
    scoreText:['The most goals in five minutes of simulated time wins. In a tie, each team gets one attack. A goal takes priority, then time to score, then the closest distance to the goal mouth.','Wer nach fünf Minuten Simulationszeit mehr Tore hat, gewinnt. Bei Gleichstand erhält jedes Team einen Angriff. Zuerst zählt der Torerfolg, dann die Zeit bis zum Tor, zuletzt der geringste Abstand zur Toröffnung.'],
    advance:['Advancement','Platzierung'],
    advanceText:['Single elimination. The semifinal winners play for the title. The two losing semifinalists play for third place. All other teams share the ranking for the round they reached.','K.-o.-System. Die Sieger der Halbfinals spielen um den Titel, die Verlierer um Platz drei. Alle übrigen Teams werden nach der erreichten Runde gewertet.'],
    full:['Read the full rulebook','Zum Regelwerk'],pending:['Draw pending','Auslosung steht aus'],
    zip:['Download ZIP','Vorlage herunterladen'],guide:['Submission guide','Abgabeanleitung'],
    sdk:['Player API','Spieler-API'],replay:['Exhibition replay','Testspiel in voller Länge'],close:['Close','Schließen']
  };
  const rows=Array.from(document.querySelectorAll('[data-key]'),el=>[el,[el.textContent,...copy[el.dataset.key]]]);
  const buttons=[...document.querySelectorAll('.languages button')];
  const labels=['zh','en','de'];
  const book=document.querySelectorAll('[data-book]');
  const root=document.getElementById('path');
  const origin=portal(window.KINETIK_PORTAL);
  function change(index) {
    const lang=labels[index];
    document.documentElement.lang=buttons[index].lang;
    buttons.forEach((button,i)=>button.setAttribute('aria-pressed',String(index===i)));
    rows.forEach(([el,words])=>{el.textContent=words[index]});
    book.forEach(el=>el.href='./rules.html?lang='+lang);
    document.title='KINETIK Arena · '+[...document.querySelectorAll('h1 span')].map(el=>el.textContent).join(index?' ':'');
    try { localStorage.setItem('kinetik-public-language',lang); } catch {}
    if(!origin && window.KinetikTree) window.KinetikTree.render(root,{lang,matches:[],size:16,champion:null});
  }
  let preferred=navigator.language;
  try { preferred=localStorage.getItem('kinetik-public-language')||preferred; } catch {}
  const requested=new URLSearchParams(location.search).get('lang');
  if(labels.includes(requested)) preferred=requested;
  buttons.forEach((button,i)=>button.addEventListener('click',()=>change(i)));
  change(/^de/i.test(preferred)?2:/^en/i.test(preferred)?1:0);
  document.querySelector('.languages').hidden=false;
  const film=document.getElementById('film'), player=film.querySelector('video');
  document.querySelector('[data-clip]').addEventListener('click',event=>{
    if(!film.showModal)return;
    event.preventDefault();
    film.showModal();
    player.play().catch(()=>{});
  });
  film.addEventListener('close',()=>player.pause());
  if(origin){
    document.querySelectorAll('[data-route]').forEach(el=>{el.href=origin+'/#'+el.dataset.route;el.hidden=false;});
    document.querySelectorAll('[data-closed],#bracket').forEach(el=>{el.hidden=true});
    document.querySelector('[data-draw]').href=origin+'/#bracket';
  }
  document.getElementById('dismiss').addEventListener('click',()=>film.close());
  function portal(value) {
    if (typeof value !== 'string' || !/^https:\/\/[^\s/?#@\\]+\/?$/i.test(value)) return;
    try {
      const url = new URL(value);
      const host = url.hostname.replace(/\.$/, '');
      if (url.origin === location.origin || !host.includes('.') ||
          /(^|\.)(localhost|invalid|example|local|test|example\.(com|org|net))$/i.test(host) ||
          /^(0|10|127|169\.254|172\.(1[6-9]|2\d|3[01])|192\.168)\./.test(host)) return;
      return url.origin;
    } catch {}
  }
})();

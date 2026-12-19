(() => {
  'use strict';
  const copy = {
    draw:['Bracket','Turnierbaum'],team:['Starter kits','Vorlagen'],
    workspace:['Team space','Teambereich'],line1:['China–Germany','China–Deutschland'],
    line2:['Robot Soccer Cup','Roboterfußball'],
    register:['Register team','Team anmelden'],prepare:['Prepare registration','Anmeldung vorbereiten'],
    start:['Starter kits','Vorlagen'],format:['Competition rules','Turnierregeln'],
    game:['On the pitch','Spielform'],
    gameText:['Each team fields one attacker and one defender. Both halves play simultaneously with a ball each. A goal resets only that half.','Jedes Team stellt einen Angreifer und einen Verteidiger. Beide Hälften spielen gleichzeitig mit je einem Ball. Nach einem Tor wird nur diese Hälfte zurückgesetzt.'],
    score:['Scoring','Wertung'],
    scoreText:['The most goals in five minutes of simulated time wins. In a tie, each team gets one attack. A goal takes priority, then time to score, then the closest distance to the goal mouth.','Wer nach fünf Minuten Simulationszeit mehr Tore hat, gewinnt. Bei Gleichstand erhält jedes Team einen Angriff. Zuerst zählt der Torerfolg, dann die Zeit bis zum Tor, zuletzt der geringste Abstand zur Toröffnung.'],
    advance:['Advancement','Platzierung'],
    advanceText:['Single elimination. The semifinal winners play for the title. The two losing semifinalists play for third place. All other teams share the ranking for the round they reached.','K.-o.-System. Die Sieger der Halbfinals spielen um den Titel, die Verlierer um Platz drei. Alle übrigen Teams werden nach der erreichten Runde gewertet.'],
    full:['Full rulebook','Zum Regelwerk'],pending:['Draw pending','Auslosung steht aus'],
    versions:['Upload code and test','Code hochladen und testen'],
    zip:['Download starter','Vorlage herunterladen'],close:['Close','Schließen'],
    draft:['Registration is not open yet. Only the file you download holds your details. Import it when registering your team.','Die Anmeldung ist noch nicht geöffnet. Die Angaben werden nur in der heruntergeladenen Datei gespeichert. Bei der Anmeldung kannst du sie importieren.'],
    name:['Team name','Teamname'],count:['Team size','Teamgröße'],roster:['Team members','Teammitglieder'],
    badge:['Team logo','Teamlogo'],select:['Upload square logo','Quadratisches Logo hochladen'],
    save:['Download registration file','Anmeldedaten herunterladen']
  };
  const $=selector=>document.querySelector(selector);
  const all=selector=>[...document.querySelectorAll(selector)];
  const rows=all('[data-key]').map(el=>[el,[el.textContent,...copy[el.dataset.key]]]);
  const buttons=all('.languages button');
  const labels=['zh','en','de'];
  const root=$('#path');
  const origin=portal(window.KINETIK_PORTAL);
  let language=0, bracket={matches:[],teams:[],size:16}, pending=!!origin, offline=false, signature='';
  const route=target=>origin+'/?lang='+labels[language]+'#'+target;
  function status(){
    $('#draw-status').textContent=offline?['签表连接中断，正在重试','Reconnecting to the bracket','Verbindung wird wiederhergestellt'][language]
      :pending?['更新中','Updating','Wird aktualisiert'][language]
      :bracket.matches.length?'':['待抽签',...copy.pending][language];
  }
  function render(){
    status();
    window.KinetikTree.render(root,{lang:labels[language],matches:bracket.matches,teams:bracket.teams||[],
      size:bracket.size||16,champion:bracket.champion,assetOrigin:origin,
      onMatch:origin?m=>location.assign(route((m.status==='finished'?'replay/':'match/')+encodeURIComponent(m.id))):null});
  }
  function change(index) {
    language=index;
    const lang=labels[index];
    document.documentElement.lang=buttons[index].lang;
    buttons.forEach((button,i)=>button.setAttribute('aria-pressed',String(index===i)));
    rows.forEach(([el,words])=>{el.textContent=words[index]});
    all('[data-book]').forEach(el=>el.href='./rules.html?lang='+lang);
    if(origin)all('[data-route]').forEach(el=>{el.href=route(el.dataset.route);el.hidden=false;});
    document.title='KINETIK Arena · '+all('h1 span').map(el=>el.textContent).join(index?' ':'');
    try {
      localStorage.setItem('kinetik-public-language',lang);
      const url=new URL(location.href);
      if(url.searchParams.has('lang')){url.searchParams.set('lang',lang);history.replaceState(null,'',url);}
    } catch {}
    galleryLabels();
    render();
  }
  function portal(value) {
    if(window.KINETIK_SAME_SITE===true && value===location.origin && /^https?:$/.test(location.protocol))return value;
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
  let polling=false, pollTimer;
  async function refresh(){
    clearTimeout(pollTimer);
    if(!origin||document.hidden||polling)return;
    polling=true;
    const controller=new AbortController(), timeout=setTimeout(()=>controller.abort(),9000);
    try {
      const result=await fetch(origin+'/api/public/bracket',{credentials:'omit',cache:'no-store',referrerPolicy:'no-referrer',signal:controller.signal});
      if(!result.ok)throw Error();
      const data=await result.json();
      if(!Array.isArray(data.matches)||!Array.isArray(data.teams))throw Error();
      const stamp=JSON.stringify(data,(key,value)=>key==='elapsed'?undefined:value);
      offline=pending=false;
      if(stamp!==signature){bracket=data;render();signature=stamp;}
    }catch{offline=true;}
    finally{
      clearTimeout(timeout);polling=false;status();
      if(!document.hidden)pollTimer=setTimeout(refresh,offline?8000:4000);
    }
  }

  // Separate camera passes share one projection. Keep both layers aligned at rest.
  const hero=$('.hero'), stage=$('.gallery'), shots=all('.shot'), markers=all('.marker'), auto=$('#auto');
  const motion=window.matchMedia?.('(prefers-reduced-motion: reduce)');
  const light=navigator.connection?.saveData===true;
  let active=0, requested=0, playing=!motion?.matches&&!light, visible=true, timer;
  const frames=new Map();
  function image(src,cls) {
    return new Promise((resolve,reject)=>{
      const img=new Image();
      img.alt='';img.className=cls;img.draggable=false;
      img.onload=()=>resolve(img);img.onerror=reject;img.src=src;
    });
  }
  function load(i){
    const key=shots[i].dataset.shot, file='./hero-'+key;
    const depth=!light&&!motion?.matches;
    const cacheKey=key+depth;
    if(!frames.has(cacheKey)) frames.set(cacheKey,(async()=>{
      const still=()=>image(key==='duel'?'./hero.webp':file+'.webp','still');
      let nodes;
      if(depth){
        try{ nodes=await Promise.all([image(file+'-bg.webp','back'),image(file+'-fg.webp','front')]); }
        catch{ nodes=[await still()]; }
      }else nodes=[await still()];
      shots[i].replaceChildren(...nodes);
    })().catch(e=>{frames.delete(cacheKey);throw e;}));
    return frames.get(cacheKey);
  }
  function galleryLabels(){
    const labels=[['上一张','Previous','Zurück'],['下一张','Next','Weiter'],
      playing?['暂停轮播','Pause slideshow','Diashow anhalten']:['播放轮播','Play slideshow','Diashow starten'],
      ['门前对决','Duel at goal','Zweikampf'],['侧身射门','Side kick','Seitlicher Schuss'],['飞身扑救','Diving save','Flugparade']];
    [$('#previous'),$('#next'),auto,...markers].forEach((button,i)=>{
      button.setAttribute('aria-label',labels[i][language]);button.title=labels[i][language];
    });
    markers.forEach((m,i)=>m.setAttribute('aria-pressed',String(i===active)));
    auto.classList.toggle('stopped',!playing);
  }
  function schedule(){
    clearTimeout(timer);
    const run=playing&&!document.hidden&&visible;
    stage.classList.toggle('moving',run&&!motion?.matches);
    if(run)timer=setTimeout(()=>show(active+1),7000);
  }
  async function show(n){
    clearTimeout(timer);
    const i=(n+shots.length)%shots.length;
    requested=i;
    try{await load(i);}catch{schedule();return;}
    if(requested!==i)return;
    shots[active].classList.remove('active');
    active=i;shots[active].classList.add('active');
    galleryLabels();schedule();
  }
  markers.forEach((m,i)=>m.onclick=()=>show(i));
  $('#previous').onclick=()=>show(requested-1);
  $('#next').onclick=()=>show(requested+1);
  auto.onclick=()=>{playing=!playing;galleryLabels();schedule();};
  motion?.addEventListener?.('change',()=>{playing=!motion.matches&&!light;galleryLabels();schedule();});
  hero.addEventListener('pointermove',e=>{
    if(motion?.matches||light||e.pointerType==='touch'||!visible)return;
    const r=hero.getBoundingClientRect();
    stage.style.setProperty('--mx',((e.clientX-r.left)/r.width-.5).toFixed(3));
    stage.style.setProperty('--my',((e.clientY-r.top)/r.height-.5).toFixed(3));
  });
  hero.addEventListener('pointerleave',()=>{stage.style.removeProperty('--mx');stage.style.removeProperty('--my');});
  let swipe;
  stage.addEventListener('touchstart',e=>{swipe=e.touches.length===1?e.touches[0]:null;},{passive:true});
  stage.addEventListener('touchend',e=>{
    if(!swipe)return;
    const p=e.changedTouches[0], delta=p.clientX-swipe.clientX;
    if(Math.abs(delta)>45&&Math.abs(delta)>1.5*Math.abs(p.clientY-swipe.clientY))show(active-Math.sign(delta));
    swipe=null;
  },{passive:true});
  if('IntersectionObserver'in window)new IntersectionObserver(([entry])=>{
    visible=entry.isIntersecting;schedule();
  }).observe(hero);
  document.addEventListener('visibilitychange',()=>{schedule();refresh();});
  let preferred=navigator.language;
  try {preferred=localStorage.getItem('kinetik-public-language')||preferred;}catch{}
  const query=new URLSearchParams(location.search).get('lang');
  if(labels.includes(query))preferred=query;
  buttons.forEach((button,i)=>button.addEventListener('click',()=>change(i)));
  change(/^de/i.test(preferred)?2:/^en/i.test(preferred)?1:0);
  $('.languages').hidden=$('.transport').hidden=false;
  if(origin){all('[data-offline]').forEach(el=>el.hidden=true);refresh();}
  else {window.KinetikEntry(()=>language);$('#prepare').hidden=false;}
  schedule();
  if(!light&&!motion?.matches)load(0).catch(()=>{});
})();

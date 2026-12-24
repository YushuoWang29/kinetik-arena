(() => {
  'use strict';
  const copy = {
    teams:['Teams','Teams'],registered:['Registered teams','Angemeldete Teams'],
    draw:['Fixtures & standings','Spielplan & Tabellen'],team:['Player resources','Teamressourcen'],
    workspace:['Team space','Teambereich'],line1:['China–Germany','China–Deutschland'],
    line2:['Robot Soccer Cup','Roboterfußball'],
    register:['Register team','Team anmelden'],
    start:['Play locally','Lokal spielen'],format:['Competition rules','Turnierregeln'],
    game:['On the pitch','Spielform'],
    gameText:['Two forwards and one goalkeeper per team share a single ball. Play starts at the centre spot. Most goals after five simulated minutes wins.','Je zwei Feldspieler und ein Torwart spielen mit einem Ball. Anstoß ist am Mittelpunkt. Wer nach fünf Simulationsminuten mehr Tore hat, gewinnt.'],
    score:['Restarts','Neuanstoß'],
    scoreText:['The ball rebounds off the boards. Reset after a goal or after 120 seconds. If the ball is in a penalty area at the deadline, play continues until a goal or the ball leaves that area.','Der Ball prallt an der Bande ab. Neuanstoß nach einem Tor oder nach 120 Sekunden. Liegt der Ball bei Ablauf im Strafraum, läuft das Spiel bis zum Tor oder bis der Ball diesen Strafraum verlässt.'],
    advance:['Qualification','Qualifikation'],
    advanceText:['Four groups of three play a single round robin. The top two in each group advance to the quarter-finals. The losing semi-finalists play for third place.','Vier Dreiergruppen spielen jeder gegen jeden. Die ersten beiden jeder Gruppe erreichen das Viertelfinale. Die Halbfinalverlierer spielen um Platz drei.'],
    full:['Full rulebook','Regelwerk'],zip:['Download starter','Vorlage laden'],
    all:['Download full kit','Komplettpaket laden'],levels:['Get all three levels','Alle drei Stufen laden'],
    choose:['Choose one kit. All include source and setup scripts. First install requires internet and sudo.','Ein Paket mit Quellcode und Installationsskript genügt. Die erste Installation braucht Internet und sudo.'],
    setup:['Ubuntu 22.04 · ROS 2 Humble · Webots R2025a','Ubuntu 22.04 · ROS 2 Humble · Webots R2025a'],
    guide:['Setup & first match','Installation & erstes Spiel']
  };
  const $=selector=>document.querySelector(selector);
  const all=selector=>[...document.querySelectorAll(selector)];
  const rows=all('[data-key]').map(el=>[el,[el.textContent,...copy[el.dataset.key]]]);
  const buttons=all('.languages button');
  const labels=['zh','en','de'];
  const root=$('#path');
  const origin=portal(window.KINETIK_PORTAL);
  let language=0;
  const route=target=>origin+'/?lang='+labels[language]+'#'+target;
  function render(){
    window.Fixtures.render(root,labels[language]);
    $('[data-pdf]').href='./rulebook-'+labels[language]+'.pdf';
    $('[data-guide]').href='./guide-'+labels[language]+'.html';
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
    render();
    window.KinetikEntry?.(index,origin);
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
  // Separate camera passes share one projection. Keep both layers aligned at rest.
  const hero=$('.hero'), stage=$('.gallery'), shots=all('.shot');
  const motion=window.matchMedia?.('(prefers-reduced-motion: reduce)');
  const light=navigator.connection?.saveData===true;
  let active=0, requested=0, visible=true, timer;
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
  function schedule(){
    clearTimeout(timer);
    const run=!motion?.matches&&!light&&!document.hidden&&visible;
    stage.classList.toggle('moving',run);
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
    schedule();
  }
  motion?.addEventListener?.('change',schedule);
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
  document.addEventListener('visibilitychange',()=>{schedule();});
  let preferred=navigator.language;
  try {preferred=localStorage.getItem('kinetik-public-language')||preferred;}catch{}
  const query=new URLSearchParams(location.search).get('lang');
  if(labels.includes(query))preferred=query;
  buttons.forEach((button,i)=>button.addEventListener('click',()=>change(i)));
  change(/^de/i.test(preferred)?2:/^en/i.test(preferred)?1:0);
  $('.languages').hidden=false;
  schedule();
  if(!light&&!motion?.matches)load(0).catch(()=>{});
})();

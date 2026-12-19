// Only the public registration key is shipped to the browser.
window.KinetikEnvelope=async function(record){
  const spki='MIIBojANBgkqhkiG9w0BAQEFAAOCAY8AMIIBigKCAYEAmRtyi76O26x+mKRoP/xrqFPMsTrF4nu7wUzAlb37L1JJ5Vn0AUpvmbD0DpTDTE/m3PDvCCDh+b9Fe5kJ0IX3jB9A/ccut888wNNorbG5D65kxr2KdYiJPwG1Lqm1gYVOD3bPMC5gIAK30X9rIAYwwX22HbLZ3vYS5VAe74nr/fWj0YCMzm+lDMeTaPpuGqR4mTgYk0B+OjSgtjHbeEAAlqBkik0BHe6ykub4m5VdSgjHKMFRD+GAWXV3zjzY2FReGdFa/jKaUUZPNKVRWzDWyYLoOhFRsqZWiGN+9spLpBah7an4SH1gLbEnndfYgV/sLaJfpUoEg8bn7uOxqOWOMPnd140boXCBbcPjaYrRqhzkFmiGdZLLgw0ZB+jDyOA3OP9ufjSBQYzQI98HRFjBl5TUHyX5IOehEWsM8fJ6umvdTbMj7ifzxVVc+1JS/R+Jx+SKE0kEk8NQXBc3k0HZNAvBUad/dOwPc++1XpkFcoG/+7adN93hQmDqJmiq3LerAgMBAAE=';
  const crypto=window.crypto, subtle=crypto.subtle;
  const utf8=s=>new TextEncoder().encode(s);
  const b64=bytes=>btoa(String.fromCharCode(...new Uint8Array(bytes)));
  const key=await subtle.importKey('spki',Uint8Array.from(atob(spki),c=>c.charCodeAt(0)),
      {name:'RSA-OAEP',hash:'SHA-256'},false,['wrapKey']);
  const secret=await subtle.generateKey({name:'AES-GCM',length:256},true,['encrypt']);
  const iv=crypto.getRandomValues(new Uint8Array(12));
  const [wrap,box]=await Promise.all([
    subtle.wrapKey('raw',secret,key,{name:'RSA-OAEP'}),
    subtle.encrypt({name:'AES-GCM',iv,additionalData:utf8('KINETIK1:'+record.repo.toLowerCase())},
                   secret,utf8(JSON.stringify(record)))
  ]);
  return ['KINETIK1',b64(wrap),b64(iv),b64(box)].join('.');
};
(() => {
  'use strict';
  const $=q=>document.querySelector(q), $$=q=>[...document.querySelectorAll(q)];
  const dialog=$('#entry'),form=$('#entry form'), list=$('#roster'), status=$('#entry-result');
  const lock=$('#lock'), apply=$('#apply');
  const {repo,count,icon:picker,sha,lockInvite,irreversible}=form.elements;
  let language=0, mode='register', custom='', pictureId=0, changeId=0, sending=false;
  const t=(...v)=>v[language];
  const labels={
    repo:['GitHub 私有仓库','Private GitHub repository','Privates GitHub-Repository'],
    access:['新建独立的私有仓库，勾选 README 初始化 main，启用 Issues，邀请 YushuoWang29 作为可写协作者。','Create a private repository for your team. Initialize main with a README, enable Issues and give YushuoWang29 write access.','Legt ein privates Team-Repository an. Initialisiert main mit einer README, aktiviert Issues und gebt YushuoWang29 Schreibzugriff.'],
    newRepo:['新建仓库','Create repository','Repository anlegen'],
    team:['队伍名称','Team name','Teamname'],count:['人数','Team size','Teamgröße'],
    roster:['队伍名单','Team roster','Teammitglieder'],invite:['赛事邀请码','Competition invitation code','Einladungscode'],
    badge:['队徽','Team logo','Teamlogo'],
    privacy:['队长在本队私有仓库创建加密报名 Issue。请保留邀请码，锁版时需要同一账号和邀请码。只公开队名、队徽、人数和代表方。','The captain submits the encrypted issue in the private team repository. Keep the code and use the same account to lock your entry. Only team name, logo, size and country are public.','Die Teamleitung stellt das verschlüsselte Issue im privaten Repository ein. Zum Festlegen der Version braucht ihr denselben Code und dasselbe Konto. Öffentlich sind nur Teamname, Logo, Größe und Land.'],
    auto:['确认仓库为私有后，在 main 根目录提交 team.zip 或含 arena.json 的工程，二选一。报名通过后，系统自动检查最新提交，构建成功后挑战基线队。','Check that the repository is private. Commit either team.zip or the project with arena.json at the root of main. After approval, the latest commit is built and tested against the baseline automatically.','Prüft, ob das Repository privat ist. Legt entweder team.zip oder das Projekt mit arena.json im Stammverzeichnis von main ab. Nach Freigabe baut der Server den neuesten Stand und startet das Spiel gegen die Baseline.'],
    lockTitle:['队长锁定正式赛版本','Captain · Lock tournament version','Teamleitung · Turnierversion festlegen'],
    lockHelp:['用报名时的 GitHub 账号，选择已完成基线试跑的提交。仅在 GitHub 创建 Issue 后，系统才处理最新请求。锁定成功后，该提交会出现 KINETIK Arena / Tournament 状态。','Use the captain’s original GitHub account and a commit that completed a baseline match. Only the latest request is processed, after you create the issue on GitHub. Check the commit for KINETIK Arena / Tournament to confirm the lock.','Nutzt das GitHub-Konto der Anmeldung und einen Commit mit abgeschlossenem Baseline-Spiel. Erst nach dem Anlegen des Issues auf GitHub wird die neueste Anfrage bearbeitet. Bei Erfolg zeigt der Commit den Status KINETIK Arena / Tournament.'],
    sha:['提交 SHA（完整 40 位）','Full commit SHA (40 characters)','Vollständige Commit-SHA (40 Zeichen)'],
    lockInvite:['建队时的赛事邀请码（12 位）','Original team invitation code (12 characters)','Ursprünglicher Einladungscode (12 Zeichen)'],
    irreversible:['确认所有正式比赛使用此版本。锁定后不可更改。','I confirm this version for every tournament match. The lock cannot be undone.','Ich wähle diese Version für alle Turnierspiele. Die Wahl ist endgültig.']
  };
  const names=[];
  const slug=value=>{
    const m=/^https:\/\/github\.com\/([a-z\d][a-z\d-]{0,38})\/([a-z\d_-][a-z\d_.-]{0,99})\/?$/i.exec(value.trim());
    if(!m)return '';
    const path=m[1]+'/'+m[2].replace(/\.git$/i,'');
    return path.toLowerCase()==='yushuowang29/kinetik-arena'||path.endsWith('.')?'':path;
  };
  function resize(){
    [...list.children].forEach((el,i)=>names[i]=el.value);
    const n=count.valueAsNumber;
    if(!Number.isInteger(n)||n<1||n>64)return;
    list.replaceChildren();
    for(let i=0;i<n;i++){
      const el=document.createElement('input');
      el.required=true;el.maxLength=64;el.value=names[i]||'';
      el.placeholder=t('队员 ','Member ','Mitglied ')+(i+1);
      el.setAttribute('aria-label',el.placeholder);list.append(el);
    }
  }
  function badges(value){
    const group=$('#badges');
    group.replaceChildren();
    for(let i=1;i<=6;i++){
      const label=document.createElement('label'), radio=document.createElement('input'), img=new Image();
      radio.type='radio';radio.name='badge';radio.value=i;radio.checked=i===value;
      radio.setAttribute('aria-label',t('预设队徽 ','Team logo ','Teamlogo ')+i);
      img.src='./badge-'+i+'.svg';img.alt='';label.append(radio,img);group.append(label);
    }
    const plus=document.createElement('button');plus.type='button';plus.id='custom-badge';
    plus.title=t('上传正方形队徽 · 最大 2 MB','Upload square logo · Max. 2 MB','Quadratisches Logo hochladen · Max. 2 MB');
    plus.setAttribute('aria-label',plus.title);plus.setAttribute('aria-pressed',String(value===0));
    if(custom){
      const img=new Image();img.src=custom;img.alt='';plus.append(img);
    }
    plus.onclick=()=>picker.click();group.append(plus);
  }
  function clearLock(){
    sha.value='';lockInvite.value='';irreversible.checked=false;
  }
  function reset(){
    ++changeId;status.textContent='';$('#send').hidden=true;
    $('#confirm').removeAttribute('href');$('#send textarea').value='';
    const path=slug(repo.value), base='https://github.com/'+path;
    $('#collab').hidden=!path;
    lock.hidden=$('#repo-links').hidden=mode!=='team'||!path;
    if(lock.hidden)lock.open=false;
    const locking=lock.open&&!lock.hidden;
    for(const input of [sha,lockInvite,irreversible])input.disabled=!locking;
    apply.hidden=mode!=='register'&&!locking;
    apply.textContent=locking?t('加密锁版请求','Encrypt lock request','Anfrage verschlüsseln'):
      t('加密报名信息','Encrypt registration','Anmeldung verschlüsseln');
    for(const [id,suffix] of Object.entries({collab:'/settings/access',upload:'/upload/main',versions:'/commits/main/',results:'/releases'})){
      const link=$('#'+id);
      if(path)link.href=base+suffix;else link.removeAttribute('href');
    }
    if(mode==='team'&&repo.value&&!path)status.textContent=badRepo();
  }
  lock.ontoggle=()=>{
    if(mode!=='team'||!dialog.open)return;
    if(!lock.open)clearLock();
    reset();
  };
  const badRepo=()=>t('请输入本队仓库首页链接。','Enter your team repository URL.','Gebt die URL eures Team-Repositorys ein.');
  function display(which){
    mode=which;
    const registration=which==='register';
    $('#entry-title').textContent=$('.actions [data-route="'+mode+'"]').textContent;
    $('#enroll').hidden=!registration;
    if(registration){
      resize();badges(custom&&!form.elements.badge?.value?0:Number(form.elements.badge?.value||1));
    }
    $$('#enroll input').forEach(el=>el.disabled=!registration);
    reset();
    if(!dialog.open)dialog.showModal();
  }
  $('#dismiss').onclick=()=>dialog.close();
  dialog.onclose=()=>{
    ++pictureId;custom='';names.length=0;list.replaceChildren();$('#badges').replaceChildren();
    form.reset();lock.open=false;clearLock();
    form.elements.invite.value='';form.elements.team.value='';count.value='2';repo.value=remembered;
    apply.disabled=false;reset();
  };
  let remembered='';
  function remember(){
    remembered=slug(repo.value)?repo.value.trim():'';
    try{
      if(remembered)sessionStorage.setItem('kinetik-repository',remembered);
      else sessionStorage.removeItem('kinetik-repository');
    }catch{}
  }
  try{const prior=sessionStorage.getItem('kinetik-repository');if(prior&&slug(prior))repo.value=remembered=prior;}catch{}
  $('#repo-links').addEventListener('click',e=>{if(e.target.closest('a'))remember();});
  $('#confirm').onclick=()=>remember();
  count.addEventListener('input',resize);
  form.addEventListener('input',e=>{
    if(e.target===repo){
      if(!repo.value.trim())remember();
      lock.open=false;clearLock();
    }
    if(e.target===sha||e.target===lockInvite)irreversible.checked=false;
    if(e.target.name==='badge')$('#custom-badge').setAttribute('aria-pressed','false');
    reset();
  });
  picker.onchange=async()=>{
    const file=picker.files[0];if(!file)return;
    const id=++pictureId;
    reset();picker.value='';apply.disabled=true;
    try{
      if(!['image/jpeg','image/png','image/webp'].includes(file.type)||file.size>2097152)throw Error();
      const image=await createImageBitmap(file);
      try{
        if(id!==pictureId)return;
        if(image.width!==image.height||image.width>2048||!image.width)throw Error();
        const canvas=document.createElement('canvas');
        canvas.width=canvas.height=Math.min(144,image.width);
        canvas.getContext('2d').drawImage(image,0,0,canvas.width,canvas.height);
        const data=canvas.toDataURL('image/webp',.87);
        if(data.length>32000)throw Error();
        custom=data;badges(0);
      }finally{image.close();}
    }catch{
      if(id===pictureId)status.textContent=t('请用正方形 PNG、JPG 或 WebP，最大 2048 px、2 MB。','Choose a square PNG, JPEG or WebP up to 2048 px and 2 MB.','Quadratisches PNG, JPEG oder WebP bis 2048 px und 2 MB wählen.');
    }finally{if(id===pictureId)apply.disabled=false;}
  };
  $('#copy').onclick=async()=>{
    const box=$('#send textarea'), id=changeId;
    try{
      await navigator.clipboard.writeText(box.value);
      if(id===changeId)status.textContent=t('已复制，请粘贴到 Issue 正文。','Copied. Paste into the issue body.','Kopiert. Bitte ins Issue einfügen.');
    }catch{if(id===changeId){box.hidden=false;box.focus();box.select();}}
  };
  const printable=value=>value.trim().replace(/\p{Zs}/gu,' ');
  form.onsubmit=async e=>{
    e.preventDefault();
    const locking=mode==='team';
    if(sending||apply.disabled||(locking&&(!lock.open||lock.hidden)))return;
    const path=slug(repo.value);
    reset();
    if(!path){status.textContent=badRepo();return;}
    const invite=(locking?lockInvite:form.elements.invite).value.trim().toUpperCase();
    if(!/^[A-F0-9]{12}$/.test(invite)){
      status.textContent=t('请检查 12 位赛事邀请码。','Check your 12-character code.','Bitte den 12-stelligen Code prüfen.');return;
    }
    let record;
    if(locking){
      const commit=sha.value.trim().toLowerCase();
      if(!/^[a-f0-9]{40}$/.test(commit)){
        status.textContent=t('请粘贴完整的 40 位提交 SHA。','Paste the full 40-character commit SHA.','Bitte die vollständige Commit-SHA mit 40 Zeichen einfügen.');return;
      }
      if(!irreversible.checked){
        status.textContent=t('请确认锁定后不可更改。','Confirm the lock is final.','Bitte die endgültige Wahl bestätigen.');return;
      }
      record={repo:path,invite,lock:commit};
    }else{
      const team=printable(form.elements.team.value),roster=[...list.children].map(el=>printable(el.value));
      if([...team].length<2||roster.length!==count.valueAsNumber||roster.some(s=>!s)||[team,...roster].some(s=>/[\p{C}\p{Zl}\p{Zp}]/u.test(s))){
        status.textContent=t('请补全队名和名单。','Complete your team name and roster.','Bitte Teamname und Liste vervollständigen.');return;
      }
      const preset=Number(form.elements.badge.value);
      record={team,repo:path,invite,roster,...(preset?{preset}:{icon:custom})};
    }
    const id=changeId;
    sending=true;apply.disabled=true;
    try{
      const body=await window.KinetikEnvelope(record);
      if(id!==changeId)return;
      if(body.length>60000)throw Error();
      const title=locking?'KINETIK Arena / Lock':'KINETIK Arena / Registration';
      const base='https://github.com/'+path+'/issues/new?title='+encodeURIComponent(title);
      const full=base+'&body='+encodeURIComponent(body), short=full.length<1900;
      $('#confirm').href=short?full:base;
      $('#copy').hidden=short;$('#send textarea').hidden=true;
      $('#send textarea').value=short?'':body;
      apply.hidden=true;$('#send').hidden=false;
      status.textContent=short?
        t('请在本队私有仓库点 Create 提交 Issue。','Choose Create in your private repository to submit the issue.','Im privaten Repository auf „Create“ klicken, um das Issue abzusenden.'):
        t('请复制加密内容，粘贴到 GitHub 的 Issue 正文并确认。','Copy the encrypted data and paste it into the GitHub issue before submitting.','Kopiert die verschlüsselten Daten vor dem Absenden in das GitHub-Issue.');
    }catch{
      if(id===changeId)status.textContent=t('加密未完成，未发送。请使用最新版浏览器重试。','Encryption failed. Nothing sent. Retry in an up-to-date browser.','Verschlüsselung fehlgeschlagen. Nichts gesendet. Bitte einen aktuellen Browser verwenden.');
    }finally{sending=false;apply.disabled=false;}
  };

  function directory(rows,origin,failed=false){
    const ul=$('#team-list');ul.replaceChildren();
    for(const r of rows){
      if(!r.name||!['CN','DE'].includes(r.country))continue;
      const el=document.createElement('li'),img=new Image(),name=document.createElement('b'),info=document.createElement('span');
      img.alt='';img.loading='lazy';
      img.src=origin&&/^\/api\/public\/icons\/[a-f0-9]{24}\/[a-f0-9]{64}\.webp$/.test(r.icon_url)?origin+r.icon_url:
          !origin&&/^data:image\/webp;base64,[A-Za-z0-9+/=]+$/.test(r.icon)?r.icon:'./badge-'+([1,2,3,4,5,6].includes(r.preset)?r.preset:1)+'.svg';
      name.textContent=r.name;
      info.textContent=(r.country==='CN'?t('中国','China','China'):t('德国','Germany','Deutschland'))+
        (r.count?' · '+r.count+t(' 人',r.count===1?' member':' members',r.count===1?' Mitglied':' Mitglieder'):'');
      el.append(img,name,info);ul.append(el);
    }
    const n=ul.children.length;
    $('#team-count').textContent=n?n+t(' 支队伍',n===1?' team':' teams',n===1?' Team':' Teams'):failed?
      t('暂时无法载入','Unavailable','Nicht verfügbar'):t('暂无已确认队伍','No teams confirmed yet','Noch keine Teams bestätigt');
  }
  let teams;
  window.KinetikEntry=(index,origin)=>{
    language=index;
    if(origin){
      teams??=fetch(origin+'/api/public/teams',{credentials:'omit',cache:'no-store',referrerPolicy:'no-referrer'})
        .then(r=>{if(!r.ok)throw Error();return r.json();}).then(data=>data.teams);
      teams.then(rows=>directory(rows,origin)).catch(()=>{teams=null;directory([],origin,true);});
      return;
    }
    directory(window.KINETIK_TEAMS||[]);
    $$('[data-route]').forEach(el=>{
      el.hidden=false;el.href='#entry';el.setAttribute('aria-haspopup','dialog');
      el.onclick=e=>{e.preventDefault();display(el.dataset.route);};
    });
    $$('[data-field]').forEach(el=>el.textContent=labels[el.dataset.field][language]);
    $('#dismiss').setAttribute('aria-label',t('关闭','Close','Schließen'));
    $('#collab').textContent=t('管理访问权限','Manage access','Zugriff verwalten');
    $('#copy').textContent=t('复制加密内容','Copy encrypted data','Verschlüsselte Daten kopieren');
    $('#confirm').textContent=t('前往 GitHub 确认','Confirm on GitHub','Auf GitHub bestätigen');
    $('#upload').textContent=t('在 GitHub 上传代码','Upload on GitHub','Auf GitHub hochladen');
    $('#versions').textContent=t('版本与试跑状态','Versions and status','Versionen und Status');
    $('#results').textContent=t('回放与日志','Replays and logs','Videos und Protokolle');
  };
})();

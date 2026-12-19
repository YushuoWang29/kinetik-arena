// Local-only registration file. No accounts, invite codes, network or storage.
window.KinetikEntry = language => {
  'use strict';
  const dialog=document.querySelector('#entry'), form=dialog.querySelector('form');
  const count=form.elements.count, picker=form.elements.icon, list=form.querySelector('#roster');
  const badges=form.querySelector('#badges'), status=form.querySelector('#entry-result');
  const t=(...words)=>words[language()];
  const names=[];
  function resize(){
    for(const [i,el] of [...list.children].entries())names[i]=el.value;
    const size=count.valueAsNumber;
    if(!Number.isInteger(size)||size<1||size>64)return;
    list.replaceChildren();
    for(let i=0;i<size;i++){
      const input=document.createElement('input');
      input.autocomplete='off';input.required=true;input.maxLength=64;input.value=names[i]||'';
      input.placeholder=t('队员 ','Member ','Mitglied ')+(i+1);
      input.setAttribute('aria-label',input.placeholder);
      list.append(input);
    }
  }
  function option(id,url,label){
    const item=document.createElement('label'), button=document.createElement('input'), img=new Image();
    button.type='radio';button.name='badge';button.value=id;button.setAttribute('aria-label',label);
    button.checked=id===1;img.src=url;img.alt='';item.append(button,img);badges.append(item);
    return button;
  }
  let ticket=0, custom, icon;
  function draw(){
    const previous=form.elements.badge?.value||'1';
    badges.replaceChildren();
    for(let i=1;i<=6;i++)option(i,'./badge-'+i+'.svg',t('预设 ','Preset ','Vorlage ')+i);
    if(icon)custom=option(0,icon,t('自定义','Custom','Eigenes Logo'));
    form.elements.badge.value=previous;
  }
  document.querySelector('#prepare').onclick=()=>{resize();draw();status.textContent='';dialog.showModal();};
  document.querySelector('#dismiss').onclick=()=>dialog.close();
  count.addEventListener('input',resize);
  picker.onchange=async()=>{
    const file=picker.files[0];
    if(!file)return;
    const id=++ticket, save=form.querySelector('[type=submit]');
    status.textContent='';picker.value='';save.disabled=true;
    try{
      if(!['image/jpeg','image/png','image/webp'].includes(file.type)||file.size>2097152)throw Error();
      const data=await new Promise((resolve,reject)=>{
        const r=new FileReader();r.onload=()=>resolve(r.result);r.onerror=reject;r.readAsDataURL(file);
      });
      const img=new Image();img.src=data;await img.decode();
      if(!img.naturalWidth||img.naturalWidth!==img.naturalHeight||img.naturalWidth>2048)throw Error();
      if(id!==ticket)return;
      icon=data;draw();custom.checked=true;
    }catch{
      if(id===ticket)status.textContent=t('请选择符合尺寸和格式的正方形图片。','Choose a square image within the limits.','Bitte ein quadratisches Bild im angegebenen Format wählen.');
    }finally{if(id===ticket)save.disabled=false;}
  };
  form.onsubmit=e=>{
    e.preventDefault();
    if(form.querySelector('[type=submit]').disabled)return;
    const team=form.elements.team.value.trim(), roster=[...list.children].map(el=>el.value.trim());
    const preset=+form.elements.badge.value;
    if(team.length<2||roster.length!==count.valueAsNumber||roster.some(s=>!s)||[team,...roster].some(s=>/[\p{C}\p{Zl}\p{Zp}]/u.test(s))){
      status.textContent=t('请补全队名和名单。','Complete the team name and roster.','Bitte Teamname und Liste vervollständigen.');return;
    }
    const data={format:'kinetik-team-v1',team,count:roster.length,roster,...(preset?{preset}:{icon})};
    const link=document.createElement('a');
    link.href=URL.createObjectURL(new Blob([JSON.stringify(data,null,2)],{type:'application/json'}));
    link.download='kinetik-team.json';link.click();setTimeout(()=>URL.revokeObjectURL(link.href),5000);
    status.textContent=t('已生成报名文件，尚未提交。','File prepared. Registration is still pending.','Datei erstellt. Die Anmeldung steht noch aus.');
  };
};

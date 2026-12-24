const labels={zh:['复制','已复制','已选中'],en:['Copy','Copied','Selected'],de:['Kopieren','Kopiert','Markiert']}[document.documentElement.lang.slice(0,2)];
for(const block of document.querySelectorAll('pre,td:last-child')){
  const code=block.querySelector('code');
  if(!code)continue;
  const btn=document.createElement('button');
  btn.className='copy';
  btn.textContent=labels[0];
  btn.addEventListener('click',async()=>{
    try{
      await navigator.clipboard.writeText(code.textContent.trim());
      btn.textContent=labels[1];
    }catch{
      const range=document.createRange();
      range.selectNodeContents(code);
      getSelection().removeAllRanges();getSelection().addRange(range);
      btn.textContent=labels[2];
    }
    setTimeout(()=>btn.textContent=labels[0],1600);
  });
  block.append(btn);
}

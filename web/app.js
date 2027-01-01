'use strict';
(() => {
  const $ = (s, root=document) => root.querySelector(s);
  const all = (s, root=document) => [...root.querySelectorAll(s)];
  const on = (s, fn) => all(s).forEach(el => el.addEventListener('click', fn));
  const html = document.documentElement;
  const lessons = window.lessons, find = id => lessons.find(l=>l.id===id);
  const current = find(document.body.dataset.page);
  const key = 'ae.v1';
  const article = $('article');
  const storage = {
    read(k) { try { return localStorage.getItem(k); } catch { return null; } },
    write(k,v) { try { localStorage.setItem(k,v); return true; } catch { return false; } }
  };
  const bound = (x,lo,hi) => Number.isFinite(x) ? Math.max(lo,Math.min(x,hi)) : lo;
  let toastTimer;
  function notify(text) {
    const status=$('.toast');
    status.textContent=text;
    clearTimeout(toastTimer);
    toastTimer=setTimeout(()=>status.textContent='',3300);
  }

  function normalize(data) {
    if (!data || data.version!==1 || !data.pages || typeof data.pages!=='object') throw Error('format');
    const pages=Object.create(null);
    for (const {id} of lessons) {
      const p=data.pages[id];
      if (!p || typeof p!=='object') continue;
      pages[id]={
        done:p.done===true, saved:p.saved===true,
        y:bound(p.y,0,1e7), progress:bound(p.progress,0,1), ratio:bound(p.ratio,-6,1),
        at:typeof p.at==='string' ? p.at.slice(0,200):'',
        anchor:typeof p.anchor==='string' ? p.anchor.slice(0,500):'',
        delta:bound(p.delta,-1e6,1e6), opened:Array.isArray(p.opened)?p.opened.filter(Number.isInteger).slice(0,100):[]
      };
    }
    return {version:1,last: find(data.last)?.id||'', pages};
  }
  function readState() {
    try {return normalize(JSON.parse(storage.read(key)));}
    catch {return {version:1,last:'',pages:Object.create(null)};}
  }
  let state=readState(), warned=false;
  function commit() {
    if (!storage.write(key,JSON.stringify(state)) && !warned) {
      warned=true;
      notify('Trình duyệt không cho lưu. Hãy tải bản sao tiến độ trước khi thoát.');
    }
  }
  const here=()=>state.pages[current.id] ??= {};
  function draw() {
    const done = lessons.filter(l=>state.pages[l.id]?.done).length;
    all('[data-count]').forEach(el=>el.textContent=done);
    all('[data-percent]').forEach(el=>el.textContent=Math.round(done/lessons.length*100)+'%');
    all('progress').forEach(el=>el.value=done);
    const last=find(state.last);
    const target = last && state.pages[last.id]?.done ?
      (lessons.find(l=>l.index>last.index&&!state.pages[l.id]?.done) || lessons.find(l=>!state.pages[l.id]?.done) || last) :
      last || lessons[0];
    all('[data-start]').forEach(link=>{
      link.href=target.url;
      $('span',link).textContent=done===lessons.length?'Ôn lại bài học':last?'Học tiếp bài '+target.id:'Bắt đầu học';
    });
    if ($('[data-last]')) $('[data-last]').textContent=last?target.title:'';
    for (const a of all('[data-lesson]')) {
      const id=a.dataset.lesson, p=state.pages[id];
      a.classList.toggle('done',!!p?.done);
      a.classList.toggle('selected', id===(current||target).id);
      if (current?.id===id) a.setAttribute('aria-current','page');
      const amount=Math.round(100*(p?.progress||0));
      const time=$('.time',a);
      if(time && p?.done) time.textContent='Hoàn thành';
      else if(time && amount>0) {
        a.classList.add('in-progress');
        time.textContent='Đã đọc '+amount+'%';
      }
    }
    for (const section of all('[data-chapter]')) {
      $('.cnum b',section).textContent=all('.done',section).length;
    }
    if(current) {
      const p=here();
      $('[data-save]').setAttribute('aria-pressed',String(!!p.saved));
      $('[data-save]').setAttribute('aria-label',p.saved?'Bỏ lưu bài':'Lưu bài');
      $('[data-complete]').setAttribute('aria-pressed',String(!!p.done));
      $('[data-complete] span').textContent=p.done?'Đã hoàn thành':'Đánh dấu đã học xong';
    }
    const saved=$('[data-saved]');
    if(saved) {
      saved.replaceChildren();
      for (const l of lessons.filter(l=>state.pages[l.id]?.saved)) {
        const a=document.createElement('a');
        a.href=l.url;
        a.textContent=l.id+' · '+l.title;
        saved.append(a);
      }
      if (!saved.childElementCount) saved.textContent='Nhấn biểu tượng đánh dấu ở đầu bài để lưu những bài bạn muốn xem lại.';
      const section=location.hash.match(/^#chang-(\d+)$/);
      const chapter=section ? Number(section[1])-1 : target.chapter;
      const group=all('[data-chapter]')[chapter];
      if(group) {
        if (chapter>0) $('[data-chapter]').open=false;
        group.open=true;
        if(section) requestAnimationFrame(()=>group.scrollIntoView());
      }
    }
  }
  on('[data-complete]',()=>{
    const p=here();
    p.done=!p.done;
    commit();draw(); notify(p.done?'Đã đánh dấu hoàn thành bài '+current.id:'Đã bỏ đánh dấu hoàn thành');
  });
  on('[data-save]',()=>{
    const p=here();
    p.saved=!p.saved;
    commit();draw();notify(p.saved?'Đã thêm vào Bài đã lưu':'Đã bỏ lưu bài');
  });
  on('[data-expand]',e=>{
    const groups=all('[data-chapter]');
    const open=groups.some(g=>!g.open);
    groups.forEach(g=>g.open=open);
    e.currentTarget.firstChild.nodeValue=open?'Thu gọn ':'Mở tất cả ';
  });

  // Changing devices is explicit. Nothing is sent to a server or put in a URL.
  const transfer=$('#transfer');
  on('[data-transfer]',()=>transfer.showModal());
  on('[data-export]',()=>{
    const a=document.createElement('a');
    const blob = new Blob([JSON.stringify(state)], {type:'application/json'});
    a.href=URL.createObjectURL(blob);
    a.download='ai-engineering-progress.json';
    a.click(); setTimeout(()=>URL.revokeObjectURL(a.href),30000);
  });
  $('[data-import]').addEventListener('change',async e=>{
    const file=e.target.files[0];e.target.value='';
    if(!file)return;
    try {
      if(file.size>2e6) throw Error();
      const next=normalize(JSON.parse(await file.text()));
      if(!Object.keys(next.pages).length) throw Error();
      const n=Object.values(next.pages).filter(p=>p.done).length;
      if(!confirm(`Dùng bản sao có ${n} bài đã hoàn thành để thay tiến độ trên máy này?`))return;
      if(!storage.write(key,JSON.stringify(next))) throw Error();
      location.reload();
    } catch {transfer.close();notify('Không nhập được tệp. Tiến độ hiện tại được giữ nguyên.');}
  });

  // Bind reader controls.
  function drawer(open) {
    if (!$('[data-menu]')) return;
    document.body.classList.toggle('drawer-open',open);
    $('[data-menu]').setAttribute('aria-expanded',String(open));
    if(open) $('.rail [data-close]').focus();
  }
  on('[data-menu]',()=>drawer(!document.body.classList.contains('drawer-open')));
  on('[data-close]',e=>{const dialog=e.target.closest('dialog');if(dialog) dialog.close();else drawer(false);});
  all('dialog').forEach(d=>d.addEventListener('click',e=>{
    if(e.target!==d)return;
    const r=d.getBoundingClientRect();
    if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)d.close();
  }));
  on('[data-theme]',()=>{
    html.dataset.mode=html.dataset.mode==='dark'?'light':'dark';
    storage.write('ae.theme',html.dataset.mode);
  });
  on('button[data-font]',()=>{
    const before=position();
    html.dataset.font=({normal:'large',large:'small',small:'normal'})[html.dataset.font]||'normal';
    storage.write('ae.font',html.dataset.font);
    restore(before);
  });
  on('[data-copy]',async e=>{
    const btn=e.currentTarget, code=$('code',btn.closest('.snippet'));
    try {
      await navigator.clipboard.writeText(code.textContent);btn.textContent='Đã chép';
      setTimeout(()=>btn.textContent='Sao chép',1500);
    } catch {
      const range=document.createRange();range.selectNodeContents(code);
      getSelection().removeAllRanges();getSelection().addRange(range);notify('Đã chọn mã, hãy dùng lệnh sao chép.');
    }
  });
  const zoom=$('#zoom'), canvas=$('.canvas');
  on('[data-enlarge]',e=>{
    const picture=$('svg,img',e.currentTarget.closest('figure,.photo'));
    if(!picture)return;
    const copy=picture.cloneNode(true);
    copy.removeAttribute('style');copy.removeAttribute('height');
    canvas.replaceChildren(copy);
    zoom.showModal();
    copy.style.width=Math.max(360,canvas.clientWidth-40)+'px';
  });
  on('[data-scale]',e=>{
    const el=canvas.firstElementChild;
    el.style.width=bound(el.getBoundingClientRect().width*1.35**Number(e.currentTarget.dataset.scale),220,6000)+'px';
  });

  const search=$('#search'), input=$('input',search), results=$('[data-results]');
  const fold=s=>s.toLowerCase().normalize('NFD').replace(/\p{M}/gu,'').replaceAll('đ','d');
  const bodies = lessons.map(l=>fold(l.text || ""));
  function showResults(){
    const q=fold(input.value.trim());
    results.replaceChildren();
    const matches=lessons.map(l=>{
      const label=fold(l.id+' '+l.title);
      const sub=l.headings.find(s=>fold(s).includes(q));
      return {l,sub,score:label.startsWith(q)?3:label.includes(q)?2:sub?1:bodies[l.index].includes(q)?0.5:0};
    }).filter(x=>x.score).sort((a,b)=>b.score-a.score);
    for(const {l,score,sub} of matches){
      const a=document.createElement('a');
      a.href=l.url;a.dataset.result=l.id;
      a.textContent=l.id+' · '+l.title;
      if (score===1) {const s=document.createElement('small');s.textContent=sub;a.append(s);}
      results.append(a);
    }
    if(!matches.length) results.textContent='Chưa tìm thấy bài phù hợp. Hãy thử từ khóa ngắn hơn.';
  }
  function openSearch(){drawer(false);input.value='';showResults();search.showModal();input.focus();}
  on('[data-search]',openSearch);
  if(/Mac/i.test(navigator.platform)) $('.search kbd').textContent='⌘ K';
  input.addEventListener('input',showResults);
  document.addEventListener('keydown',e=>{
    if(e.key==='Escape')drawer(false);
    if((e.metaKey||e.ctrlKey)&&e.key.toLowerCase()==='k') {e.preventDefault();if(!$('dialog[open]'))openSearch();}
    if(search.open){
      if(e.key==='Enter'&&document.activeElement===input)$('a',results)?.click();
      if(e.key==='ArrowDown'||e.key==='ArrowUp'){
        e.preventDefault();
        const nodes=[input,...all('a',results)];
        nodes[bound(nodes.indexOf(document.activeElement)+(e.key==='ArrowDown'?1:-1),0,nodes.length-1)].focus();
      }
    }
  });
  if(current) {here();state.last=current.id;commit();}
  draw();
  window.addEventListener('storage',e=>{
    if(e.key!==key || document.hidden)return;
    if(!current){state=readState();draw();return;}
    const newer=readState();
    for(const id of Object.keys(newer.pages)){
      if(id!==current.id)state.pages[id]=newer.pages[id];
    }
  });
  window.addEventListener('pageshow',e=>{
    if(e.persisted) {state=readState();if(current)state.last=current.id;draw();}
  });
  if (!article) {
    document.addEventListener('visibilitychange',()=>{if(!document.hidden){state=readState();draw();}});
    return;
  }
  const selected=$('.rail .selected');
  if(selected && current && selected.offsetTop>$('.rail').clientHeight-100) $('.rail').scrollTop=selected.offsetTop-180;
  const answers=all('details',article);
  if(current)answers.forEach((d,n)=>{if(here().opened?.includes(n))d.open=true;});
  const headings=all('h2[id]',article);
  const blocks=Array.from(article.children).filter(node=>node.tagName!=='A' && node.tagName!=='HR');
  const seen=new Map();
  const anchors=blocks.map(el=>{
    const t=el.id || el.textContent.trim().replace(/\s+/g,' ').slice(0,64);
    const n=seen.get(t)||0;seen.set(t,n+1);
    return n+' '+t;
  });
  function position(){
    const line=100;
    let j=blocks.findLastIndex(el=>el.getBoundingClientRect().top<=line);
    const box=blocks[j]?.getBoundingClientRect();
    const h=headings.findLast(el=>el.getBoundingClientRect().top<=line);
    return { y:scrollY,at:anchors[j]||'',ratio:box?(line-box.top)/Math.max(1,box.height):0,
      anchor:h?.id||'',delta:h?h.getBoundingClientRect().top:0,
      opened:answers.flatMap((d,n)=>d.open?[n]:[]) };
  }
  function restore(pos){
    if(!pos?.y) return;
    const el=blocks[anchors.indexOf(pos.at)], h=pos.anchor && document.getElementById(pos.anchor);
    let top=pos.y;
    if (el) {const box=el.getBoundingClientRect();top=scrollY+box.top+box.height*pos.ratio-100;}
    else if(h)top=scrollY+h.getBoundingClientRect().top-pos.delta;
    scrollTo({top,behavior:'instant'});
  }
  let ready=false,timer;
  const fraction=()=>bound(scrollY/Math.max(1,document.documentElement.scrollHeight-innerHeight),0,1);
  function save(){
    if(!current||!ready||document.hidden&&readState().last!==current.id)return;
    const p=here();
    Object.assign(p,position(),{progress:Math.max(p.progress||0,fraction())});
    state.last=current.id;commit();
  }
  function track(){
    $('.line').style.transform='scaleX('+fraction()+')';
    const heading=headings.findLast(h=>h.getBoundingClientRect().top<=125) || headings[0];
    for(const link of all('.toc a'))link.classList.toggle('active',link.getAttribute('href')==='#'+heading?.id);
    clearTimeout(timer);timer=setTimeout(save,140);
  }
  window.addEventListener('scroll',track,{passive:true});
  answers.forEach(el=>el.addEventListener('toggle',track));
  window.addEventListener('pagehide',save);
  document.addEventListener('visibilitychange',()=>{
    if(document.hidden)save();
    else if(current){state=readState();state.last=current.id;here();draw();}
  });

  async function prepare(){
    if(window.Prism)Prism.highlightAllUnder(article);
    if(window.katex)for(const node of all('.formula',article)){
      katex.render(node.textContent,node,{throwOnError:false,trust:false,displayMode:node.classList.contains('display')});
    }
    if(window.mermaid){
      mermaid.initialize({startOnLoad:false,securityLevel:'strict',theme:'default',suppressErrorRendering:true});
      for (const [n,pre] of all('.mermaid',article).entries()){
        try{
          const {svg}=await mermaid.render('diagram'+n,pre.textContent);
          pre.innerHTML=svg;
        }catch{pre.closest('figure').classList.add('fallback');}
      }
    }
    await Promise.all([document.fonts.ready,...all('img',article).map(el=>el.decode().catch(()=>{}))]);
  }
  const pos=current && {...here()};
  let interacted=false;
  for(const event of ['wheel','touchstart','pointerdown','keydown']) window.addEventListener(event,()=>interacted=true,{once:true,passive:true});
  const paint=()=>new Promise(resolve=>requestAnimationFrame(resolve));
  function apply(){
    if(interacted)return;
    if(location.hash){
      let el;try{el=document.getElementById(decodeURIComponent(location.hash.slice(1)));}catch{return;}
      if(el){const d=el.closest('details');if(d)d.open=true;el.scrollIntoView();}
    }else if(current) restore(pos);
  }
  apply();
  Promise.race([prepare(),new Promise(resolve=>setTimeout(resolve,8000))])
    .catch(()=>notify('Một số nội dung được hiển thị ở dạng văn bản.'))
    .then(paint).then(()=>{apply();ready=true;track();});
})();

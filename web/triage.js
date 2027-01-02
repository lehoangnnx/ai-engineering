(() => {
  const byId=id=>document.getElementById('tr-'+id);
  const matrix=JSON.parse(byId('data').textContent);
  const groups={prior:['regression','vi','bitext','reserve'],vn:['regression','vi'],
    pairs:['pairs'],bank:['bank1','bank2']};
  function update(){
    const selected=byId('set').value, factor=Number(byId('cost').value);
    byId('factor').textContent=factor+' lần';
    const rows=matrix.filter(r=>r.model===byId('model').value &&
      (selected==='all'||groups[selected].includes(r.split)));
    const out=byId('out');
    out.replaceChildren();
    for(const [key,title] of [['intent','Yêu cầu mới'],['support','Hỗ trợ hoàn tiền']]){
      const [ok,fp,fn]=rows.reduce((acc,r)=>acc.map((v,i)=>v+r[key][i]),[0,0,0]);
      const card=document.createElement('div');
      card.dataset.metric=key;
      for(const [tag,value] of [['strong',title],['b',ok+'/'+(rows.length*32)+' đúng'],
        ['span',fp+' dương tính giả'],['span',fn+' bỏ sót'],['strong',fp*factor+fn+' điểm phạt']]){
        const line=document.createElement(tag);
        line.textContent=value;
        card.append(line);
      }
      out.append(card);
    }
  }
  for(const id of ['set','model','cost']) byId(id).addEventListener('input',update);
  update();
})();

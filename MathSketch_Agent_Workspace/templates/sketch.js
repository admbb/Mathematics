const query=new URLSearchParams(location.search);
const layout=query.get('layout')||'A', data=sketches[layout];
const theme=query.get('theme')||'color';
if(!['A','B','C'].includes(layout)||!['color','print'].includes(theme))throw Error('Use layout=A/B/C and theme=color/print');
document.documentElement.dataset.theme=theme;
document.querySelector('h1').textContent=document.title=data.title;
document.querySelector('footer').textContent='方法提炼：'+data.method;
const core=document.querySelector('article');
core.className=layout;
const el=(parent,tag,text='',cls='')=>{
  const node=document.createElement(tag);
  node.className=cls;node.textContent=text;parent.append(node);return node;
};
function formula(node,tex){
  if(tex)katex.render('\\displaystyle '+tex,node,{throwOnError:true,output:'htmlAndMathml'});
}
function solve(parent,item,prefix){
  const grid=el(parent,'div','','steps');
  for(const [left,op,right,note] of item.steps){
    for(const expr of [left,op,right])formula(el(grid,'span'),expr);
    el(grid,'aside',note?'（'+note+'）':'');
  }
  formula(el(el(parent,'div',prefix,'result'),'span'),item.answer);
}
if(layout==='A'){
  const box=el(core,'div','','observe');
  for(const expr of data.observation)formula(el(box,'div'),expr);
  el(box,'p',data.hint);solve(core,data,'最终结果：');
}else if(layout==='B'){
  const left=el(core,'section'), right=el(core,'section');
  el(left,'h2','几何示意图');left.style.width='100%';
  left.insertAdjacentHTML('beforeend',data.drawing);
  el(right,'h2','分步推导');el(right,'p',data.hint);solve(right,data,'最终结果：');
}else data.parts.forEach((item,i)=>{
  const col=el(core,'section');col.style.width='100%';
  el(col,'h2',item.heading);col.insertAdjacentHTML('beforeend',item.drawing);
  solve(col,item,'（'+(i+1)+'）结论：');
});
document.fonts.ready.then(()=>document.body.dataset.ready='true');

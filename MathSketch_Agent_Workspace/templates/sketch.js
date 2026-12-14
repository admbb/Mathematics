const query=new URLSearchParams(location.search);
const layout=query.get('layout')||'A', data=sketches[layout];
const theme=query.get('theme')||'color';
if(!['A','B','C'].includes(layout)||!['color','print'].includes(theme))throw Error('Use layout=A/B/C and theme=color/print');
document.documentElement.dataset.theme=theme;
document.title=data.title;
renderMixedText(document.querySelector('h1'),data.title);
renderMixedText(document.querySelector('footer'),'方法提炼：'+data.method);
const core=document.querySelector('article');
core.className=layout;
const el=(parent,tag,text='',cls='')=>{
  const node=document.createElement(tag);
  node.className=cls;renderMixedText(node,text);parent.append(node);return node;
};
function formula(node,tex){
  if(tex)node.innerHTML=renderFormula('\\displaystyle '+tex);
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
// Use <text data-tex="V_{\text{水}}" x="..." y="..."> for centered math labels.
for(const label of core.querySelectorAll('svg text')){
  if(!label.hasAttribute('data-tex')){
    checkDisplaySource(label.textContent);
    continue;
  }
  const box=document.createElementNS('http://www.w3.org/2000/svg','foreignObject');
  const size=parseFloat(getComputedStyle(label).fontSize);
  const width=Number(label.dataset.width)||size*10, height=size*4;
  box.setAttribute('x',label.x.baseVal.getItem(0).value-width/2);
  box.setAttribute('y',label.y.baseVal.getItem(0).value-height/2);
  box.setAttribute('width',width);
  box.setAttribute('height',height);
  if(label.hasAttribute('transform'))box.setAttribute('transform',label.getAttribute('transform'));
  const body=document.createElement('div');
  Object.assign(body.style,{height:'100%',display:'grid',placeItems:'center',
    color:getComputedStyle(label).fill,fontSize:size+'px'});
  body.innerHTML=renderFormula(label.dataset.tex);
  box.append(body);
  label.replaceWith(box);
}
document.fonts.ready.then(()=>document.body.dataset.ready='true');

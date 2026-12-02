/* Tour guiado das demonstrações. Uso:
   Tour.config({id:"km", passos:[{alvo:".tabs", titulo:"...", texto:"...", antes:function(){}}]});
   Abre sozinho na primeira visita (fora de iframe). Botões [data-tour] reabrem.
   A página pai pode pedir o tour com postMessage({tour:"iniciar"}). */
(function(){
"use strict";
var C=null,i=0,el={},alvoAtual=null,ativo=false,origem=null;
function q(s){if(!s)return null;if(typeof s==="function")return s();return document.querySelector(s)}
function chave(){return "tour:"+C.id}
function visto(){try{return localStorage.getItem(chave())==="1"}catch(e){return false}}
function marcar(){try{localStorage.setItem(chave(),"1")}catch(e){}}
function mk(tag,cls,pai){var e=document.createElement(tag);if(cls)e.className=cls;(pai||document.body).appendChild(e);return e}
function montar(){
 el.bloq=mk("div","tour-bloq");
 el.luz=mk("div","tour-luz");
 el.bal=mk("div","tour-balao");el.bal.setAttribute("role","dialog");el.bal.setAttribute("aria-modal","true");el.bal.setAttribute("aria-live","polite");
 el.seta=mk("i","tour-seta",el.bal);
 el.tp=mk("div","tp",el.bal);el.h=mk("h4","",el.bal);el.p=mk("p","",el.bal);
 el.pts=mk("div","pontos",el.bal);
 var tb=mk("div","tb",el.bal);
 el.pula=mk("button","pula",tb);el.pula.type="button";el.pula.textContent="Pular tour";
 mk("span","esp",tb);
 el.ant=mk("button","",tb);el.ant.type="button";el.ant.textContent="Voltar";
 el.prox=mk("button","ir",tb);el.prox.type="button";
 el.pula.onclick=fechar;el.ant.onclick=function(){ir(i-1)};el.prox.onclick=function(){i<C.passos.length-1?ir(i+1):fechar()};
 el.bloq.onclick=function(){el.prox.focus()};
}
function desmontar(){["bloq","luz","bal"].forEach(function(k){if(el[k])el[k].remove()});el={}}
function ir(n){if(n<0||n>=C.passos.length)return;i=n;var p=C.passos[i];
 if(p.antes){try{p.antes()}catch(e){}}
 setTimeout(function(){alvoAtual=q(p.alvo);
  if(alvoAtual){var r=alvoAtual.getBoundingClientRect();if(r.top<70||r.bottom>innerHeight-20)alvoAtual.scrollIntoView({block:r.height>innerHeight*.6?"start":"center",behavior:"instant"})}
  el.tp.textContent=(i+1)+" de "+C.passos.length;el.h.textContent=p.titulo;el.p.textContent=p.texto;
  el.pts.innerHTML=C.passos.map(function(_,k){return '<i class="'+(k===i?"on":"")+'"></i>'}).join("");
  el.ant.hidden=i===0;el.pula.hidden=i===C.passos.length-1;
  el.prox.textContent=i===C.passos.length-1?(p.fim||"Começar a usar"):"Próximo";
  posicionar();el.prox.focus({preventScroll:true});},p.antes?150:0)}
function posicionar(){if(!ativo)return;var vw=innerWidth,vh=innerHeight,pad=6,b=el.bal;
 if(!alvoAtual||!alvoAtual.getClientRects().length){el.luz.className="tour-luz centro";el.seta.style.display="none";
  b.style.left=Math.max(12,(vw-b.offsetWidth)/2)+"px";b.style.top=Math.max(12,(vh-b.offsetHeight)/2)+"px";return}
 var r=alvoAtual.getBoundingClientRect(),t=Math.max(r.top-pad,4),bt=Math.min(r.bottom+pad,vh-4);
 el.luz.className="tour-luz";el.luz.style.left=(r.left-pad)+"px";el.luz.style.top=t+"px";el.luz.style.width=(r.width+pad*2)+"px";el.luz.style.height=Math.max(bt-t,8)+"px";
 var bw=b.offsetWidth,bh=b.offsetHeight,g=14,top,emb;
 var left=Math.min(Math.max(12,r.left+r.width/2-bw/2),vw-bw-12);
 if(bt+g+bh<=vh-8){top=bt+g;emb=true}else if(t-g-bh>=8){top=t-g-bh;emb=false}
 else{emb=null;top=Math.min(Math.max(8,t),vh-bh-8);
  if(r.right+pad+g+bw<=vw-8)left=r.right+pad+g;else if(r.left-pad-g-bw>=8)left=r.left-pad-g-bw;else top=Math.max(8,vh-bh-8)}
 b.style.left=left+"px";b.style.top=top+"px";
 if(emb===null){el.seta.style.display="none";return}
 el.seta.style.display="block";var sx=Math.min(Math.max(r.left+r.width/2-left-7,16),bw-30);
 el.seta.style.left=sx+"px";el.seta.style.top=emb?"-7px":"";el.seta.style.bottom=emb?"":"-7px"}
function tecla(e){if(!ativo)return;
 if(e.key==="Escape"){e.preventDefault();fechar()}
 else if(e.key==="ArrowRight"){e.preventDefault();el.prox.click()}
 else if(e.key==="ArrowLeft"){e.preventDefault();ir(i-1)}
 else if(e.key==="Tab"){var f=[el.pula,el.ant,el.prox].filter(function(x){return!x.hidden});var k=f.indexOf(document.activeElement);e.preventDefault();f[(k+(e.shiftKey?-1:1)+f.length)%f.length].focus()}}
function iniciar(){if(!C||ativo)return;origem=document.activeElement;ativo=true;montar();ir(0)}
function fechar(){if(!ativo)return;ativo=false;marcar();desmontar();if(C.aoFechar){try{C.aoFechar()}catch(e){}}
 if(origem&&origem.focus)origem.focus({preventScroll:true})}
var rq;function re(){if(!ativo)return;cancelAnimationFrame(rq);rq=requestAnimationFrame(posicionar)}
addEventListener("resize",re);addEventListener("scroll",re,true);addEventListener("keydown",tecla,true);
addEventListener("message",function(e){if(e.data&&e.data.tour==="iniciar"&&(e.origin===location.origin||e.origin==="null"))iniciar()});
document.addEventListener("click",function(e){var b=e.target.closest&&e.target.closest("[data-tour]");if(b){e.preventDefault();iniciar()}});
window.Tour={config:function(c){C=c;var dentro=false;try{dentro=window.self!==window.top}catch(e){dentro=true}
  if(!dentro&&!visto()&&!/[?&]semtour/.test(location.search))setTimeout(iniciar,500)},
 iniciar:iniciar,fechar:fechar};
})();

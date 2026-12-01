/* Guia e workflow em janela no próprio site, e tour da demo embutida */
(function(){
"use strict";
var d=document.getElementById("leitor");
if(d&&d.showModal){
 var abas=d.querySelectorAll("[data-aba]"),pans=d.querySelectorAll("[data-painel]"),dl=document.getElementById("leitorPdf"),corpo=d.querySelector(".leitor-corpo"),origem=null;
 var mostra=function(k){abas.forEach(function(b){b.setAttribute("aria-selected",String(b.getAttribute("data-aba")===k))});
  pans.forEach(function(p){p.hidden=p.getAttribute("data-painel")!==k});
  dl.href=dl.getAttribute("data-"+k);corpo.scrollTop=0;
  if(location.hash!=="#"+k)history.replaceState(null,"","#"+k)};
 var abre=function(k){if(!d.open){origem=document.activeElement;d.showModal()}mostra(k);d.querySelector('[data-aba="'+k+'"]').focus()};
 d.addEventListener("close",function(){if(/^#(guia|workflow)$/.test(location.hash))history.replaceState(null,"",location.pathname+location.search);if(origem&&origem.focus)origem.focus({preventScroll:true})});
 d.addEventListener("click",function(e){if(e.target===d)d.close()});
 d.querySelector(".leitor-fechar").addEventListener("click",function(){d.close()});
 d.querySelector(".leitor-abas").addEventListener("keydown",function(e){if(e.key!=="ArrowRight"&&e.key!=="ArrowLeft")return;var k=d.querySelector('[data-aba][aria-selected="true"]').getAttribute("data-aba")==="guia"?"workflow":"guia";mostra(k);d.querySelector('[data-aba="'+k+'"]').focus()});
 document.addEventListener("click",function(e){var b=e.target.closest("[data-abrir]");if(b){e.preventDefault();abre(b.getAttribute("data-abrir"));return}
  var a=e.target.closest("[data-aba]");if(a)mostra(a.getAttribute("data-aba"))});
 var porHash=function(){var m=/^#(guia|workflow)$/.exec(location.hash);if(m)abre(m[1])};
 addEventListener("hashchange",porHash);porHash();
}
document.addEventListener("click",function(e){var b=e.target.closest("[data-tour-frame]");if(!b)return;
 var f=document.querySelector(".fone iframe");if(!f)return;f.scrollIntoView({block:"center",behavior:"smooth"});
 setTimeout(function(){try{f.contentWindow.postMessage({tour:"iniciar"},"*")}catch(x){}},450)});
})();

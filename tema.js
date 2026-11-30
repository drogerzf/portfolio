/* Tema claro/escuro: segue o sistema até a pessoa escolher; a escolha fica neste navegador */
(function(){
  var K="tema",root=document.documentElement;
  function ler(){try{return localStorage.getItem(K)}catch(e){return null}}
  function gravar(v){try{localStorage.setItem(K,v)}catch(e){}}
  function sistemaEscuro(){return !!(window.matchMedia&&matchMedia("(prefers-color-scheme: dark)").matches)}
  function atual(){return root.getAttribute("data-theme")||(sistemaEscuro()?"dark":"light")}
  function aplicar(v){if(v==="light"||v==="dark")root.setAttribute("data-theme",v);atualizarBotao()}
  var SOL='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>';
  var LUA='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/></svg>';
  var btn=null;
  function atualizarBotao(){if(!btn)return;var e=atual()==="dark";btn.innerHTML=e?SOL:LUA;var t=e?"Mudar para o tema claro":"Mudar para o tema escuro";btn.setAttribute("aria-label",t);btn.title=t}
  aplicar(ler());
  window.addEventListener("storage",function(e){if(e.key===K)aplicar(e.newValue)});
  function montar(){
    var alvo=document.querySelector(".topbar .wrap");if(!alvo)return;
    btn=document.createElement("button");btn.type="button";btn.className="tema-btn";
    btn.addEventListener("click",function(){var v=atual()==="dark"?"light":"dark";gravar(v);aplicar(v)});
    alvo.appendChild(btn);atualizarBotao();
  }
  if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",montar);else montar();
})();

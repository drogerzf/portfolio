#!/usr/bin/env python3
"""Gera (ou atualiza) uma solução do portfólio a partir de um pacote JSON.

Uso, na raiz do repositório:
    python3 ferramentas/nova_solucao.py ferramentas/solucoes/<slug>.json --demo <painel.html>

O que sai, sempre no padrão das soluções que já estão no site:
    <slug>.html                       página da solução (com guia e workflow em janela)
    demos/<slug>/index.html           demonstração com tour guiado e botão "Sobre a solução"
    arquivos/guia-<slug>.pdf          guia de uso em A4
    arquivos/workflow-<slug>.pdf      workflow em A4 deitado
    index.html                        cartão na vitrine Soluções (cria ou substitui)
    README.md                         linha na lista de soluções

Rodar de novo com o mesmo pacote é seguro: tudo é substituído, nada duplica.
Sem --demo, a demonstração que já existe em demos/<slug>/ é mantida.
Os PDFs precisam do Node com Playwright (ferramentas/pdf.js); use --sem-pdf para pular.
"""
import argparse, html, json, os, re, subprocess, sys, tempfile, textwrap

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://drogerzf.github.io/portfolio"
E = html.escape

ICONES = {
    "grafico": '<path d="M3 3v18h18"/><path d="M7 15l4-4 3 3 5-6"/>',
    "alerta": '<path d="M12 3 2 21h20L12 3z"/><path d="M12 10v4M12 18h.01"/>',
    "relogio": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    "calendario": '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/>',
    "lista": '<path d="M8 6h13M8 12h13M8 18h13M3.5 6h.01M3.5 12h.01M3.5 18h.01"/>',
    "cadeado": '<rect x="4" y="11" width="16" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/>',
    "ferramenta": '<path d="M14.7 6.3a4 4 0 0 0-5.4 5.4L3 18l3 3 6.3-6.3a4 4 0 0 0 5.4-5.4l-2.6 2.6-2.8-.6-.6-2.8z"/>',
    "ficha": '<rect x="4" y="3" width="16" height="18" rx="2"/><path d="M8 8h8M8 12h8M8 16h5"/>',
    "dinheiro": '<rect x="2" y="6" width="20" height="12" rx="2"/><circle cx="12" cy="12" r="3"/><path d="M6 12h.01M18 12h.01"/>',
    "pessoas": '<circle cx="9" cy="8" r="3"/><path d="M3 20a6 6 0 0 1 12 0"/><circle cx="17" cy="9" r="2.5"/><path d="M15 20a5 5 0 0 1 6-4.8"/>',
}


def ler(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


def gravar(p, txt):
    os.makedirs(os.path.dirname(p) or ".", exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        f.write(txt)


def versao_site():
    m = re.search(r"Versão ([\d.]+, [a-zç]+/\d{4})", ler(os.path.join(RAIZ, "index.html")))
    return m.group(1) if m else "2.2, dez/2026"


def bloco_contato(titulo):
    """Reaproveita os botões de contato da página inicial, para nunca divergir."""
    idx = ler(os.path.join(RAIZ, "index.html"))
    m = re.search(r'<section class="blk" id="contato">.*?(<div class="cta" style="margin:0">.*?</span></div>)</div></section>', idx, re.S)
    if not m:
        sys.exit("Não achei o bloco de contato em index.html")
    return ('<section class="blk" id="contato"><div class="painel" style="display:flex;flex-wrap:wrap;gap:16px;justify-content:space-between;align-items:center;border-left:4px solid var(--accent)"><div style="max-width:60ch">'
            f'<h3 style="font-size:19px;margin-bottom:4px">{E(titulo)}</h3><p style="margin:0;color:var(--ink2);font-size:14.5px">Converso sobre a sua operação e mostro como a ferramenta se adapta a ela.</p></div>'
            + m.group(1) + '</div></section>')


# ---------------------------------------------------------------- workflow (SVG A4 deitado)
W, H = 1123, 794
X0, LANE_W, TOP, BOT = 24, 102, 122.0, 742.0
NW, NH = 108.14, 64.0
ESTILO_NO = {
    "inicio": dict(fill="#0f2a44", stroke=None, rx=32, cor="#fff", peso=600),
    "fim": dict(fill="#0f7a2a", stroke=None, rx=32, cor="#fff", peso=600),
    "acao": dict(fill="#e6f0fc", stroke="#1b64be", rx=9),
    "dado": dict(fill="#eef2f6", stroke="#566273", rx=9, dash="4 3"),
    "auto": dict(fill="#ffffff", stroke="#8794a3", rx=9),
    "resultado": dict(fill="#e3f4e7", stroke="#0f7a2a", rx=9),
    "alerta": dict(fill="#fbe7e7", stroke="#c42f30", rx=9),
    "pendencia": dict(fill="#fff3d6", stroke="#a86a00", rx=9),
}


def linhas(txt, n=18):
    return textwrap.wrap(txt, n) or [""]


def texto_centrado(x, cy, txt, tam=11, peso=500, cor="#14202e", n=18, fam=None):
    ls = linhas(txt, n)
    y0 = cy - (len(ls) - 1) * 13 / 2 + 4
    f = f' font-family="{fam}"' if fam else ""
    return "".join(f'<text x="{x:.1f}" y="{y0 + i * 13:.1f}" text-anchor="middle"{f} font-size="{tam}" font-weight="{peso}" fill="{cor}">{E(l)}</text>' for i, l in enumerate(ls))


def workflow_svg(sol, versao):
    wf = sol["workflow"]
    nr = len(wf["raias"])
    lh = (BOT - TOP) / nr
    ncol = max(n["col"] for n in wf["nos"]) + 1
    x_ini, x_fim = X0 + LANE_W + 25, W - 20 - 15
    passo = (x_fim - x_ini - NW) / max(1, ncol - 1)
    pos = {}
    for n in wf["nos"]:
        x = x_ini + n["col"] * passo
        cy = TOP + n["raia"] * lh + lh / 2
        pos[n["id"]] = (x, cy, n)
    out = [f'<svg role="img" aria-label="Workflow completo" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="Inter,Arial,sans-serif">',
           '<defs><marker id="wfa" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="#3d4a5a"/></marker></defs>']
    for i, r in enumerate(wf["raias"]):
        y = TOP + i * lh
        out.append(f'<rect x="{X0}" y="{y:.1f}" width="{W - 2 * 22:.0f}" height="{lh:.1f}" fill="{"#f5f7fa" if i % 2 == 0 else "#ffffff"}" stroke="#dfe4ea"/>')
        out.append(f'<rect x="{X0}" y="{y:.1f}" width="{LANE_W}" height="{lh:.1f}" fill="#0f2a44"/>')
        ls = linhas(r, 13)
        y0 = y + lh / 2 - (len(ls) - 1) * 15 / 2 + 4
        out += [f'<text x="{X0 + LANE_W / 2:.1f}" y="{y0 + k * 15:.1f}" text-anchor="middle" font-family="Space Grotesk,Arial" font-weight="700" font-size="12.5" fill="#fff">{E(l)}</text>' for k, l in enumerate(ls)]
    rotulos = []
    for a in wf["arestas"]:
        de, para = a[0], a[1]
        rot = a[2] if len(a) > 2 else ""
        modo = a[3] if len(a) > 3 else ""
        x1, y1, _ = pos[de]
        x2, y2, _ = pos[para]
        cx1, cx2 = x1 + NW / 2, x2 + NW / 2
        meio = NH / 2
        if modo == "abaixo":
            yb = y1 + meio + 16
            d = f"M{cx1:.1f},{y1 + meio:.1f} V{yb:.1f} H{cx2:.1f} V{y2 + meio:.1f}"
            rotulos.append(((cx1 + cx2) / 2, yb + 13, rot))
        elif abs(y1 - y2) < 1:
            ida = x2 > x1
            xa, xb = (x1 + NW, x2) if ida else (x1, x2 + NW)
            d = f"M{xa:.1f},{y1:.1f} H{xb:.1f}"
            rotulos.append(((xa + xb) / 2, y1 - 7, rot))
        elif abs(x1 - x2) < 1:
            desce = y2 > y1
            ya, yb = (y1 + meio, y2 - meio) if desce else (y1 - meio, y2 + meio)
            d = f"M{cx1:.1f},{ya:.1f} V{yb:.1f}"
            rotulos.append((cx1 + 8, (ya + yb) / 2 + 4, rot, "start"))
        else:
            xm = x1 + NW + (x2 - x1 - NW) / 2
            d = f"M{x1 + NW:.1f},{y1:.1f} H{xm:.1f} V{y2:.1f} H{x2:.1f}"
            rotulos.append((xm + 8, (y1 + y2) / 2, rot, "start"))
        out.append(f'<path d="{d}" fill="none" stroke="#3d4a5a" stroke-width="1.6" marker-end="url(#wfa)"/>')
    for x, cy, n in pos.values():
        t = n["tipo"]
        if t == "decisao":
            cx = x + NW / 2
            out.append(f'<path d="M{cx:.1f},{cy - 40:.1f} L{cx + 56:.1f},{cy:.1f} L{cx:.1f},{cy + 40:.1f} L{cx - 56:.1f},{cy:.1f}z" fill="#fff3d6" stroke="#a86a00" stroke-width="1.6"/>')
            out.append(texto_centrado(cx, cy, n["texto"], tam=10.4, n=13))
            continue
        s = ESTILO_NO[t]
        st = f' stroke="{s["stroke"]}" stroke-width="1.6"' if s.get("stroke") else ""
        if s.get("dash"):
            st += f' stroke-dasharray="{s["dash"]}"'
        out.append(f'<rect x="{x:.1f}" y="{cy - NH / 2:.1f}" width="{NW}" height="{NH}" rx="{s["rx"]}" fill="{s["fill"]}"{st}/>')
        out.append(texto_centrado(x + NW / 2, cy, n["texto"], peso=s.get("peso", 500), cor=s.get("cor", "#14202e")))
    for r in rotulos:
        if r[2]:
            anc = r[3] if len(r) > 3 else "middle"
            out.append(f'<text x="{r[0]:.1f}" y="{r[1]:.1f}" text-anchor="{anc}" font-size="10.5" font-weight="700" fill="#0f2a44" paint-order="stroke" stroke="#ffffff" stroke-width="4">{E(r[2])}</text>')
    out.append(f'<text x="24" y="40" font-size="10" font-weight="700" letter-spacing="1.6" fill="#c2610d">WORKFLOW · SOLUÇÕES</text>'
               f'<text x="24" y="74" font-family="Space Grotesk,Arial" font-size="27" font-weight="700" fill="#0f2a44">{E(sol["nome"])}</text>'
               f'<text x="24" y="100" font-size="12.5" fill="#566273">{E(wf["subtitulo"])}</text>')
    # legenda (mesma das outras soluções)
    out.append('<rect x="1016.0" y="30" width="14" height="12" rx="3" fill="#ffffff" stroke="#8794a3"/><text x="1035.0" y="40" font-size="10.5" fill="#566273">Automático</text><rect x="897.5" y="30" width="14" height="12" rx="3" fill="#eef2f6" stroke="#566273" stroke-dasharray="3 2"/><text x="916.5" y="40" font-size="10.5" fill="#566273">Dado registrado</text><rect x="785.3" y="30" width="14" height="12" rx="3" fill="#e6f0fc" stroke="#1b64be"/><text x="804.3" y="40" font-size="10.5" fill="#566273">Ação da pessoa</text><rect x="723.5" y="30" width="14" height="12" rx="6" fill="#0f2a44"/><text x="742.5" y="40" font-size="10.5" fill="#566273">Início</text><rect x="1022.3" y="50" width="14" height="12" rx="3" fill="#e3f4e7" stroke="#0f7a2a"/><text x="1041.3" y="60" font-size="10.5" fill="#566273">Resultado</text><rect x="960.5" y="50" width="14" height="12" rx="3" fill="#fbe7e7" stroke="#c42f30"/><text x="979.5" y="60" font-size="10.5" fill="#566273">Alerta</text><rect x="879.8" y="50" width="14" height="12" rx="3" fill="#fff3d6" stroke="#a86a00"/><text x="898.8" y="60" font-size="10.5" fill="#566273">Pendência</text><path d="M818.7,49 L825.7,56 L818.7,63 L811.7,56z" fill="#fff3d6" stroke="#a86a00"/><text x="830.7" y="60" font-size="10.5" fill="#566273">Decisão</text>')
    out.append(f'<text x="24" y="772" font-size="9.5" fill="#6b7684">Dennis R. F. · drogerzf.github.io/portfolio · Protótipo autoral, dados fictícios · Versão {E(versao)}</text>'
               '<text x="1103" y="772" text-anchor="end" font-size="9.5" fill="#6b7684">Linha tracejada: acontece só às vezes</text></svg>')
    return "".join(out)


# ---------------------------------------------------------------- guia de uso
def guia_html(sol, versao):
    g, s = sol["guia"], sol["slug"]
    r = lambda pares: '<div class="r">' + "".join(f"<b>{E(a)}</b><span>{E(b)}</span>" for a, b in pares) + "</div>"
    ol = lambda itens: "<ol>" + "".join(f"<li>{E(i)}</li>" for i in itens) + "</ol>"
    return (f'<div class="cap"><div class="e">Guia de uso · {E(g["publico"])}</div><h1>{E(sol["nome"])}</h1><p>{E(sol["lead"])}</p></div>\n'
            + '<div class="k">' + "".join(f"<div><b>{E(a)}</b><span>{E(b)}</span></div>" for a, b in sol["chips"]) + "</div>\n"
            + f'<h2>Para que serve</h2><p>{E(g["para_que_serve"])}</p>\n' + r([(v[1], v[2]) for v in sol["vende"]]) + "\n"
            + "<h2>Como começar</h2>" + ol(g["como_comecar"]) + "\n"
            + "<h2>A rotina</h2>" + r(g["rotina"]) + "\n"
            + "<h2>Destaques</h2>" + r([(d[1], d[2]) for d in sol["destaques"]]) + "\n"
            + "<h2>Dicas</h2>" + ol(g["dicas"]) + "\n"
            + f'<div class="box"><b>O que precisa:</b> {E(g["precisa"])}</div>\n\n'
            + f'<div class="box dem"><b>Teste agora, sem instalar nada.</b> Demonstração com dados fictícios: <a href="{SITE}/demos/{s}/index.html">{SITE}/demos/{s}/index.html</a></div>\n'
            + f'<div class="ft">Dennis R. F. · Curitiba/PR · drogerzf@gmail.com · (41) 99959-7012 · <a href="{SITE}/{s}.html">{SITE}/{s}.html</a><br>Protótipo autoral. Versão {E(versao)}</div>')


# ---------------------------------------------------------------- página da solução
PLAY = '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M7 4.5v15l13-7.5z"/></svg>'


def pagina(sol, versao, svg_wf):
    s = sol["slug"]
    chips = "".join(f'<div class="chip"><b>{E(a)}</b><span>{E(b)}</span></div>' for a, b in sol["chips"])
    vende = "".join(f'<div><span class="para">{E(a)}</span><b>{E(b)}</b><p>{E(c)}</p></div>' for a, b, c in sol["vende"])
    raias = "".join('<div class="raia"><h3>' + E(nome) + "</h3>" + "".join(f'<div class="passo {c}"><b>{E(b)}</b><span>{E(t)}</span></div>' for c, b, t in passos) + "</div>" for nome, passos in sol["fluxo"])
    testar = "".join(f"<li><span>{E(t)}</span></li>" for t in sol["testar"])
    feat = "".join(f'<div><span class="ico"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{ICONES[i]}</svg></span><h3>{E(t)}</h3><p>{E(p)}</p></div>' for i, t, p in sol["destaques"])
    skills = "".join(f"<span>{E(x)}</span>" for x in sol["ferramentas"])
    return f'''<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(sol["nome"])}</title>
<meta name="description" content="{E(sol["descricao_meta"])}">
<link rel="stylesheet" href="estilo.css">
<script src="tema.js"></script>
</head>
<body>
<a class="pular" href="#conteudo">Pular para o conteúdo</a>
<header class="topbar"><div class="wrap">
<a class="brand" href="index.html"><i>D</i>Dennis R. F.</a>
<nav><a href="index.html#solucoes">Soluções</a><a class="opt" href="index.html#sobre">Sobre</a><a href="index.html#contato">Contato</a></nav>
</div></header>
<section class="hero phero"><div class="wrap">
<div class="crumb"><a class="voltar" href="index.html#solucoes"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M19 12H5M11 6l-6 6 6 6"/></svg>Todas as soluções</a></div>
<div class="eyebrow">Soluções · {E(sol["categoria"])}</div>
<h1 style="margin:12px 0 14px">{E(sol["titulo"])}</h1>
<p class="lead">{E(sol["lead"])}</p>
<div class="chips">{chips}</div>
<div class="cta"><a class="btn primary" href="demos/{s}/index.html">{PLAY}Abrir a demonstração</a><button type="button" class="btn" data-abrir="guia"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"><path d="M4 5a2 2 0 0 1 2-2h13v16H6a2 2 0 0 0-2 2z"/><path d="M4 21V5M8 7h7"/></svg>Guia de uso</button><button type="button" class="btn" data-abrir="workflow"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="6" height="5" rx="1"/><rect x="15" y="16" width="6" height="5" rx="1"/><path d="M6 8v5h12v3"/></svg>Workflow</button></div>
</div></section>
<main class="wrap" id="conteudo">
<section class="blk"><div class="vende">{vende}</div></section>
<section class="blk"><div class="sec-head"><div><h2>Como funciona</h2><p>Quem faz o quê, do primeiro registro até a decisão. <a href="#workflow" data-abrir="workflow">Ver o workflow completo, com as decisões</a>.</p></div></div><div class="fluxo" style="--cols:{len(sol["fluxo"])}">{raias}</div></section><section class="blk"><div class="sec-head"><div><h2>Experimente</h2><p>Demonstração navegável com dados fictícios. Nada é salvo.</p></div></div><div class="duo"><div class="mock"><b style="font-family:var(--fd);font-size:17px">O que testar em 3 minutos</b><ol class="passos" style="margin-top:12px">{testar}</ol></div><div class="mock" style="display:flex;flex-direction:column;justify-content:center;gap:12px;background:linear-gradient(160deg,var(--navy2),var(--navy));color:var(--on-navy);border:0"><b style="font-family:var(--fd);font-size:22px">Abra e use como se fosse seu</b><span style="color:var(--on-navy2);font-size:14.5px">Funciona no computador e no celular. Na primeira visita, um tour guiado mostra cada parte da tela. Recarregue a página para recomeçar do zero.</span><div class="cta" style="margin-top:6px"><a class="btn primary" href="demos/{s}/index.html">{PLAY}Abrir a demonstração</a></div></div></div></section><section class="blk"><div class="sec-head"><div><h2>Destaques</h2></div></div><div class="feat">{feat}</div></section>
<section class="blk"><div class="duo"><div class="painel"><h3>O que isso mostra sobre o meu trabalho</h3><p style="margin:0;color:var(--ink2);font-size:15px">{E(sol["mostra"])}</p></div><div class="painel"><h3>Ferramentas</h3><div class="skills">{skills}</div><p style="margin:14px 0 0;color:var(--ink3);font-size:13.5px">Protótipo autoral, desenvolvido por mim com apoio de IA. Dados da demonstração fictícios.</p></div></div></section>
{bloco_contato(sol["contato_titulo"])}
</main>
<dialog class="leitor" id="leitor" aria-label="Guia e workflow de {E(sol["nome"])}">
<div class="leitor-top"><div class="leitor-abas" role="tablist"><button type="button" role="tab" data-aba="guia" aria-selected="true">Guia de uso</button><button type="button" role="tab" data-aba="workflow" aria-selected="false">Workflow</button></div><span class="esp"></span><a id="leitorPdf" href="arquivos/guia-{s}.pdf" data-guia="arquivos/guia-{s}.pdf" data-workflow="arquivos/workflow-{s}.pdf" download><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 4v11M7 10l5 5 5-5M5 20h14"/></svg>Baixar PDF</a><button type="button" class="leitor-fechar" aria-label="Fechar"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><path d="M6 6l12 12M18 6 6 18"/></svg></button></div>
<div class="leitor-corpo"><div class="guia" data-painel="guia">{guia_html(sol, versao)}</div><div data-painel="workflow" hidden><p class="dica">Quem faz o quê, do primeiro registro até a decisão. No celular, arraste para os lados para ver o fluxo inteiro.</p><div class="wf">{svg_wf}</div></div></div>
</dialog>
<script src="leitor.js"></script>
<footer class="rodape"><div class="wrap"><span>Dennis R. F. · Curitiba/PR · <a href="mailto:drogerzf@gmail.com" style="color:inherit">drogerzf@gmail.com</a> · <a href="tel:+5541999597012" style="color:inherit">(41) 99959-7012</a></span><span>Protótipo autoral, dados fictícios. Versão {E(versao)}</span></div></footer>
</body>
</html>
'''


# ---------------------------------------------------------------- demonstração
def demo(sol, origem):
    s, d = sol["slug"], sol["demo"]
    h = ler(origem)
    if "Tour.config" in h:
        sys.exit("A demo de origem já tem tour: use o painel original do kit, não a cópia do site.")
    # tira números internos (ex.: do anúncio) da chave de armazenamento do navegador
    h = re.sub(r'(["\'][a-z]+(?:-[a-z]+)*)-\d{5,}(-v\d+["\'])', r"\1\2", h)
    h, n = re.subn(r"<title>.*?</title>", f"<title>{E(sol['nome'])} · Demonstração</title>", h, count=1, flags=re.S)
    cab = ('\n<link rel="stylesheet" href="../../tour.css">\n<script src="../../tema.js"></script>\n'
           '<style>:root{--ink:var(--fg);--ink2:var(--muted);--ink3:var(--muted);--accent-ink:var(--accent);--btn-bg:var(--accent);--btn-ink:#fff;--fb:var(--f-body);--fd:var(--f-head)}\n'
           '.demo-nav{display:flex;flex-wrap:wrap;gap:6px}\n'
           '.dn-bt{display:inline-flex;align-items:center;gap:6px;min-height:34px;padding:6px 12px;border-radius:99px;font:600 13px var(--f-body);text-decoration:none;cursor:pointer;border:1px solid var(--accent);background:var(--surface);color:var(--accent)}\n'
           '.dn-bt.forte{background:var(--accent);color:var(--accent-fg)}\n.dn-bt svg{width:15px;height:15px}</style>')
    h = h.replace("</title>", "</title>" + cab, 1)
    nav = (f'\n    <div class="demo-nav"><a class="dn-bt forte" id="sobreProd" href="../../{s}.html"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M19 12H5M11 6l-6 6 6 6"/></svg>Sobre a solução</a>'
           '<button type="button" class="dn-bt" data-tour>Ver tour</button></div>')
    h, n2 = re.subn(r'(<div class="marca">.*?</div></div>)', lambda m: m.group(1) + nav, h, count=1, flags=re.S)
    if not (n and n2):
        sys.exit("A demo de origem não segue o modelo de painel (faltou <title> ou <div class=\"marca\">).")
    passos = []
    for p in d["passos"]:
        o = {"titulo": p["titulo"], "texto": p["texto"]}
        js = json.dumps(o, ensure_ascii=False)[:-1]
        if p.get("alvo"):
            js += ',alvo:' + (f'no({json.dumps(p["alvo"][1:])})' if p["alvo"].startswith("!") else json.dumps(p["alvo"]))
        if p.get("tela"):
            js += f',antes:ir({json.dumps(p["tela"])})'
        if p.get("fim"):
            js += f',fim:{json.dumps(p["fim"], ensure_ascii=False)}'
        passos.append(js + "}")
    tour = ('\n<script src="../../tour.js"></script>\n<script>\n'
            '(function(){var dentro=false;try{dentro=window.self!==window.top}catch(e){dentro=true}if(dentro)document.getElementById("sobreProd").hidden=true;\n'
            'function ir(h){return function(){if(location.hash!=="#"+h)location.hash=h}}\n'
            'function no(sel){return function(){return document.querySelector(sel)}}\n'
            f'Tour.config({{id:{json.dumps(d["tour_id"])},aoFechar:function(){{if(location.hash!=="#painel")location.hash="painel"}},passos:[\n'
            + ",\n".join(passos) + "]});})();\n</script>\n")
    i = h.rfind("</body>")
    h = h[:i] + tour + h[i:] if i >= 0 else h + tour
    gravar(os.path.join(RAIZ, "demos", s, "index.html"), h)


# ---------------------------------------------------------------- vitrine e README
def cartao(sol, mini):
    acoes = "".join(f"<span>{a}</span>" for a in ("Demo", "Guia de uso", "Workflow"))
    return (f'<a class="item" href="{sol["slug"]}.html"><div class="mini">{mini.strip()}</div><div><div class="cat">{E(sol["categoria"])}</div>'
            f'<h3>{E(sol["nome"])}</h3><p>{E(sol["resumo_card"])}</p><div class="acoes">{acoes}</div></div></a>')


def atualizar_index(sol, mini):
    p = os.path.join(RAIZ, "index.html")
    h = ler(p)
    novo = cartao(sol, mini)
    existente = re.compile(r'<a class="item" href="' + re.escape(sol["slug"]) + r'\.html">.*?</a>(?=<a class="item"|</div></div>)', re.S)
    if existente.search(h):
        h = existente.sub(lambda m: novo, h, count=1)
    else:
        m = re.search(r'(<div class="vitrine sol" id="solucoes">.*?)(</div></div>\s*<div class="vitrine)', h, re.S)
        if not m:
            sys.exit("Não achei a vitrine Soluções em index.html")
        h = h[:m.end(1)] + novo + h[m.end(1):]
    gravar(p, h)


def atualizar_readme(sol):
    p = os.path.join(RAIZ, "README.md")
    h = ler(p)
    s = sol["slug"]
    linha = f"  - `{s}.html` · `demos/{s}/`"
    if linha in h:
        return
    m = list(re.finditer(r"^  - `[^`]+\.html` · `demos/[^`]+/`.*$", h, re.M))
    if m:
        h = h[:m[-1].end()] + "\n" + linha + h[m[-1].end():]
        gravar(p, h)


# ---------------------------------------------------------------- PDFs
def pdfs(sol, versao, svg_wf):
    s = sol["slug"]
    css = "file://" + os.path.join(RAIZ, "estilo.css")
    with tempfile.TemporaryDirectory() as tmp:
        g = os.path.join(tmp, "guia.html")
        w = os.path.join(tmp, "workflow.html")
        gravar(g, f'<!doctype html><html lang="pt-BR" data-theme="light"><head><meta charset="utf-8"><link rel="stylesheet" href="{css}">'
                  '<style>@page{size:A4;margin:12mm 13mm}html,body{background:#fff!important}body{margin:0;font-size:14.5px}.guia .cap,.guia .box,.guia .k div,.guia .r b{break-inside:avoid}.guia h2{break-after:avoid}</style></head>'
                  f'<body><div class="guia">{guia_html(sol, versao)}</div></body></html>')
        gravar(w, '<!doctype html><html><head><meta charset="utf-8"><link rel="preconnect" href="https://fonts.googleapis.com">'
                  '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Space+Grotesk:wght@700&display=swap">'
                  '<style>@page{size:A4 landscape;margin:0}html,body{margin:0;background:#fff}svg{display:block;width:297mm;height:209.9mm}</style></head>'
                  f'<body>{svg_wf}</body></html>')
        subprocess.run(["node", os.path.join(RAIZ, "ferramentas", "pdf.js"),
                        g, os.path.join(RAIZ, "arquivos", f"guia-{s}.pdf"),
                        w, os.path.join(RAIZ, "arquivos", f"workflow-{s}.pdf")], check=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pacote", help="ferramentas/solucoes/<slug>.json")
    ap.add_argument("--demo", help="painel HTML do kit (sem tour); copiado para demos/<slug>/index.html")
    ap.add_argument("--sem-pdf", action="store_true", help="não gera os PDFs")
    a = ap.parse_args()
    sol = json.loads(ler(a.pacote))
    mini_p = os.path.splitext(a.pacote)[0] + ".mini.svg"
    mini = ler(mini_p) if os.path.exists(mini_p) else '<svg viewBox="0 0 320 180" aria-hidden="true"></svg>'
    versao = versao_site()
    svg_wf = workflow_svg(sol, versao)
    if a.demo:
        demo(sol, a.demo)
    elif not os.path.exists(os.path.join(RAIZ, "demos", sol["slug"], "index.html")):
        sys.exit(f"Falta a demonstração: passe --demo <painel.html> (demos/{sol['slug']}/ ainda não existe).")
    gravar(os.path.join(RAIZ, sol["slug"] + ".html"), pagina(sol, versao, svg_wf))
    atualizar_index(sol, mini)
    atualizar_readme(sol)
    if not a.sem_pdf:
        pdfs(sol, versao, svg_wf)
    print(f"Pronto: {sol['slug']}.html, demos/{sol['slug']}/, arquivos/guia-{sol['slug']}.pdf, arquivos/workflow-{sol['slug']}.pdf, index.html, README.md")


if __name__ == "__main__":
    main()

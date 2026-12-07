# Como publicar uma solução nova no portfólio

Vale para todo kit de freela (ou qualquer outro trabalho) que sai na primeira versão com dados fictícios.
O objetivo é que cada solução entre no site no mesmo padrão das outras: página, demonstração com tour, guia de uso em PDF e workflow em PDF.

## Regras

- **Nada vai direto para a `main`.** Toda solução entra por pull request, e o Dennis aprova antes de ir ao ar.
- **Só dados fictícios.** Nenhum nome de cliente, número de anúncio, valor de proposta, contato externo ou dado real.
- **Nunca citar o nome da empresa do Dennis.**
- Textos em português do Brasil, frases completas, um nome por conceito (igual no painel, na página e no guia).

## O pacote

Dois arquivos em `ferramentas/solucoes/`:

| Arquivo | O que tem |
|---|---|
| `<slug>.json` | Todos os textos: cartão da vitrine, página, guia de uso, workflow e passos do tour. Use `equipamentos-e-manutencao.json` como modelo. |
| `<slug>.mini.svg` | Ilustração do cartão na página inicial (320 × 180, fundo escuro). Opcional. |

Campos principais do JSON:

- `slug`, `categoria`, `nome`, `titulo`, `resumo_card`, `descricao_meta`, `lead`
- `chips`: 3 pares [número, legenda]
- `vende`: Para quem, A dor, O resultado
- `fluxo`: raias do "Como funciona"; cada passo é [classe, título, legenda], classe `""`, `dado`, `al` (alerta) ou `ok`
- `testar`: 5 coisas para testar em 3 minutos
- `destaques`: 6 itens [ícone, título, texto]; ícones: grafico, alerta, relogio, calendario, lista, cadeado, ferramenta, ficha, dinheiro, pessoas
- `mostra`, `ferramentas`, `contato_titulo`
- `guia`: público, para que serve, como começar, rotina, dicas, o que precisa
- `workflow`: raias, nós (`raia`, `col` de 0 a 6, `tipo`: inicio, fim, acao, dado, auto, resultado, alerta, pendencia, decisao) e arestas [de, para, rótulo, "abaixo"]
- `demo.passos`: passos do tour; `alvo` é um seletor CSS (com `!` na frente quando o elemento só existe depois de trocar de tela), `tela` é a aba do painel (hash)

A demonstração é o painel HTML do kit (o arquivo `*_FICTICIO.html`), no modelo de painel com barra lateral (`<div class="marca">`). O gerador acrescenta o tour, o botão "Sobre a solução" e o tema do site sem mexer no resto.

## Gerar e conferir

```bash
git checkout -b solucao/<slug>
python3 ferramentas/nova_solucao.py ferramentas/solucoes/<slug>.json --demo /caminho/Painel_<Kit>_FICTICIO.html
```

Gera ou atualiza: `<slug>.html`, `demos/<slug>/index.html`, `arquivos/guia-<slug>.pdf`, `arquivos/workflow-<slug>.pdf`, o cartão em `index.html` e a linha no `README.md`.
Rodar de novo é seguro: substitui, não duplica. Sem `--demo`, a demonstração que já está no site fica como está.
Os PDFs usam Node com Playwright (`ferramentas/pdf.js`); `--sem-pdf` pula essa parte.

Antes do PR, conferir:

1. A página abre, o Guia e o Workflow abrem em janela e o botão Baixar PDF funciona.
2. A demonstração abre com o tour, e todos os passos apontam para a parte certa da tela.
3. No celular (390 px) nada passa da largura da tela.
4. Nenhum dado real, nome de cliente ou número de anúncio em nenhum arquivo.

Depois: commit, push do branch e pull request para a `main`, com prints da página e da demo.

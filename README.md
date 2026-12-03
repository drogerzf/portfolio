# Portfólio · Dennis R. F.

Versão 2.0 (nov/2026). Site estático publicado em https://drogerzf.github.io/portfolio/

Vitrine na página inicial:

- **Soluções** (página, guia em PDF e demonstração de cada uma):
  - `diario-de-obra.html` · `demos/diario-de-obra/`
  - `controle-de-km.html` · `demos/controle-de-km/`
  - `gestao-de-vagas.html` · `demos/gestao-de-vagas/`
  - `speedgym.html` · `demos/speedgym/` (imagens: Free Exercise DB, domínio público)
  - `gestao-de-condominio.html` · `demos/gestao-de-condominio/`
  - `equipamentos-e-manutencao.html` · `demos/equipamentos-e-manutencao/`
- `arquivos/`: guias de uso em PDF

As demonstrações usam dados fictícios e não salvam nada em servidor.

## Como entra uma solução nova

Cada kit novo vira uma atualização do site por pull request, nunca direto na `main`.
O passo a passo está em [`ferramentas/LEIA-ME.md`](ferramentas/LEIA-ME.md). Resumo:

1. Escrever o pacote `ferramentas/solucoes/<slug>.json` (textos da página, guia, workflow e tour) e, se quiser, o `<slug>.mini.svg` do cartão.
2. Rodar `python3 ferramentas/nova_solucao.py ferramentas/solucoes/<slug>.json --demo <painel do kit>.html`.
3. Abrir um PR. O site só muda depois da aprovação.

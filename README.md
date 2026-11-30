# Análise de Agrupamentos — Tabela TACO

Projeto completo de Análise de Agrupamentos (Cap. 9, *Métodos Estatísticos Multivariados*) sobre 573 alimentos da TACO, com a pergunta de pesquisa: **os grupos nutricionais coincidem com a classificação oficial (`Grupo`)?**

## Estrutura

```
src/                     código (executar run_all.py)
  config.py              caminhos, semente, variáveis, K final, nomes dos grupos, paleta
  utils.py               leitura validada, transformações, somas de quadrados, exportação
  s01_dados.py           descritivas, redundâncias (Atwater, fechamento, VIF)
  s02_preprocessamento.py  Z-score vs log(1+x)+Z, outliers
  s03_hierarquico.py     ligações Ward/completa/média/simples, cofenética, dendrogramas
  s04_numero_grupos.py   R², silhueta, CH, saltos, BIC, estabilidade (K = 2..15)
  s05_modelo_final.py    Ward → k-médias (K = 5), perfis, representantes, ACP
  s06_comparacao_taco.py contingência, ARI/NMI/pureza, permutação, divergências
  s07_sensibilidade.py   9 alternativas de pré-processamento/método
  s08_exporta.py         tabelas .tex dos slides, figuras, relatório a partir do template
outputs/figures/         15 figuras, PNG e PDF, 300 DPI
outputs/tables/          tabelas em CSV, LaTeX e Markdown
relatorio/               relatorio_taco_agrupamento.md (gerado do .template.md)
apresentacao_latex/      aula em Beamer (main.tex, tabelas/, figuras/, referencias.bib)
```

## Como reproduzir

```bash
uv venv .venv --python 3.12
uv pip install --python .venv/bin/python -r requirements.txt
.venv/bin/python src/run_all.py
```

O pipeline leva cerca de 15 s e é determinístico (semente `20251130`). Ele regenera `outputs/`, `relatorio/relatorio_taco_agrupamento.md` e os insumos de `apresentacao_latex/`. Edite o texto em `relatorio/*.template.md`, não no `.md` gerado.

# Apresentação (Beamer) — aula aplicada de Análise de Agrupamentos

## Compilar

```bash
latexmk -pdf main.tex
# ou: pdflatex main && bibtex main && pdflatex main && pdflatex main
```

Também compila no Overleaf: envie a pasta inteira e use o compilador pdfLaTeX.

Pacotes usados (todos do TeX Live padrão): `beamer`, `lmodern`, `babel` (brazil), `amsmath`, `amssymb`, `mathrsfs`, `booktabs`, `multirow`, `multicol`, `natbib`, `adjustbox` e `tikz`.

## Antes de compilar

- Preencha seu nome em `\newcommand{\autor}{...}`, no preâmbulo do `main.tex`.

## De onde vêm os arquivos

- `tabelas/*.tex` e `figuras/*.pdf` são **gerados** por `src/s08_exporta.py`. Não edite à mão: rode `python src/run_all.py`.
- `natbib.bst` foi copiado do template `TGB_Monografia_BeatrizVicentini.zip`, com o mesmo estilo de referências da monografia.

## Relação com o template

O template original é uma **monografia** de TCC da Estatística/UFSCar (classe `book`), não um tema Beamer. A apresentação reproduz a identidade dele:

- fonte Computer Modern;
- capa com o cabeçalho institucional em versalete;
- os mesmos pacotes;
- os mesmos ambientes (`defn`, `teo`, `explo`, `obs`, `propdd`);
- a mesma configuração de links azuis do `hyperref`;
- o mesmo `natbib.bst`.

O azul de destaque é o mesmo das figuras.

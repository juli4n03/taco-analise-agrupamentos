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

## Layout

O visual segue o deck de referência `_Slides__Mineração_de_Dados.zip`: tema **Madrid** com o estilo `QUT.sty`
(cabeçalho com as seções e bolinhas de navegação, barra de título azul, rodapé em duas linhas, capa com o logo
da UFSCar, slide de Sumário, índice e slide divisor no início de cada seção).

- `QUT.sty` é a cópia da referência com uma correção: faltava a chave `}` que fecha o `\AtBeginSection`.
- `figuras/logoUFSCar.png` veio do mesmo zip.
- O `natbib.bst` continua sendo o do template de TCC da UFSCar.

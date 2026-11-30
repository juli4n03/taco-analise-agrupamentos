# Análise de Agrupamentos da Tabela TACO

**Os grupos nutricionais dos alimentos coincidem com a classificação oficial da TACO?**

Projeto completo de Análise de Agrupamentos (*cluster analysis*) sobre 573 alimentos da Tabela Brasileira de Composição de Alimentos. A metodologia segue o Capítulo 9 de *Métodos Estatísticos Multivariados* (Coscrato). São três entregáveis:

| Entregável | Onde |
|---|---|
| Código Python reprodutível (8 etapas, semente fixa) | [`src/`](src/) |
| Relatório técnico completo | [`relatorio/relatorio_taco_agrupamento.md`](relatorio/relatorio_taco_agrupamento.md) |
| Aula aplicada em Beamer (33 slides) | [`apresentacao_latex/`](apresentacao_latex/) e [`apresentacao_overleaf.zip`](apresentacao_overleaf.zip) |

---

## 1. O problema

A TACO organiza os alimentos em **15 grupos** (Cereais, Verduras, Frutas, Carnes, Pescados, Leite e outros), definidos pela **origem e pelo tipo** do alimento. A pergunta é se essa classificação também descreve a **composição nutricional**.

Um exemplo concreto: o arroz cozido se parece mais com a aveia crua (os dois são "Cereais") ou com a batata cozida (de outro grupo)?

A Análise de Agrupamentos responde a isso **sem usar o rótulo**. Ela particiona os alimentos só pelas variáveis de composição, e depois comparamos a partição obtida com a coluna `Grupo` da TACO.

**Objetivos:**
1. Encontrar grupos de alimentos com composição nutricional semelhante.
2. Fundamentar com dados cada decisão: variáveis, escala, método e número de grupos.
3. Descrever e nomear cada grupo.
4. Medir a concordância com a classificação oficial e explicar as divergências.

## 2. Os dados

- **Fonte:** TACO, 4ª edição revisada e ampliada, NEPA/Unicamp (2011), disponível em <https://www.nepa.unicamp.br>.
- **Recorte:** 573 dos 597 alimentos. Ficaram fora 24 com variáveis não analisadas, como sais, leite fluido e hambúrgueres.
- **Variáveis:** 15, todas por 100 g de parte comestível: umidade, energia (kcal), proteína, lipídios, colesterol, carboidrato, fibra, cinzas e os minerais Ca, Mg, P, Fe, Na, K e Zn.
- **Rótulo:** `Grupo`, com 15 categorias, de 5 alimentos (Miscelâneas) a 114 (Carnes).
- **Codificação:** traços e valores "não aplicáveis" estão como 0. Não há valores ausentes.

## 3. Metodologia e decisões

Cada decisão foi testada com dados. Os números vêm das tabelas em [`outputs/tables/`](outputs/tables/).

### 3.1 Quais variáveis: 12 ativas

Três variáveis são, por construção, quase combinações lineares das outras:

| Redundância | Evidência |
|---|---|
| **Energia** ≈ 4·Proteína + 9·Lipídios + 4·Carboidrato (fatores de Atwater) | R² = 0,997; coeficientes estimados de 4,3, 8,8 e 3,9 kcal/g |
| **Fechamento composicional**: Umidade + Proteína + Lipídios + Carboidrato + Cinzas = 100 g | média de 100,01 g (dp 0,54); VIF da Umidade de 3.253 |
| **Cinzas** ≈ Sódio (o sal domina o resíduo mineral) | r = 0,96 |

Energia, Cinzas e Umidade saem da distância e viram **variáveis suplementares**: não definem os grupos, mas ajudam a descrevê-los. Com essa escolha, o VIF máximo cai de 3.253 para **5,5**.

Os zeros de Colesterol (58%) e Fibra (38%) são **estruturais**, não falhas de medida. Colesterol zero indica origem vegetal, e fibra zero indica origem animal ou produto refinado. Por isso as duas variáveis ficam no modelo.

### 3.2 Em que escala: log(1+x) seguido de Z-score

As variáveis estão em unidades diferentes (g e mg), então padronizar é obrigatório. Os nutrientes, porém, têm forte assimetria à direita: 12,8 no Ferro e 12,5 no Sódio.

![Concentração da SQT](outputs/figures/fig_escala_outliers.png)

Com Z-score puro, **1% dos alimentos concentra 23% da dispersão total (SQT)**: o coentro desidratado, os caldos em tablete e a gema de ovo. O método de Ward chega a formar um grupo com um único alimento. Com log(1+x) antes da padronização, essa fatia cai para **5,6%** e nenhum grupo fica com menos de 22 alimentos.

### 3.3 Qual método: Ward, refinado pelo k-médias

| Ligação | Correlação cofenética | Maior grupo em K = 5 |
|---|---:|---:|
| Média | **0,82** | 90% |
| Completa | 0,76 | 50% |
| Simples | 0,66 | 99% (encadeamento) |
| **Ward** | 0,60 | **39%** |

Ward tem a menor correlação cofenética, mas é a única ligação que produz grupos equilibrados. A cofenética mede se o dendrograma preserva as distâncias entre pares, não se o corte gera uma boa partição. A correlação cofenética é um complemento ao Cap. 9 (Sokal e Rohlf, 1962), que não a trata.

Os centroides de Ward serviram de partida para o k-médias, como sugere o §9.3. O refinamento moveu 58 alimentos e elevou o R² = SQE/SQT de 58,6% para **61,1%**.

### 3.4 Quantos grupos: K = 5

![Critérios para K](outputs/figures/fig_criterios_k.png)

| Critério | Indicação |
|---|---|
| Saltos no dendrograma de Ward | maior em K = 2, segundo maior em **K = 5** (9,8) |
| BIC da mistura gaussiana (covariância livre) | mínimo em **K = 5** |
| Estabilidade (200 subamostras com 80% dos alimentos) | ARI ≥ 0,87 até **K = 5**; depois cai para 0,78–0,83 |
| Cotovelo do R² | ganhos de 14,5, 8,3, 5,2 e 3,1 p.p.; curva verga entre 4 e 6 |
| Silhueta média | 0,33 em K = 5: estrutura fraca, os alimentos formam um contínuo |

K = 5 é onde os critérios convergem. K = 2 maximiza silhueta e Calinski-Harabasz, mas só separa alimentos pobres em nutrientes de alimentos densos.

## 4. Resultados: os cinco grupos

![Perfil padronizado](outputs/figures/fig_perfil_heatmap.png)

| # | Grupo | n | Assinatura (medianas por 100 g) | Exemplos próximos do centroide |
|---|---|---:|---|---|
| 1 | **Vegetais e amiláceos** | 210 | origem vegetal, sem sal (Na 2 mg), sem gordura (0,2 g) nem colesterol | cebola, cajá-manga, abóbora cozida |
| 2 | **Proteína animal** | 175 | proteína 21 g, colesterol 84 mg, carboidrato 0 | pernil de porco, sobrecoxa de frango |
| 3 | **Preparações e panificados** | 99 | sódio 272 mg, carboidrato 32 g | baião de dois, pão francês, coxinha |
| 4 | **Grãos secos e sementes** | 55 | umidade 10 g; fibra 9 g, Mg 109 mg, Fe 4,4 mg | aveia, grão-de-bico, farinha de centeio |
| 5 | **Gorduras, açúcares e bebidas** | 34 | proteína e minerais ≈ 0 ("calorias vazias") | refrigerantes, chantilly, óleos |

![Projeção na ACP](outputs/figures/fig_acp.png)

No plano dos dois primeiros componentes principais, que retêm 67% da variância, o CP1 ordena os alimentos pela densidade de nutrientes e o CP2 opõe a origem vegetal à animal. O grupo 3 fica no centro, coerente com preparações que misturam ingredientes de vários grupos.

## 5. Comparação com a classificação da TACO

![Contingência TACO × clusters](outputs/figures/fig_contingencia.png)

| Métrica | Valor |
|---|---:|
| ARI (índice Rand ajustado) | **0,39** |
| NMI (informação mútua normalizada) | 0,49 |
| ARI com rótulos embaralhados (2.000 permutações) | média 0,00, máximo 0,016 → p < 0,001 |
| Alimentos no cluster predominante do seu grupo TACO | 80,6% |

**Onde coincidem: as grandes famílias de origem.**
- Vegetal fresco: 97% das Frutas e 82% das Verduras caem no cluster 1.
- Animal: 95% das Carnes, 98% dos Pescados e 86% dos Ovos caem no cluster 2.
- Gorduras: 100% de Gorduras e óleos caem no cluster 5.

Mesmo assim, a composição **não** distingue fruta de verdura, nem carne de peixe.

**Onde divergem: três mecanismos.**
1. **Grau de refino.** Arroz branco e farinha de trigo vão para o cluster 1, aveia e arroz integral para o 4, e amido de milho para o 5. Nos Açucarados, rapadura e melado ficam no cluster 1, enquanto o açúcar refinado vai para o 5.
2. **Água do preparo.** 7 dos 8 feijões e lentilhas cozidos vão para o cluster 1, e os 10 grãos crus para o 4. No Leite, os teores de água vão de 2,7 g (leite em pó) a 90 g (iogurte), e o grupo se espalha por 4 clusters.
3. **Mistura de ingredientes.** Uma preparação herda a composição do ingrediente dominante: salada → 1, bife a cavalo → 2. Coxinha (classificada em Carnes) e pão de queijo (em Verduras) caem em "Preparações e panificados".

![ARI por K](outputs/figures/fig_ari_por_k.png)

**Refinar o número de grupos não aproxima a TACO.** O ARI chega ao máximo em K = 7 (0,42) e cai para **0,34 com 15 grupos**, o mesmo número de grupos da classificação oficial. A divergência é estrutural, não falta de resolução.

**A conclusão também não depende das decisões de pré-processamento.** Em nove alternativas (outro método, recolocar a Umidade, usar as 15 variáveis, usar só macronutrientes), o ARI contra a TACO fica entre 0,36 e 0,39. A exceção é retirar o log, que deixa os outliers dominarem e derruba o ARI para 0,20.

## 6. Conclusão

> **Os grupos nutricionais coincidem com a TACO só no nível das grandes famílias de origem — animal, vegetal fresco e gordura — e não no nível dos 15 grupos oficiais.**

- A concordância é real, mas parcial: ARI = 0,39 e NMI = 0,49, muito acima do acaso (p < 0,001) e longe de 1.
- A TACO classifica **o que o alimento é**. O agrupamento classifica **do que o alimento é feito, por 100 g**.
- As duas lógicas convergem para alimentos in natura e divergem para tudo que foi **refinado, cozido, desidratado ou misturado**.
- Os cinco grupos são uma segmentação útil e interpretável, mas a silhueta de 0,33 indica que são fatias de um contínuo nutricional, não tipos naturais separados.

**Lições metodológicas:**
- Procure redundâncias por construção (somas e fórmulas), não só correlações.
- Zeros podem ser informação, não falta de dado.
- Correlação cofenética alta não garante uma boa partição.
- Silhueta alta pode vir só de outliers isolados.
- Escolha K pela convergência de vários critérios e pela interpretabilidade.

**Limitações e extensões:**
- Os zeros de "traço" e de "não aplicável" são tratados como valores reais.
- Os 8 óleos sem análise de minerais aparecem como "sem minerais".
- Uma extensão natural é refazer a análise em **matéria seca** (nutrientes por 100 g sem água), para isolar o efeito do preparo.

---

## 7. Estrutura do repositório

```
src/
  config.py                caminhos, semente, variáveis, K final, nomes dos grupos, paleta
  utils.py                 leitura validada, transformações, somas de quadrados, exportação
  s01_dados.py             descritivas, redundâncias (Atwater, fechamento, VIF)
  s02_preprocessamento.py  Z-score vs log(1+x)+Z, outliers
  s03_hierarquico.py       ligações, correlação cofenética, dendrogramas
  s04_numero_grupos.py     R², silhueta, CH, saltos, BIC, estabilidade (K = 2..15)
  s05_modelo_final.py      Ward → k-médias (K = 5), perfis, representantes, ACP
  s06_comparacao_taco.py   contingência, ARI/NMI/pureza, permutação, divergências
  s07_sensibilidade.py     nove alternativas de pré-processamento e método
  s08_exporta.py           tabelas dos slides, figuras, relatório a partir do template
  run_all.py               executa as oito etapas em ordem
outputs/
  figures/                 15 figuras (PNG e PDF, 300 DPI)
  tables/                  tabelas em CSV, LaTeX e Markdown
  intermediate/            matrizes e rótulos intermediários
relatorio/
  relatorio_taco_agrupamento.template.md   texto (edite este)
  relatorio_taco_agrupamento.md            gerado, com as tabelas injetadas
apresentacao_latex/        aula em Beamer: main.tex, tabelas/, figuras/, referencias.bib
apresentacao_overleaf.zip  o mesmo projeto, pronto para upload no Overleaf
Projeto_Alimentos.xlsx     base de dados (aba Data) e dicionário (aba Instructions)
```

## 8. Como reproduzir

```bash
git clone https://github.com/juli4n03/taco-analise-agrupamentos.git
cd taco-analise-agrupamentos
uv venv .venv --python 3.12
uv pip install --python .venv/bin/python -r requirements.txt
.venv/bin/python src/run_all.py
```

O pipeline leva cerca de 15 s e é determinístico: três execuções consecutivas geraram as 25 tabelas idênticas byte a byte. Ele regenera `outputs/`, o relatório e os insumos da apresentação. Para editar o relatório, altere o `.template.md`, não o `.md` gerado.

**Apresentação:** envie `apresentacao_overleaf.zip` em *New Project → Upload Project* no Overleaf, ou compile localmente com `latexmk -pdf main.tex`.

## 9. Referências

- Coscrato, V. *Métodos Estatísticos Multivariados*, Capítulo 9: Análise de agrupamentos (2026).
- NEPA/UNICAMP. *Tabela Brasileira de Composição de Alimentos (TACO)*, 4ª ed. revisada e ampliada. Campinas, 2011.
- Sokal, R. R.; Rohlf, F. J. (1962). The comparison of dendrograms by objective methods. *Taxon*, 11(2), 33–40.
- Kaufman, L.; Rousseeuw, P. J. (1990). *Finding Groups in Data*. Wiley.
- Hubert, L.; Arabie, P. (1985). Comparing partitions. *Journal of Classification*, 2(1), 193–218.

A identidade visual da apresentação deriva do template de TCC da Estatística/UFSCar. O livro e o template não são redistribuídos neste repositório.

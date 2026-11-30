# Análise de Agrupamentos da Tabela TACO: grupos nutricionais e a classificação oficial

**Disciplina:** Estatística Multivariada — Análise de Agrupamentos (Cap. 9 de *Métodos Estatísticos Multivariados*)
**Base:** Tabela Brasileira de Composição de Alimentos (TACO), 4ª ed. revisada e ampliada, NEPA/Unicamp (2011) — recorte de 573 alimentos
**Código:** `src/` (executar `python src/run_all.py`; semente fixa `20251130`). Todas as tabelas deste relatório foram inseridas automaticamente a partir de `outputs/tables/` por `src/s08_exporta.py`.

> **Convenção de rastreabilidade.** Cada número citado no texto indica a tabela de origem entre colchetes, por exemplo [tab_criterios_k]. Contas feitas à parte do pipeline estão marcadas como *(cálculo meu)*. Nenhum dado é sintético.

---

## 1. Introdução

A TACO descreve a composição de alimentos consumidos no Brasil por 100 g de parte comestível e os organiza em **15 grupos** (coluna `Grupo`): cereais, verduras, frutas, carnes, pescados, leite, ovos e assim por diante. Essa classificação segue a **origem e o tipo do alimento**. Uma pergunta natural é se ela também descreve a **composição nutricional**. Por exemplo: o arroz cozido se parece mais com a aveia crua (os dois são "Cereais") ou com a batata cozida (de outro grupo)?

A Análise de Agrupamentos (Cap. 9) responde a essa pergunta sem usar o rótulo. Ela particiona os alimentos em grupos coesos e separados entre si usando só as variáveis de composição. Depois comparamos a partição obtida com a classificação oficial.

## 2. Objetivos

1. Encontrar grupos de alimentos com composição nutricional semelhante.
2. Fundamentar com dados cada decisão do processo: quais variáveis entram, em que escala, com qual método e com quantos grupos.
3. Descrever o perfil de cada grupo e dar a ele um nome interpretável.
4. Verificar, com métricas objetivas, se os grupos coincidem com a coluna `Grupo` da TACO, e explicar onde e por que divergem.

## 3. Metodologia

### 3.1 Dados

São 573 alimentos (de 597 na TACO) e 15 variáveis numéricas por 100 g: umidade, energia (kcal), proteína, lipídios, colesterol, carboidrato, fibra, cinzas, cálcio, magnésio, fósforo, ferro, sódio, potássio e zinco. Não há valores ausentes. Traços e valores "não aplicáveis" foram codificados como 0 pela fonte, inclusive cinzas e minerais dos 8 óleos e azeites. Não existe coluna de energia em kJ, apenas em kcal.

| Grupo TACO | n | % |
|---|---:|---:|
| Carnes e derivados | 114 | 19,9 |
| Verduras, hortaliças e derivados | 99 | 17,3 |
| Frutas e derivados | 95 | 16,6 |
| Cereais e derivados | 63 | 11,0 |
| Pescados e frutos do mar | 48 | 8,4 |
| Leguminosas e derivados | 30 | 5,2 |
| Alimentos preparados | 29 | 5,1 |
| Leite e derivados | 21 | 3,7 |
| Produtos açucarados | 20 | 3,5 |
| Gorduras e óleos | 14 | 2,4 |
| Bebidas (alcoólicas e não alcoólicas) | 13 | 2,3 |
| Nozes e sementes | 10 | 1,7 |
| Ovos e derivados | 7 | 1,2 |
| Miscelâneas | 5 | 0,9 |
| Outros alimentos industrializados | 5 | 0,9 |

Os grupos da TACO são muito desbalanceados: Carnes tem 114 alimentos, enquanto Miscelâneas e Industrializados têm 5 cada [tab_grupos_taco]. Isso importa na comparação final, porque um cluster grande pode coincidir bem com um grupo grande e mal com os pequenos.

### 3.2 Fundamentos do Capítulo 9 usados

| Conceito (Cap. 9) | Uso neste trabalho |
|---|---|
| Agrupamento como partição em K conjuntos disjuntos (Def. 9.1) | Saída final: cada alimento em exatamente um grupo |
| Distância euclidiana e padronização (início do cap., Fig. 9.7) | Variáveis em unidades diferentes (g, mg) → padronização obrigatória |
| SQT = SQI + SQE e R² = SQE/SQT (Teorema 9.1) | Critério de qualidade e gráfico do cotovelo |
| Ligações simples, completa e média (§9.2.1) e Ward, com custo Δ = n_i n_j/(n_i+n_j)·‖x̄_i − x̄_j‖² (Prop. 9.1) | Comparação de métodos hierárquicos |
| k-médias com partida pelos centroides de Ward (§9.3) | Modelo final |
| Mistura gaussiana e BIC (§9.4) | Critério adicional para K |
| Saltos do dendrograma, silhueta (Def. 9.2), Calinski-Harabasz e ARI (§9.5) | Escolha de K e comparação entre partições |
| Perfis padronizados, projeção na ACP e variáveis suplementares (§9.5) | Descrição e nome dos grupos |
| Estabilidade por reamostragem (§9.9.5) | Robustez de K |

**Complementos fora do capítulo.** A *correlação cofenética* (Sokal e Rohlf, 1962) mede quão bem as alturas do dendrograma preservam as distâncias originais. Ela foi pedida no enunciado, mas o Cap. 9 não a trata. Também usei *NMI* e *pureza*, medidas de concordância com rótulos externos. A ligação por centroide ficou de fora porque o livro desaconselha seu uso pelas inversões (§9.2.3).

Uma verificação numérica do Teorema 9.1 e da Prop. 9.1 nos próprios dados *(cálculo meu, a partir de `Z_ward.npy`)*:
- a soma dos 572 aumentos Δ de Ward é 6.864,0, igual à SQT;
- a SQT é exatamente (n − 1)·p = 572 × 12, como deve ser com 12 variáveis padronizadas com desvio-padrão amostral;
- o último aumento (2.082,6) é igual à SQE da partição em K = 2 [tab_alturas_ward].

### 3.3 Pipeline

`s01` diagnóstico e seleção de variáveis → `s02` escala → `s03` métodos hierárquicos → `s04` escolha de K → `s05` modelo final e perfis → `s06` comparação com a TACO → `s07` sensibilidade → `s08` exportação. A Seção 4 percorre cada etapa.

---

## 4. Análises e Resultados

### 4.1 Seleção de variáveis: redundâncias

**Três variáveis são, por construção, quase combinações lineares das outras.**

| Diagnóstico | Valor |
|---|---:|
| U+P+L+C+Cinzas: média (g) | 100,009 |
| U+P+L+C+Cinzas: desvio-padrão (g) | 0,545 |
| U+P+L+C+Cinzas: % entre 99 e 101 g | 92,670 |
| r(Energia, 4P+9L+4(C-Fibra)) | 0,994 |
| R² Energia ~ P+L+C (sem intercepto) | 0,997 |
| Coef. Proteína (kcal/g) | 4,284 |
| Coef. Lipídios (kcal/g) | 8,765 |
| Coef. Carboidrato (kcal/g) | 3,859 |
| r(Cinzas, Sódio) | 0,957 |
| r(log Cinzas, log Sódio) | 0,636 |
| Alimentos com Fibra > Carboidrato | 7,000 |

- **Energia.** É calculada pela TACO a partir dos macronutrientes. A regressão de Energia em Proteína, Lipídios e Carboidrato (sem intercepto) tem R² = 0,997, com coeficientes 4,28, 8,76 e 3,86 kcal/g, praticamente os fatores de Atwater (4, 9, 4) [tab_redundancias]. Mantê-la daria peso dobrado à densidade energética.
- **Fechamento composicional.** Umidade + Proteína + Lipídios + Carboidrato + Cinzas soma 100,01 g em média (dp 0,54 g), e 92,7% dos alimentos ficam entre 99 e 101 g [tab_redundancias]. O carboidrato é calculado "por diferença" e fecha a soma. Com as cinco variáveis no modelo, qualquer uma é determinada pelas outras quatro.
- **Cinzas e Sódio.** r = 0,96 na escala original, porque o sal domina o resíduo mineral [tab_redundancias].

A tabela de VIF (fator de inflação da variância, VIF_j = [R⁻¹]_jj) quantifica o efeito de cada exclusão:

| Escala | Conjunto | Umid. | Energia | Prot. | Lip. | Colest. | Carb. | Fibra | Cinzas | Ca | Mg | P | Fe | Na | K | Zn | VIF máx. |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| original | 15 variáveis | 3.253,0 | 592,0 | 412,3 | 1.332,2 | 1,5 | 2.584,5 | 2,6 | 90,2 | 2,7 | 3,8 | 5,6 | 2,0 | 31,1 | 4,2 | 2,2 | 3.253,0 |
| original | sem Energia | 3.238,3 | -- | 384,2 | 985,6 | 1,5 | 2.455,3 | 2,6 | 89,9 | 2,7 | 3,3 | 5,6 | 2,0 | 31,1 | 4,1 | 2,2 | 3.238,3 |
| original | sem Energia e Cinzas | 1.178,6 | -- | 141,9 | 360,5 | 1,5 | 892,7 | 2,6 | -- | 2,7 | 3,3 | 5,5 | 2,0 | 18,4 | 4,0 | 2,2 | 1.178,6 |
| original | final (sem Energia, Cinzas, Umidade) | -- | -- | 3,6 | 1,1 | 1,5 | 1,4 | 2,5 | -- | 2,4 | 3,3 | 5,5 | 2,0 | 1,0 | 3,6 | 2,2 | 5,5 |
| log(1+x) | 15 variáveis | 3,8 | 6,5 | 10,2 | 4,7 | 7,4 | 5,5 | 4,0 | 3,2 | 2,2 | 5,6 | 8,5 | 2,8 | 3,5 | 4,2 | 3,9 | 10,2 |
| log(1+x) | sem Energia | 3,2 | -- | 9,7 | 3,3 | 7,1 | 3,9 | 3,9 | 3,2 | 2,1 | 5,6 | 8,5 | 2,8 | 3,4 | 4,1 | 3,9 | 9,7 |
| log(1+x) | sem Energia e Cinzas | 3,1 | -- | 9,6 | 3,3 | 7,0 | 3,7 | 3,8 | -- | 1,9 | 5,6 | 8,4 | 2,7 | 2,2 | 3,8 | 3,9 | 9,6 |
| log(1+x) | final (sem Energia, Cinzas, Umidade) | -- | -- | 8,5 | 2,0 | 6,2 | 2,7 | 3,4 | -- | 1,8 | 5,6 | 8,3 | 2,6 | 2,1 | 3,6 | 3,8 | 8,5 |

**Leitura.** Na escala original, a linha "15 variáveis" tem VIF de 3.253 para Umidade e 2.585 para Carboidrato, sinal de colinearidade quase perfeita [tab_vif]. Retirar Energia quase não muda isso (3.238). Retirar também Cinzas reduz o VIF máximo a 1.179, mas o fechamento continua: U ≈ 100 − P − L − C. Só ao retirar a Umidade o VIF máximo cai para **5,5** [tab_vif].

**Decisão.** Entram **12 variáveis ativas**: Proteína, Lipídios, Colesterol, Carboidrato, Fibra, Ca, Mg, P, Fe, Na, K e Zn. **Energia, Cinzas e Umidade viram variáveis suplementares.** Elas não entram nas distâncias, mas descrevem os grupos (§9.5 do livro). Tirei a Umidade, e não o Carboidrato, por dois motivos: os macronutrientes são a linguagem nutricional do problema, e a diluição em água já está implícita nos teores baixos de todos os componentes secos. A análise de sensibilidade (Seção 4.9) mostra que recolocar a Umidade quase não muda a partição (ARI = 0,79).

**Micronutrientes com muitos zeros.** Colesterol tem 58,1% de zeros e Fibra 38,2% [tab_descritivas]. Esses zeros não são falhas de medida: são **zeros estruturais**. Colesterol zero indica origem vegetal, e fibra zero indica origem animal ou produto refinado. Por isso essas variáveis ficam e são as que mais separam "animal" de "vegetal" (Figura 11). Os 7 minerais ocupam 7 das 12 variáveis ativas. A sensibilidade mostra que agrupar só pelos minerais dá uma partição bem diferente (ARI = 0,49 com a final), e só pelos macronutrientes, uma parecida (ARI = 0,68) [tab_sensibilidade]. Os dois blocos contribuem.

![Correlação de Spearman](../outputs/figures/fig_correlacao.png)

**Figura 1 — Correlação de Spearman entre as 15 variáveis.**
- **Leitura:** eixos são as variáveis; a cor vai de azul (correlação negativa) a laranja (positiva).
- **O que observar:**
  - Umidade tem correlação fortemente negativa com Energia e com quase todos os componentes secos.
  - Proteína, Fósforo e Zinco formam um bloco (marcador de alimento de origem animal), assim como Magnésio, Potássio e Fibra (marcador vegetal integral).
  - Cinzas está muito correlacionada com Sódio.
- **Decisão:** confirma as exclusões e mostra que os blocos remanescentes são correlacionados, mas não redundantes.

### 4.2 Escala e transformação

Com variáveis em g e mg, a distância euclidiana sem padronização seria dominada pelo sódio, que vai até 22.300 mg (Fig. 9.7 do livro). A pergunta, então, é **qual** padronização usar.

*Estatísticas descritivas das 15 variáveis (n = 573).*

| Variável | Média | Mediana | DP | Mín. | Máx. | % zeros | Assim. | Assim. log(1+x) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Umidade (g) | 59,8 | 69,1 | 30,1 | 0,0 | 99,6 | 1,4 | -0,7 | -1,9 |
| Energia (kcal) | 197,6 | 147,0 | 171,9 | 1,0 | 884,0 | 0,0 | 1,4 | -0,6 |
| Proteína (g) | 9,9 | 5,6 | 10,4 | 0,0 | 36,5 | 4,7 | 0,9 | 0,0 |
| Lipídios (g) | 9,2 | 2,2 | 16,6 | 0,0 | 100,0 | 7,3 | 3,4 | 0,5 |
| Colesterol (mg) | 39,4 | 0,0 | 87,9 | 0,0 | 1.272,0 | 58,1 | 6,7 | 0,6 |
| Carboidrato (g) | 19,6 | 7,9 | 26,2 | -0,0 | 99,6 | 27,1 | 1,4 | -0,0 |
| Fibra (g) | 2,5 | 1,1 | 5,1 | 0,0 | 51,2 | 38,2 | 4,6 | 1,0 |
| Cinzas (g) | 1,6 | 0,9 | 3,8 | 0,0 | 59,3 | 3,0 | 12,1 | 2,0 |
| Cálcio (mg) | 67,2 | 16,0 | 171,1 | 0,0 | 1.881,0 | 1,7 | 5,4 | 0,6 |
| Magnésio (mg) | 29,3 | 17,0 | 45,3 | 0,0 | 393,0 | 2,3 | 4,5 | -0,1 |
| Fósforo (mg) | 136,3 | 82,0 | 166,3 | 0,0 | 1.673,0 | 2,6 | 3,2 | -0,7 |
| Ferro (mg) | 1,5 | 0,6 | 4,4 | 0,0 | 81,4 | 6,1 | 12,8 | 1,8 |
| Sódio (mg) | 283,6 | 37,0 | 1.496,5 | 0,0 | 22.300,0 | 12,6 | 12,5 | 0,2 |
| Potássio (mg) | 257,5 | 216,0 | 261,1 | 0,0 | 3.223,0 | 1,6 | 4,7 | -2,0 |
| Zinco (mg) | 1,3 | 0,6 | 1,8 | 0,0 | 15,2 | 8,7 | 2,5 | 1,0 |

Os nutrientes têm forte assimetria à direita. Ferro (12,8), Sódio (12,5) e Cálcio (5,4) são os casos extremos. Depois de log(1+x), as assimetrias caem para 1,8, 0,2 e 0,6 [tab_descritivas].

![Distribuições](../outputs/figures/fig_distribuicoes.png)

**Figura 2 — Histogramas na escala original (cinza) e após log(1 + x) (azul).**
- **Leitura:** eixo x é o valor por 100 g (ou seu log); eixo y é o número de alimentos.
- **O que observar:**
  - Na escala original, quase todos os alimentos ficam na primeira barra e poucos se espalham numa cauda longa.
  - Depois do log, a massa se espalha, e a barra em zero (os zeros estruturais) fica separada do resto.
- **Decisão:** o log(1+x) torna as diferenças relativas, em que dobrar o teor conta igual em qualquer nível, e preserva os zeros como zeros.

| Escala | K | % SQT nos 1% mais extremos | Máx. |z| | Menor grupo (n) | Grupos com n ≤ 5 | Maior grupo (%) | Silhueta |
|---|---:|---:|---:|---:|---:|---:|---:|
| Z-score (escala original) | 4 | 22,98 | 18,18 | 20 | 0 | 65,10 | 0,34 |
| Z-score (escala original) | 6 | 22,98 | 18,18 | 2 | 1 | 61,95 | 0,39 |
| Z-score (escala original) | 8 | 22,98 | 18,18 | 1 | 2 | 42,93 | 0,38 |
| Z-score (escala original) | 10 | 22,98 | 18,18 | 1 | 3 | 42,93 | 0,40 |
| log(1+x) + Z-score | 4 | 5,56 | 6,40 | 28 | 0 | 38,74 | 0,32 |
| log(1+x) + Z-score | 6 | 5,56 | 6,40 | 28 | 0 | 29,84 | 0,26 |
| log(1+x) + Z-score | 8 | 5,56 | 6,40 | 24 | 0 | 29,32 | 0,23 |
| log(1+x) + Z-score | 10 | 5,56 | 6,40 | 22 | 0 | 29,32 | 0,25 |

![Concentração da SQT](../outputs/figures/fig_escala_outliers.png)

**Figura 3 — Curva de concentração da SQT.**
- **Leitura:** eixo x mostra a % de alimentos, ordenados do mais extremo ao menos extremo; eixo y mostra a % acumulada da dispersão total. A diagonal tracejada seria uma contribuição igual de todos.
- **O que observar:** com Z-score puro, a curva sobe quase vertical. **1% dos alimentos (6) concentram 23,0% da SQT** [tab_escala_comparacao]. São o coentro desidratado (z = 18,2 em Ferro, sozinho 8,7% da SQT), os caldos em tablete (z ≈ 14,7 em Sódio), a gema de ovo (z = 14,0 em Colesterol), o leite em pó e o lambari frito [tab_outliers]. Com log+Z, a mesma fatia cai para **5,6%**.
- **Decisão:** sem o log, o agrupamento ficaria refém de meia dúzia de alimentos.

**Consequência prática.** Com Z-score puro, Ward em K = 8 produz um grupo **unitário** e dois grupos com n ≤ 5, enquanto o maior grupo chega a 65% dos alimentos em K = 4. Com log+Z, o menor grupo tem 24 alimentos em K = 8 e nenhum grupo tem n ≤ 5 [tab_escala_comparacao].

A silhueta é *maior* sem o log (0,38 contra 0,23 em K = 8). Isso não favorece o Z puro: a silhueta premia isolar pontos muito distantes (os outliers ficam com b(i) ≫ a(i)) ao lado de um grupo gigante. É exatamente a armadilha que o livro aponta ao ler a silhueta "junto com o dendrograma e com a interpretação" (§9.5).

![Boxplots padronizados](../outputs/figures/fig_escala_boxplot.png)

**Figura 4 — Boxplots das variáveis padronizadas nas duas escalas.**
- **Leitura:** eixo y em unidades de desvio-padrão; pontos laranja são valores atípicos.
- **O que observar:**
  - À esquerda (Z puro), as caixas estão espremidas perto de zero e há atípicos até z = 18.
  - À direita (log+Z), as caixas são comparáveis e o |z| máximo cai para 6,4 [tab_escala_comparacao].
  - Os únicos extremos negativos com log+Z são os 8 óleos em Potássio (z = −4,3). São alimentos realmente distintos (100% lipídio, sem minerais), não erros [tab_outliers].
- **Decisão:** **log(1+x) seguido de Z-score** nas 12 variáveis ativas, com distância euclidiana.

### 4.3 Métodos hierárquicos e correlação cofenética

Apliquei as quatro ligações do §9.2 à mesma matriz e cortei cada árvore em K = 5, o K escolhido na Seção 4.4.

| Ligação | Corr. cofenética | R² (K=5) | Silhueta (K=5) | Maior grupo (%) | Grupos com n ≤ 5 | Tamanhos | ARI vs Ward |
|---|---:|---:|---:|---:|---:|---|---:|
| Ward | 0,605 | 0,586 | 0,304 | 38,743 | 0 | 222 / 171 / 107 / 45 / 28 | 1,000 |
| Completa | 0,759 | 0,548 | 0,366 | 49,564 | 1 | 284 / 210 / 47 / 30 / 2 | 0,666 |
| Média | 0,817 | 0,241 | 0,269 | 89,878 | 2 | 515 / 28 / 27 / 2 / 1 | 0,154 |
| Simples | 0,661 | 0,034 | 0,254 | 99,302 | 4 | 569 / 1 / 1 / 1 / 1 | 0,008 |

![Dendrogramas das ligações](../outputs/figures/fig_dendrogramas_ligacoes.png)

**Figura 5 — Dendrogramas das quatro ligações (30 últimos ramos), com corte em K = 5 (tracejado).**
- **Leitura:** o eixo y é a altura da junção. Cada ramo inferior resume vários alimentos.
- **O que observar:**
  - A ligação **simples** tem forma de escada: os alimentos entram um a um num grupo que cresce. É o **encadeamento** do §9.2.3, e no corte em K = 5 um grupo tem **99,3%** dos alimentos e os outros 4 são unitários.
  - A ligação **média** concentra **89,9%** dos alimentos num só grupo.
  - A **completa** chega a 49,6% e tem um grupo com 2 alimentos.
  - **Ward** dá grupos de 222, 171, 107, 45 e 28 alimentos, com R² = 58,6% [tab_ligacoes].
- **Decisão:** usar Ward.

**A correlação cofenética aponta o contrário.** A ligação média tem a maior (0,82), seguida da completa (0,76) e da simples (0,66). Ward fica em último (0,60) [tab_ligacoes]. A explicação é que a cofenética mede a fidelidade às **distâncias entre pares**. A ligação média preserva bem as distâncias porque funde quase tudo aos poucos num grupo só, mas não produz uma partição útil. Ward não preserva as distâncias pequenas: as alturas dele medem aumentos de SQI, não distâncias. Em compensação, ele minimiza a SQI a cada fusão, que é o critério que importa para uma partição (Prop. 9.1). **Lição: a cofenética avalia o dendrograma como representação das distâncias, não a qualidade da partição.**

As partições discordam muito entre si. Em relação a Ward, o ARI é 0,67 para a completa, 0,15 para a média e 0,01 para a simples [tab_ligacoes]. A escolha da ligação muda o resultado, como o livro antecipa.

### 4.4 Escolha do número de grupos K

| K | R² Ward (%) | R² k-médias (%) | Silhueta Ward | Silhueta k-médias | CH Ward | CH k-médias | Salto de altura (Ward) | Menor grupo k-médias | Ganho de R² (p.p.) | ARI médio | ARI P5 | ARI P95 |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2 | 30,341 | 33,091 | 0,302 | 0,332 | 248,706 | 282,401 | 23,718 | 277 | -- | 0,986 | 0,965 | 1,000 |
| 3 | 42,479 | 47,617 | 0,295 | 0,329 | 210,472 | 259,069 | 4,846 | 160 | 14,526 | 0,969 | 0,880 | 1,000 |
| 4 | 51,906 | 55,931 | 0,319 | 0,352 | 204,704 | 240,717 | 5,565 | 35 | 8,314 | 0,902 | 0,724 | 0,988 |
| 5 | 58,643 | 61,094 | 0,304 | 0,326 | 201,351 | 222,983 | 9,763 | 34 | 5,163 | 0,871 | 0,762 | 0,976 |
| 6 | 61,748 | 64,204 | 0,263 | 0,283 | 183,056 | 203,396 | 1,260 | 31 | 3,110 | 0,828 | 0,602 | 0,988 |
| 7 | 64,486 | 66,973 | 0,264 | 0,272 | 171,290 | 191,293 | 1,964 | 31 | 2,769 | 0,780 | 0,590 | 0,957 |
| 8 | 66,697 | 69,562 | 0,234 | 0,263 | 161,651 | 184,466 | 0,042 | 31 | 2,589 | 0,827 | 0,699 | 0,955 |
| 9 | 68,898 | 71,104 | 0,244 | 0,267 | 156,174 | 173,476 | 3,698 | 21 | 1,541 | 0,857 | 0,747 | 0,962 |
| 10 | 70,262 | 72,282 | 0,250 | 0,264 | 147,800 | 163,131 | 0,009 | 19 | 1,178 | 0,821 | 0,722 | 0,892 |
| 11 | 71,624 | 74,117 | 0,250 | 0,270 | 141,857 | 160,929 | 0,029 | 16 | 1,835 | 0,830 | 0,682 | 0,918 |
| 12 | 72,981 | 75,008 | 0,195 | 0,222 | 137,754 | 153,067 | 0,600 | 16 | 0,891 | 0,714 | 0,616 | 0,890 |
| 13 | 74,220 | 76,105 | 0,200 | 0,226 | 134,356 | 148,632 | 1,584 | 16 | 1,097 | -- | -- | -- |
| 14 | 75,177 | 77,050 | 0,202 | 0,228 | 130,229 | 144,365 | 0,762 | 2 | 0,945 | -- | -- | -- |
| 15 | 76,011 | 77,622 | 0,199 | 0,207 | 126,292 | 138,249 | 0,038 | 2 | 0,572 | -- | -- | -- |

![Critérios para K](../outputs/figures/fig_criterios_k.png)

**Figura 6 — Quatro critérios para K = 2…15 (Ward em azul; Ward → k-médias em laranja; linha pontilhada em K = 5).**
- **(a) Cotovelo do R².** Eixo y = SQE/SQT. Os ganhos ao acrescentar um grupo são 14,5 p.p. (2→3), 8,3 (3→4), 5,2 (4→5), 3,1 (5→6) e menos de 3 p.p. daí em diante [tab_criterios_k]. A curva verga entre 4 e 6. Em K = 5 o k-médias explica **61,1%** da SQT.
- **(b) Silhueta média.** Fica entre 0,21 e 0,35 para qualquer K. O máximo é 0,352 em K = 4, e K = 5 tem 0,326 [tab_criterios_k]. Toda a curva está na faixa que Kaufman e Rousseeuw leem como "estrutura fraca" (0,25–0,50). Os alimentos formam um **contínuo** com regiões mais densas, não nuvens isoladas.
- **(c) Calinski-Harabasz.** Cai sempre a partir de K = 2 (282 → 138), o comportamento que o livro descreve: o CH costuma favorecer K pequeno [tab_criterios_k].
- **(d) Saltos no dendrograma de Ward.** Barras = diferença entre a altura da fusão que reduz K a K − 1 e a anterior. O maior salto é em K = 2 (23,7) e o segundo em **K = 5 (9,8)**. Depois disso, nenhum passa de 3,7 [tab_alturas_ward].

| K | Altura K→K−1 | Altura K+1→K | Folga do corte | Δ SQI da fusão K→K−1 (h²/2) |
|---:|---:|---:|---:|---:|
| 2 | 64,54 | 40,82 | 23,72 | 2.082,60 |
| 3 | 40,82 | 35,97 | 4,85 | 833,16 |
| 4 | 35,97 | 30,41 | 5,56 | 647,10 |
| 5 | 30,41 | 20,65 | 9,76 | 462,39 |
| 6 | 20,65 | 19,39 | 1,26 | 213,14 |
| 7 | 19,39 | 17,42 | 1,96 | 187,93 |
| 8 | 17,42 | 17,38 | 0,04 | 151,78 |
| 9 | 17,38 | 13,68 | 3,70 | 151,06 |
| 10 | 13,68 | 13,67 | 0,01 | 93,62 |
| 11 | 13,67 | 13,65 | 0,03 | 93,50 |
| 12 | 13,65 | 13,05 | 0,60 | 93,11 |
| 13 | 13,05 | 11,46 | 1,58 | 85,10 |
| 14 | 11,46 | 10,70 | 0,76 | 65,68 |
| 15 | 10,70 | 10,66 | 0,04 | 57,24 |

![BIC](../outputs/figures/fig_bic.png)

**Figura 7 — BIC das misturas gaussianas (§9.4) por estrutura de covariância.**
- **Leitura:** eixo x é o número de componentes; eixo y é o BIC (menor é melhor).
- **O que observar:**
  - Na covariância **livre**, o BIC tem **mínimo em K = 5** (7.159), contra 7.231 em K = 6 e 8.332 em K = 4 [tab_bic].
  - As estruturas esférica, comum e diagonal continuam caindo até K = 15. É o caso, citado pelo livro, em que o BIC tenta imitar distribuições assimétricas e com massa em zero empilhando componentes.
- **Decisão:** reforça K = 5. O mínimo da covariância livre é o único bem definido.

| K | spherical | diag | tied | full |
|---:|---:|---:|---:|---:|
| 1 | 19.584 | 19.654 | 14.369 | 14.369 |
| 2 | 17.595 | 14.646 | 14.013 | 10.606 |
| 3 | 16.024 | 11.570 | 13.257 | 9.050 |
| 4 | 14.475 | 10.195 | 12.966 | 8.332 |
| 5 | 13.785 | 8.178 | 12.588 | 7.159 |
| 6 | 13.367 | 7.771 | 12.446 | 7.231 |
| 7 | 13.013 | 7.392 | 12.303 | 7.543 |
| 8 | 12.839 | 7.212 | 12.162 | 7.176 |
| 9 | 12.759 | 7.218 | 12.102 | 7.572 |
| 10 | 12.508 | 7.154 | 12.008 | 7.900 |
| 11 | 12.360 | 6.859 | 11.803 | 8.578 |
| 12 | 11.549 | 6.778 | 11.801 | 8.450 |
| 13 | 11.437 | 6.681 | 11.764 | 9.023 |
| 14 | 11.320 | 6.245 | 11.749 | 9.234 |
| 15 | 11.234 | 6.235 | 11.630 | 9.746 |

![Estabilidade](../outputs/figures/fig_estabilidade.png)

**Figura 8 — Estabilidade por subamostragem (§9.9.5).**
- **Leitura:** para cada K, sorteei 200 subamostras com 80% dos alimentos, refiz Ward → k-médias e comparei com a partição da amostra completa pelo ARI nos alimentos em comum. A linha é o ARI médio e a faixa vai do percentil 5 ao 95.
- **O que observar:**
  - Até K = 5 o ARI médio fica em 0,87 ou mais (0,99; 0,97; 0,90; **0,87**).
  - Em K = 6 e 7 cai para 0,83 e 0,78, e o P5 desce a 0,60 [tab_criterios_k].
- **Decisão:** a partir de K = 6, os cortes passam a depender da amostra.

**Decisão sobre K: K = 5**, porque é onde os critérios convergem:
- segundo maior salto do dendrograma;
- mínimo do BIC com covariância livre;
- último K com estabilidade de pelo menos 0,87;
- silhueta de 0,33, próxima do máximo;
- fim da região de ganhos grandes de R².

K = 2 maximiza silhueta, CH e saltos, mas só separa os alimentos pobres em proteína e minerais (vegetais/amiláceos e gorduras/açúcares) dos densos em nutrientes (Figura 9). É pouco informativo para o problema. **K = 9** (salto de 3,7 e estabilidade de 0,86) fica como refinamento, usado na comparação com a TACO.

### 4.5 Modelo final: Ward → k-médias

Seguindo o §9.3, os centroides do corte de Ward em K = 5 serviram de partida para o k-médias, que ajusta as fronteiras.

| Medida | Valor |
|---|---:|
| K | 5,000 |
| SQT | 6.864,000 |
| SQI Ward | 2.838,753 |
| SQI Ward → k-médias | 2.670,506 |
| SQI k-médias++ (100 partidas) | 2.668,054 |
| R² Ward (%) | 58,643 |
| R² final (%) | 61,094 |
| Alimentos que trocaram de grupo | 58,000 |
| ARI Ward vs final | 0,798 |
| ARI final vs k-médias++ | 0,934 |
| Silhueta média | 0,326 |
| Alimentos com silhueta < 0 | 34,000 |

- **SQI.** O k-médias reduziu a SQI de 2.838,8 para 2.670,5 e elevou o R² de 58,6% para **61,1%**, movendo 58 alimentos de grupo (ARI = 0,80 com o Ward puro) [tab_modelo_final].
- **Mínimo global.** Um k-médias++ com 100 partidas aleatórias chega a SQI = 2.668,1, só 0,09% menor *(cálculo meu: 1 − 2.668,1/2.670,5)*, com ARI = 0,93 em relação à solução final [tab_modelo_final]. A partida de Ward praticamente atinge o melhor mínimo encontrado.

![Dendrograma de Ward](../outputs/figures/fig_dendrograma_ward.png)

**Figura 9 — Dendrograma completo de Ward, com corte em K = 5.**
- **Leitura:** cada ramo abaixo do corte tem a cor do grupo final (após o k-médias) que predomina entre suas folhas.
- **O que observar:**
  - A primeira divisão (altura 64,5) separa {Vegetais e amiláceos, Gorduras/açúcares/bebidas} de {Proteína animal, Preparações, Grãos secos}, ou seja, alimentos pobres em nutrientes por grama de alimentos densos em nutrientes.
  - Há folhas de outra cor dentro de alguns ramos (verde dentro do laranja, azul dentro do amarelo). São os alimentos que o k-médias realocou.

![Silhueta](../outputs/figures/fig_silhueta.png)

**Figura 10 — Silhueta s(i) de cada alimento, por grupo.**
- **Leitura:** barras horizontais ordenadas; a linha tracejada é a média (0,33).
- **O que observar:**
  - Os grupos 1 (Vegetais e amiláceos) e 2 (Proteína animal) têm silhuetas altas e **nenhum** valor negativo. São núcleos bem definidos.
  - Os grupos 3 (Preparações) e 4 (Grãos secos) concentram os valores negativos: 19 de 99 e 12 de 55 alimentos. Eles são zonas de transição.
  - Ao todo, 34 alimentos (5,9%) têm s(i) < 0, dos quais 3 no grupo 5 [tab_modelo_final; contagem por grupo *(cálculo meu, sobre `rotulos_final.parquet`)*].
- **Decisão:** a interpretação dos grupos 3 e 4 deve ser mais cautelosa.

### 4.6 Descrição e nomes dos grupos

| Grupo | n | Prot. | Lip. | Colest. | Carb. | Fibra | Ca | Mg | P | Fe | Na | K | Zn | Umid. | Energia | Cinzas |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1. Vegetais e amiláceos | 210 | 1,1 | 0,2 | 0,0 | 11,1 | 2,0 | 14,0 | 11,0 | 22,5 | 0,3 | 2,0 | 186,5 | 0,2 | 86,8 | 48,0 | 0,5 |
| 2. Proteína animal | 175 | 21,4 | 9,0 | 84,0 | 0,0 | 0,0 | 11,0 | 20,0 | 203,0 | 1,1 | 68,0 | 274,0 | 2,2 | 64,6 | 196,0 | 1,2 |
| 3. Preparações e panificados | 99 | 5,8 | 6,0 | 3,0 | 32,5 | 2,1 | 32,0 | 17,0 | 87,0 | 1,1 | 272,0 | 144,0 | 0,6 | 43,0 | 255,0 | 1,4 |
| 4. Grãos secos e sementes | 55 | 13,2 | 3,9 | 0,0 | 56,3 | 9,1 | 111,0 | 109,0 | 276,0 | 4,4 | 14,0 | 522,0 | 2,0 | 9,8 | 362,0 | 2,5 |
| 5. Gorduras, açúcares e bebidas | 34 | 0,0 | 5,8 | 0,0 | 3,5 | 0,0 | 2,0 | 1,0 | 1,5 | 0,0 | 8,5 | 5,0 | 0,0 | 28,4 | 370,5 | 0,1 |
| Geral | 573 | 5,6 | 2,2 | 0,0 | 7,9 | 1,1 | 16,0 | 17,0 | 82,0 | 0,6 | 37,0 | 216,0 | 0,6 | 69,1 | 147,0 | 0,9 |

| Grupo | n | Prot. | Lip. | Colest. | Carb. | Fibra | Ca | Mg | P | Fe | Na | K | Zn | Umid. | Energia | Cinzas |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1. Vegetais e amiláceos | 210 | 1,6 | 0,6 | 0,0 | 19,2 | 2,4 | 25,2 | 17,2 | 31,1 | 0,5 | 7,3 | 211,2 | 0,3 | 78,0 | 83,1 | 0,6 |
| 2. Proteína animal | 175 | 22,6 | 12,0 | 115,3 | 0,9 | 0,0 | 98,2 | 21,9 | 247,7 | 1,4 | 354,3 | 275,3 | 2,6 | 62,6 | 207,9 | 1,9 |
| 3. Preparações e panificados | 99 | 5,8 | 9,3 | 17,9 | 35,8 | 2,4 | 60,5 | 21,2 | 100,3 | 1,5 | 892,7 | 165,2 | 1,0 | 46,2 | 245,9 | 2,9 |
| 4. Grãos secos e sementes | 55 | 14,1 | 14,5 | 2,2 | 50,6 | 12,7 | 180,4 | 130,7 | 328,8 | 6,8 | 121,9 | 699,1 | 2,8 | 18,0 | 373,7 | 2,8 |
| 5. Gorduras, açúcares e bebidas | 34 | 0,5 | 38,9 | 14,4 | 20,8 | 0,1 | 4,2 | 1,0 | 5,1 | 0,1 | 114,7 | 6,5 | 0,0 | 39,7 | 426,0 | 0,3 |
| Geral | 573 | 9,9 | 9,2 | 39,4 | 19,6 | 2,5 | 67,2 | 29,3 | 136,3 | 1,5 | 283,6 | 257,5 | 1,3 | 59,8 | 197,6 | 1,6 |

As tabelas acima trazem os valores por 100 g na escala original. Uso a mediana como referência principal, porque as distribuições são assimétricas, e a média como complemento (§9.5). Os desvios-padrão estão em `outputs/tables/tab_perfil_dp.csv`.

![Perfil padronizado](../outputs/figures/fig_perfil_heatmap.png)

**Figura 11 — Perfil padronizado.**
- **Leitura:** cada célula é a média do grupo em log(1+x) padronizado. Laranja indica acima da média geral, azul abaixo. À direita do traço estão as variáveis suplementares.
- **O que observar:** cada grupo tem uma "assinatura" de 2 a 4 variáveis, descrita na tabela abaixo.

| # | Nome | n | Assinatura (mediana por 100 g, origem: tab_perfil_mediana; z: Figura 11) |
|---|---|---|---|
| 1 | **Vegetais e amiláceos** | 210 | Origem vegetal, sem sal e sem gordura: proteína 1,1 g, lipídios 0,2 g, sódio 2 mg, colesterol 0. Potássio na média. Umidade mediana de 86,8 g (suplementar) |
| 2 | **Proteína animal** | 175 | Proteína 21,4 g, colesterol 84 mg, carboidrato e fibra 0. z = +1,1 (Prot.) e +1,3 (Colest.) |
| 3 | **Preparações e panificados** | 99 | Sódio 272 mg (z = +0,9), carboidrato 32,5 g, umidade intermediária (43 g). Perfil "médio" nas demais variáveis |
| 4 | **Grãos secos e sementes** | 55 | Umidade 9,8 g, fibra 9,1 g (z = +1,8), Mg 109 mg (+1,7), Fe 4,4 mg (+1,7), K 522 mg. Os mais densos em micronutrientes |
| 5 | **Gorduras, açúcares e bebidas** | 34 | Proteína ≈ 0 e minerais ≈ 0 (K: z = −3,0; Mg −2,3; P −2,2). Energia média de 426 kcal concentrada em lipídio ou açúcar |

| Grupo | Alimento | Grupo TACO | Dist. ao centroide | Silhueta |
|---:|---|---|---:|---:|
| 1 | Cebola, crua | Verduras/hortaliças | 0,55 | 0,55 |
| 1 | Cajá-Manga, cru | Frutas | 0,60 | 0,56 |
| 1 | Abóbora, cabotian, cozida | Verduras/hortaliças | 0,69 | 0,54 |
| 1 | Batata, doce, cozida | Verduras/hortaliças | 0,70 | 0,55 |
| 1 | Batata, baroa, cozida | Verduras/hortaliças | 0,70 | 0,53 |
| 2 | Porco, pernil, cru | Carnes | 0,54 | 0,50 |
| 2 | Frango, sobrecoxa, sem pele, assada | Carnes | 0,68 | 0,54 |
| 2 | Frango, caipira, inteiro, com pele, cozido | Carnes | 0,74 | 0,50 |
| 2 | Frango, sobrecoxa, com pele, assada | Carnes | 0,75 | 0,54 |
| 2 | Porco, costela, crua | Carnes | 0,75 | 0,50 |
| 3 | Baião de dois, arroz e feijão-de-corda | Preparados | 1,16 | 0,17 |
| 3 | Empada de frango, pré-cozida, assada | Carnes | 1,33 | 0,33 |
| 3 | Pão, trigo, francês | Cereais | 1,36 | 0,29 |
| 3 | Yakisoba | Preparados | 1,41 | 0,23 |
| 3 | Coxinha de frango, frita | Carnes | 1,47 | 0,34 |
| 4 | Aveia, flocos, crua | Cereais | 0,98 | 0,34 |
| 4 | Grão-de-bico, cru | Leguminosas | 1,33 | 0,43 |
| 4 | Farinha, de centeio, integral | Cereais | 1,37 | 0,33 |
| 4 | Chocolate, meio amargo | Açucarados | 1,68 | 0,19 |
| 4 | Feijão, fradinho, cru | Leguminosas | 1,81 | 0,43 |
| 5 | Refrigerante, tipo limão | Bebidas | 1,95 | 0,35 |
| 5 | Chantilly, spray, com gordura vegetal | Industrializados | 2,00 | 0,32 |
| 5 | Refrigerante, tipo água tônica | Bebidas | 2,06 | 0,40 |
| 5 | Refrigerante, tipo laranja | Bebidas | 2,11 | 0,20 |
| 5 | Refrigerante, tipo guaraná | Bebidas | 2,17 | 0,41 |

O nome do grupo 1 vem da sua composição. 82% dele são frutas e verduras, e 87% têm umidade ≥ 60 g. Mas o que o define sem exceção é o que **falta**: 99% têm colesterol zero, 95% têm sódio ≤ 20 mg, 96% têm lipídios < 3 g e 93% têm proteína < 5 g *(cálculo meu, sobre `rotulos_final.parquet`)*. Por isso entram nele também 21 alimentos secos de origem vegetal, como farinhas de mandioca, polvilho, arroz branco cru, fubá, rapadura, melado e doces de fruta. Como a Umidade não é variável ativa, a água não os separa das frutas.

**Alimentos representativos** (os mais próximos do centroide) [tab_representantes]:
- **Grupo 1:** cebola crua, cajá-manga, abóbora cozida, batata-doce cozida.
- **Grupo 2:** pernil de porco cru e sobrecoxa de frango assada.
- **Grupo 3:** baião de dois, empada de frango, pão francês, yakisoba e coxinha.
- **Grupo 4:** aveia em flocos, grão-de-bico cru e farinha de centeio integral.
- **Grupo 5:** refrigerantes e chantilly em spray. Os óleos estão no mesmo grupo, mas longe do centroide, porque o grupo junta "gordura pura" e "açúcar puro". O ponto em comum é a **ausência** de proteína e de minerais: são alimentos de densidade nutricional quase nula, as "calorias vazias".

![Boxplots por grupo](../outputs/figures/fig_boxplots_grupos.png)

**Figura 12 — Distribuição de 8 nutrientes por grupo (escala symlog, exceto umidade).**
- **Leitura:** eixo x é o número do grupo; eixo y é o teor por 100 g.
- **O que observar:**
  - As caixas mostram a variabilidade dentro de cada grupo que a média esconde.
  - O grupo 5 tem a maior amplitude em Lipídios e Umidade. Ele mistura óleo (100 g de lipídio, 0 de água) e refrigerante (≈ 90 g de água, 0 de lipídio), unidos pela ausência de nutrientes.
  - O grupo 2 é o único com colesterol sistematicamente acima de zero.
- **Decisão:** confirma que o nome do grupo 5 descreve o que **falta**, não o que sobra.

![ACP](../outputs/figures/fig_acp.png)

**Figura 13 — Projeção nos dois primeiros componentes principais.**
- **Leitura:**
  - O CP1 (42% da variância) é um eixo de "densidade de nutrientes": as setas de P, Zn, Prot., Mg, K e Fe apontam para a direita.
  - O CP2 (25%) opõe origem vegetal (Fibra e Carb. para cima) a origem animal (Colest., Lip. e Na para baixo).
  - Os X marcam os centroides [tab_acp_variancia].
- **O que observar:**
  - Os grupos 1, 2, 4 e 5 ocupam regiões distintas.
  - O grupo 3 fica no **centro** do plano, entre todos os outros. É coerente com a silhueta baixa: preparações misturam ingredientes de vários grupos.
  - Não há espaços vazios entre as nuvens. Como no exemplo USArrests do livro, os grupos são **fatias de um contínuo**.
  - A ACP explica só 67% da variância, então sobreposições no plano não significam sobreposição em 12 dimensões (§9.5).

### 4.7 Comparação com a classificação da TACO

| Grupo TACO | C1 | C2 | C3 | C4 | C5 | Total |
|---|---:|---:|---:|---:|---:|---:|
| Verduras/hortaliças | 81 | 0 | 15 | 3 | 0 | 99 |
| Frutas | 92 | 0 | 0 | 2 | 1 | 95 |
| Açucarados | 7 | 0 | 4 | 5 | 4 | 20 |
| Carnes | 0 | 108 | 6 | 0 | 0 | 114 |
| Pescados | 0 | 47 | 1 | 0 | 0 | 48 |
| Ovos | 1 | 6 | 0 | 0 | 0 | 7 |
| Cereais | 12 | 0 | 37 | 13 | 1 | 63 |
| Preparados | 3 | 6 | 17 | 1 | 2 | 29 |
| Leite | 1 | 8 | 11 | 1 | 0 | 21 |
| Industrializados | 0 | 0 | 3 | 0 | 2 | 5 |
| Leguminosas | 8 | 0 | 3 | 19 | 0 | 30 |
| Nozes/sementes | 1 | 0 | 1 | 8 | 0 | 10 |
| Miscelâneas | 0 | 0 | 1 | 3 | 1 | 5 |
| Gorduras/óleos | 0 | 0 | 0 | 0 | 14 | 14 |
| Bebidas | 4 | 0 | 0 | 0 | 9 | 13 |
| Total | 210 | 175 | 99 | 55 | 34 | 573 |

![Contingência](../outputs/figures/fig_contingencia.png)

**Figura 14 — Grupos TACO (linhas) × clusters (colunas).**
- **Leitura:** os números são contagens, e a cor indica a % da linha, isto é, a fração de cada grupo TACO que caiu em cada cluster. As linhas estão ordenadas pelo cluster modal.
- **O que observar:** um bloco diagonal claro no alto (frutas e verduras no cluster 1; carnes, pescados e ovos no 2; gorduras no 5) e linhas "espalhadas" no meio (Cereais, Preparados, Leite, Açucarados).

| Partição | ARI | NMI | Pureza dos clusters | Cobertura dos grupos TACO |
|---|---:|---:|---:|---:|
| Final (K=5) | 0,390 | 0,488 | 0,471 | 0,806 |
| Refinamento (K=9) | 0,372 | 0,523 | 0,543 | 0,623 |
| K=15 (mesmo nº da TACO) | 0,338 | 0,542 | 0,604 | 0,482 |

| Medida | Valor |
|---|---:|
| ARI observado | 0,390 |
| ARI sob permutação: média | -0,000 |
| ARI sob permutação: máx. | 0,016 |
| p-valor (2000 permutações) | 0,000 |
| Homogeneidade | 0,395 |
| Completude | 0,637 |

**Métricas de concordância** [tab_concordancia, tab_permutacao]:
- **ARI = 0,39.** Num teste de permutação, que embaralha os rótulos da TACO 2.000 vezes, o ARI tem média de 0,000 e máximo de 0,016, logo p < 0,001. A concordância é muito maior que a do acaso, mas está longe de 1.
- **NMI = 0,49.**
- **Homogeneidade = 0,39 e completude = 0,64.** Os grupos TACO tendem a ficar inteiros dentro de um cluster (completude alta), mas cada cluster mistura vários grupos TACO (homogeneidade baixa). É o esperado ao comparar 5 clusters com 15 grupos.
- **Cobertura = 80,6%.** Essa é a fração de alimentos que estão no cluster modal do seu grupo TACO. Os outros 111 alimentos (19,4%) ficam num cluster que não é o "do seu grupo" [saída de s06].
- **Pureza = 47,1%.** Em média, menos da metade de cada cluster vem do seu grupo TACO dominante.

| Grupo TACO | n | Cluster modal | % no cluster modal | Nº de clusters ocupados |
|---|---:|---|---:|---:|
| Verduras/hortaliças | 99 | 1. Vegetais e amiláceos | 81,8 | 3 |
| Frutas | 95 | 1. Vegetais e amiláceos | 96,8 | 3 |
| Açucarados | 20 | 1. Vegetais e amiláceos | 35,0 | 4 |
| Carnes | 114 | 2. Proteína animal | 94,7 | 2 |
| Pescados | 48 | 2. Proteína animal | 97,9 | 2 |
| Ovos | 7 | 2. Proteína animal | 85,7 | 2 |
| Cereais | 63 | 3. Preparações e panificados | 58,7 | 4 |
| Preparados | 29 | 3. Preparações e panificados | 58,6 | 5 |
| Leite | 21 | 3. Preparações e panificados | 52,4 | 4 |
| Industrializados | 5 | 3. Preparações e panificados | 60,0 | 2 |
| Leguminosas | 30 | 4. Grãos secos e sementes | 63,3 | 3 |
| Nozes/sementes | 10 | 4. Grãos secos e sementes | 80,0 | 3 |
| Miscelâneas | 5 | 4. Grãos secos e sementes | 60,0 | 3 |
| Gorduras/óleos | 14 | 5. Gorduras, açúcares e bebidas | 100,0 | 1 |
| Bebidas | 13 | 5. Gorduras, açúcares e bebidas | 69,2 | 2 |

| Cluster | n | Grupo TACO dominante | Pureza (%) | 2º grupo TACO | % 2º | Nº de grupos TACO |
|---|---:|---|---:|---|---:|---:|
| 1. Vegetais e amiláceos | 210 | Frutas | 43,8 | Verduras/hortaliças | 38,6 | 10 |
| 2. Proteína animal | 175 | Carnes | 61,7 | Pescados | 26,9 | 5 |
| 3. Preparações e panificados | 99 | Cereais | 37,4 | Preparados | 17,2 | 11 |
| 4. Grãos secos e sementes | 55 | Leguminosas | 34,5 | Cereais | 23,6 | 9 |
| 5. Gorduras, açúcares e bebidas | 34 | Gorduras/óleos | 41,2 | Bebidas | 26,5 | 8 |

**Onde coincidem.** A análise recupera três **macrofamílias** de origem [tab_taco_por_grupo]:
- **Vegetal fresco:** 96,8% das Frutas e 81,8% das Verduras/hortaliças estão no cluster 1.
- **Animal:** 94,7% das Carnes, 97,9% dos Pescados e 85,7% dos Ovos estão no cluster 2.
- **Gordura:** 100% de Gorduras e óleos estão no cluster 5.

Mesmo assim, nenhum cluster corresponde a um único grupo TACO. O cluster 1 junta Frutas (43,8%) e Verduras (38,6%) com alimentos de outros 8 grupos, e o cluster 2 junta Carnes (61,7%) e Pescados (26,9%) [tab_cluster_pureza]. **A composição não distingue fruta de verdura, nem carne de peixe.**

**Onde divergem e por quê.**

| Grupo TACO | Alimento | Cluster | Silhueta |
|---|---|---|---:|
| Açucarados | Doce, de leite, cremoso | 3. Preparações e panificados | 0,22 |
| Açucarados | Quindim | 3. Preparações e panificados | 0,16 |
| Açucarados | Achocolatado, pó | 4. Grãos secos e sementes | 0,13 |
| Açucarados | Chocolate, meio amargo | 4. Grãos secos e sementes | 0,19 |
| Açucarados | Açúcar, refinado | 5. Gorduras, açúcares e bebidas | 0,24 |
| Açucarados | Geléia, mocotó, natural | 5. Gorduras, açúcares e bebidas | 0,33 |
| Bebidas | Café, infusão 10% | 1. Vegetais e amiláceos | 0,45 |
| Bebidas | Coco, água de | 1. Vegetais e amiláceos | 0,44 |
| Carnes | Coxinha de frango, frita | 3. Preparações e panificados | 0,34 |
| Carnes | Empada de frango, pré-cozida, assada | 3. Preparações e panificados | 0,33 |
| Cereais | Arroz, tipo 2, cozido | 1. Vegetais e amiláceos | 0,32 |
| Cereais | Milho, verde, cru | 1. Vegetais e amiláceos | 0,28 |
| Cereais | Aveia, flocos, crua | 4. Grãos secos e sementes | 0,34 |
| Cereais | Farinha, de centeio, integral | 4. Grãos secos e sementes | 0,33 |
| Cereais | Milho, amido, cru | 5. Gorduras, açúcares e bebidas | -0,02 |
| Frutas | Macaúba, crua | 4. Grãos secos e sementes | -0,03 |
| Frutas | Tucumã, cru | 4. Grãos secos e sementes | 0,02 |
| Frutas | Mamão verde, doce em calda, drenado | 5. Gorduras, açúcares e bebidas | -0,10 |
| Industrializados | Chantilly, spray, com gordura vegetal | 5. Gorduras, açúcares e bebidas | 0,32 |
| Industrializados | Maionese, tradicional com ovos | 5. Gorduras, açúcares e bebidas | 0,17 |
| Leguminosas | Feijão, fradinho, cozido | 1. Vegetais e amiláceos | 0,24 |
| Leguminosas | Feijão, rosinha, cozido | 1. Vegetais e amiláceos | 0,22 |
| Leguminosas | Tremoço, em conserva | 3. Preparações e panificados | 0,12 |
| Leguminosas | Ervilha, enlatada, drenada | 3. Preparações e panificados | 0,13 |
| Leite | Leite, fermentado | 1. Vegetais e amiláceos | 0,16 |
| Leite | Queijo, prato | 2. Proteína animal | 0,20 |
| Leite | Queijo, parmesão | 2. Proteína animal | 0,22 |
| Leite | Leite, de vaca, desnatado, pó | 4. Grãos secos e sementes | -0,04 |
| Miscelâneas | Shoyu | 3. Preparações e panificados | 0,12 |
| Miscelâneas | Gelatina, sabores variados, pó | 5. Gorduras, açúcares e bebidas | 0,05 |
| Nozes/sementes | Pupunha, cozida | 1. Vegetais e amiláceos | 0,19 |
| Nozes/sementes | Coco, cru | 3. Preparações e panificados | 0,10 |
| Ovos | Ovo, de galinha, clara, cozida, 10 minutos | 1. Vegetais e amiláceos | 0,14 |
| Pescados | Pescada, filé, molho escabeche | 3. Preparações e panificados | -0,05 |
| Preparados | Salada, de legumes, cozida no vapor | 1. Vegetais e amiláceos | 0,46 |
| Preparados | Tabule | 1. Vegetais e amiláceos | 0,46 |
| Preparados | Bife à cavalo, com contra filé | 2. Proteína animal | 0,50 |
| Preparados | Barreado | 2. Proteína animal | 0,47 |
| Preparados | Acarajé | 4. Grãos secos e sementes | -0,07 |
| Preparados | Tapioca, com manteiga | 5. Gorduras, açúcares e bebidas | 0,01 |
| Preparados | Cuscuz, de milho, cozido com sal | 5. Gorduras, açúcares e bebidas | -0,07 |
| Verduras/hortaliças | Batata, frita, tipo chips, industrializada | 3. Preparações e panificados | 0,24 |
| Verduras/hortaliças | Pão, de queijo, cru | 3. Preparações e panificados | 0,28 |
| Verduras/hortaliças | Caruru, cru | 4. Grãos secos e sementes | 0,21 |
| Verduras/hortaliças | Coentro, folhas desidratadas | 4. Grãos secos e sementes | 0,30 |

1. **Grau de refino (Cereais e Açucarados).** Os 63 Cereais se espalham por 4 clusters [tab_contingencia; tab_taco_por_grupo]:
   - 12 no cluster 1: arroz branco cru **e** cozido, farinha de trigo, fubá, canjica e polenta. São amiláceos refinados, pobres em proteína, gordura, sódio e minerais;
   - 13 no cluster 4: arroz **integral** cru, aveia, farinha de centeio integral e pães integrais e de aveia. São versões integrais, ricas em fibra, Mg e Fe;
   - 37 no cluster 3: pães, biscoitos, bolos, massas e pastéis. São produtos com sal, gordura ou açúcar adicionados;
   - 1 no cluster 5: o amido de milho, carboidrato puro sem minerais.
   
   O arroz tipo 1 cru e o cozido ficam juntos no cluster 1, e o arroz integral cru vai para o 4. Nos cereais, o que separa é o **refino**, não o cozimento. Os Açucarados seguem a mesma lógica: rapadura, melado e mel, que preservam minerais, ficam no cluster 1, e o **açúcar refinado** vai para o 5, junto dos óleos [tab_divergentes].
2. **Água adicionada no preparo (Leguminosas e Leite).** Nas leguminosas o cozimento separa. 7 dos 8 feijões e lentilhas **cozidos** vão para o cluster 1 (a exceção é o feijão jalo cozido), e os 10 grãos de feijão, grão-de-bico, guandu e lentilha **crus** para o 4 [tab_contingencia]. Cozinhar o feijão multiplica a umidade de cerca de 13 g para 80 g, e todos os nutrientes por 100 g caem na mesma proporção. Em escala log, isso desloca o alimento inteiro para a região dos vegetais. No Leite, só 52,4% estão no cluster modal, e os teores de água vão de 2,7 g (leite integral em pó) a 90 g (iogurte natural):
   - o leite integral em pó e os 7 queijos vão para Proteína animal;
   - o leite desnatado em pó vai para Grãos secos;
   - iogurtes, leite de cabra, creme de leite, ricota e leite condensado, 11 de 21, vão para Preparações [tab_contingencia].
3. **Preparações e processados mistos (Alimentos preparados, Industrializados).** Os Preparados ocupam 5 clusters, com só 58,6% no modal [tab_taco_por_grupo]:
   - salada de legumes e tabule vão para Vegetais e amiláceos;
   - bife a cavalo e barreado, para Proteína animal;
   - cuscuz e tapioca com manteiga, para Gorduras/açúcares.
   
   Uma preparação herda a composição do seu ingrediente dominante. O mesmo vale para alimentos que a TACO classifica pela matéria-prima: a coxinha e a empada (Carnes) e o pão de queijo (Verduras, por ser feito de polvilho de mandioca) caem em "Preparações e panificados", porque o que define a composição é a massa e o sal.
4. **Grupos heterogêneos por construção (Bebidas).** Água de coco, caldo de cana, café em infusão e cerveja vão para o cluster 1. Os refrigerantes (9 de 13) vão para o 5 [tab_contingencia]. O grupo junta bebidas de origem vegetal com bebidas que são só água e açúcar.

**Refinar K não aproxima a TACO.**

| K | ARI | NMI | Pureza |
|---:|---:|---:|---:|
| 2 | 0,198 | 0,299 | 0,365 |
| 3 | 0,277 | 0,400 | 0,426 |
| 4 | 0,350 | 0,465 | 0,450 |
| 5 | 0,390 | 0,488 | 0,471 |
| 6 | 0,406 | 0,504 | 0,511 |
| 7 | 0,423 | 0,518 | 0,534 |
| 8 | 0,375 | 0,519 | 0,541 |
| 9 | 0,372 | 0,523 | 0,543 |
| 10 | 0,385 | 0,530 | 0,562 |
| 11 | 0,400 | 0,548 | 0,572 |
| 12 | 0,355 | 0,536 | 0,564 |
| 13 | 0,356 | 0,537 | 0,565 |
| 14 | 0,355 | 0,537 | 0,565 |
| 15 | 0,338 | 0,542 | 0,604 |

![ARI por K](../outputs/figures/fig_ari_por_k.png)

**Figura 15 — ARI e NMI entre os clusters e a TACO para K = 2…15.**
- **Leitura:** eixo x é o número de clusters; a linha tracejada marca os 15 grupos da TACO.
- **O que observar:**
  - O **ARI atinge o máximo em K = 7 (0,42)** e cai para **0,34 em K = 15** [tab_ari_por_k]. Mesmo com o mesmo número de grupos da TACO, a concordância é **menor** que com K = 5 a 7.
  - O NMI sobe devagar (0,49 → 0,54), porque partições mais finas sempre ganham informação mútua.
  - O refinamento K = 9 separa carne vermelha de carne branca/pescado e laticínios ricos em cálcio, mas cria cortes que a TACO não faz e continua a cortar os grupos TACO pelo estado de preparo (ARI = 0,37) [tab_concordancia].
- **Decisão:** a divergência é **estrutural**, não falta de resolução.

### 4.8 Resposta à pergunta de pesquisa

**Os grupos encontrados coincidem com a classificação da TACO só no nível das grandes famílias de origem, e não no nível dos 15 grupos.** A evidência:

- **A concordância é real, mas parcial.** ARI = 0,39 e NMI = 0,49, muito acima do acaso (p < 0,001), porém longe de 1 [tab_concordancia, tab_permutacao].
- **Coincidem** onde a origem define a composição: animal × vegetal fresco × gordura, com 82% a 100% de cada grupo TACO num único cluster [tab_taco_por_grupo].
- **Divergem** por três mecanismos:
  - o **grau de refino**: integral × refinado em Cereais, rapadura × açúcar refinado em Açucarados;
  - a **água adicionada ou retirada no preparo**: feijão cru × cozido, leite em pó × iogurte;
  - a **mistura de ingredientes**: Preparados, salgados classificados pela matéria-prima e Bebidas.
- **A divergência é robusta.** Ela não é artefato de K: nenhum K de 2 a 15 passa de ARI = 0,42 [tab_ari_por_k]. Também não é artefato das decisões de pré-processamento (Seção 4.9).

A TACO classifica **o que o alimento é**, e o agrupamento classifica **do que o alimento é feito, por 100 g**. As duas lógicas convergem para alimentos in natura e divergem para tudo que foi refinado, cozido, desidratado ou misturado.

### 4.9 Análise de sensibilidade

| Alternativa | ARI vs final | ARI vs TACO | Silhueta | Menor grupo | Maior grupo |
|---|---:|---:|---:|---:|---:|
| Final: 12 var., log+Z, Ward → k-médias | 1,000 | 0,390 | 0,326 | 34 | 210 |
| Só Ward (sem refinamento) | 0,798 | 0,373 | 0,304 | 28 | 222 |
| k-médias++ (100 partidas) | 0,934 | 0,389 | 0,330 | 35 | 202 |
| Mistura gaussiana, cov. livre | 0,586 | 0,364 | 0,228 | 31 | 168 |
| + Umidade (13 variáveis) | 0,786 | 0,381 | 0,317 | 32 | 182 |
| 15 variáveis (com Energia, Cinzas, Umidade) | 0,766 | 0,375 | 0,304 | 30 | 185 |
| Z-score sem log | 0,441 | 0,205 | 0,359 | 3 | 368 |
| Só macronutrientes (5 var.) | 0,677 | 0,356 | 0,479 | 18 | 226 |
| Só minerais (7 var.) | 0,494 | 0,246 | 0,307 | 37 | 209 |

Cada linha muda **uma** decisão [tab_sensibilidade]:

- **Método.** Trocar o refinamento ou o método muda pouco a partição: k-médias++ dá ARI de 0,93 com a final, Ward puro 0,80 e a mistura gaussiana com covariância livre 0,59. O ARI contra a TACO fica entre 0,36 e 0,39 em todos.
- **Variáveis.** Recolocar a Umidade (ARI = 0,79 com a final) ou usar as 15 variáveis (0,77) também muda pouco, e o ARI com a TACO fica em 0,38.
- **Escala.** A decisão com maior impacto é a escala. Sem o log, a partição muda bastante (ARI = 0,44 com a final) e o menor grupo tem só 3 alimentos. A concordância com a TACO cai à metade (0,20), porque os grupos passam a ser definidos por outliers.
- **Blocos de variáveis.** Só macronutrientes dão a maior silhueta (0,48), mas um ARI menor com a TACO (0,36). Só minerais dão a pior concordância com a TACO (0,25).

**A conclusão da Seção 4.8, de que a concordância é parcial e fica em torno de ARI ≈ 0,35–0,39, vale para todas as alternativas que não deixam os outliers dominar.**

---

## 5. Conclusão

1. **Variáveis.**
   - Energia é redundante com os macronutrientes (R² = 0,997).
   - A soma U + P + L + C + Cinzas é fechada em 100 g (VIF de até 3.253).
   - Cinzas é quase igual ao Sódio (r = 0,96).
   
   Com 12 variáveis ativas e Energia, Cinzas e Umidade como suplementares, o VIF máximo cai para 5,5 [tab_vif, tab_redundancias].
2. **Escala.** O log(1+x) seguido de Z-score é necessário. Com Z puro, 1% dos alimentos concentra 23% da SQT e surgem grupos unitários; com o log, essa fatia cai para 5,6% e nenhum grupo tem menos de 22 alimentos [tab_escala_comparacao].
3. **Método.** Ward foi a única ligação a produzir grupos equilibrados, apesar de ter a menor correlação cofenética (0,60 contra 0,82 da média). A ligação média e a simples deixam 90% e 99% dos alimentos num só grupo [tab_ligacoes]. Refinado pelo k-médias, o modelo explica 61,1% da SQT [tab_modelo_final].
4. **K = 5.** É o ponto de convergência entre o segundo maior salto de Ward (9,8), o mínimo do BIC com covariância livre, a estabilidade de 0,87 e o cotovelo do R² [tab_criterios_k, tab_bic]. A silhueta de 0,33 indica estrutura fraca: os grupos são regiões de um contínuo, não nuvens isoladas.
5. **Grupos.**
   - Vegetais e amiláceos (210): vegetais in natura e amiláceos sem sal nem gordura
   - Proteína animal (175)
   - Preparações e panificados (99)
   - Grãos secos e sementes (55)
   - Gorduras, açúcares e bebidas (34)
   
   Cada um tem uma assinatura nutricional clara [tab_perfil_mediana].
6. **TACO.** A coincidência é parcial: ARI = 0,39 e NMI = 0,49 (p < 0,001). Ela é alta para as macrofamílias de origem (Frutas 97%, Pescados 98%, Carnes 95%, Gorduras 100% num único cluster) e baixa para Cereais, Leite, Preparados e Açucarados, espalhados em 4 ou 5 clusters [tab_taco_por_grupo]. O grau de refino, a água do preparo e a mistura de ingredientes pesam mais na composição do que a origem botânica ou o tipo de produto. Por isso, aumentar K não aproxima a TACO (ARI máximo de 0,42).

**Limitações.**
- Zeros codificados para "traço" e "não aplicável" são tratados como valores reais.
- Os 8 óleos sem análise de minerais aparecem como "sem minerais", o que reforça sua separação.
- A base cobre 573 dos 597 alimentos.
- A silhueta baixa recomenda ler os grupos como segmentação descritiva, não como tipos naturais.

**Extensões possíveis.** Duas extensões seguem os tópicos avançados do Cap. 9: k-medoides com distância de Manhattan, mais robusto a extremos (§9.9.2), e repetir a análise numa base sem água (nutrientes por 100 g de matéria seca), que eliminaria o efeito de cozimento e testaria se a divergência com a TACO vem principalmente da umidade.

---

### Reprodutibilidade

```bash
uv venv .venv --python 3.12
uv pip install --python .venv/bin/python polars numpy scipy scikit-learn matplotlib fastexcel pyarrow
.venv/bin/python src/run_all.py     # ~15 s; gera outputs/ e este relatório
```

Três reexecuções consecutivas produziram as 25 tabelas `.csv` byte a byte idênticas.

### Referência

- *Métodos Estatísticos Multivariados*, Capítulo 9: Análise de agrupamentos (p. 148–176).
- NEPA/UNICAMP. *Tabela Brasileira de Composição de Alimentos (TACO)*, 4ª ed. revisada e ampliada. Campinas, 2011.
- Sokal, R. R.; Rohlf, F. J. (1962). The comparison of dendrograms by objective methods. *Taxon*, 11(2), 33–40 (correlação cofenética).
- Kaufman, L.; Rousseeuw, P. J. (1990). *Finding Groups in Data*. Wiley (interpretação da silhueta, citada no Cap. 9).

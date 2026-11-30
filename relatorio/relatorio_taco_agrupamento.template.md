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

{{tab:tab_grupos_taco}}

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

{{tab:tab_redundancias}}

- **Energia.** É calculada pela TACO a partir dos macronutrientes. A regressão de Energia em Proteína, Lipídios e Carboidrato (sem intercepto) tem R² = 0,997, com coeficientes 4,28, 8,76 e 3,86 kcal/g, praticamente os fatores de Atwater (4, 9, 4) [tab_redundancias]. Mantê-la daria peso dobrado à densidade energética.
- **Fechamento composicional.** Umidade + Proteína + Lipídios + Carboidrato + Cinzas soma 100,01 g em média (dp 0,54 g), e 92,7% dos alimentos ficam entre 99 e 101 g [tab_redundancias]. O carboidrato é calculado "por diferença" e fecha a soma. Com as cinco variáveis no modelo, qualquer uma é determinada pelas outras quatro.
- **Cinzas e Sódio.** r = 0,96 na escala original, porque o sal domina o resíduo mineral [tab_redundancias].

A tabela de VIF (fator de inflação da variância, VIF_j = [R⁻¹]_jj) quantifica o efeito de cada exclusão:

{{tab:tab_vif}}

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

{{tab:tab_descritivas}}

Os nutrientes têm forte assimetria à direita. Ferro (12,8), Sódio (12,5) e Cálcio (5,4) são os casos extremos. Depois de log(1+x), as assimetrias caem para 1,8, 0,2 e 0,6 [tab_descritivas].

![Distribuições](../outputs/figures/fig_distribuicoes.png)

**Figura 2 — Histogramas na escala original (cinza) e após log(1 + x) (azul).**
- **Leitura:** eixo x é o valor por 100 g (ou seu log); eixo y é o número de alimentos.
- **O que observar:**
  - Na escala original, quase todos os alimentos ficam na primeira barra e poucos se espalham numa cauda longa.
  - Depois do log, a massa se espalha, e a barra em zero (os zeros estruturais) fica separada do resto.
- **Decisão:** o log(1+x) torna as diferenças relativas, em que dobrar o teor conta igual em qualquer nível, e preserva os zeros como zeros.

{{tab:tab_escala_comparacao}}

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

{{tab:tab_ligacoes}}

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

{{tab:tab_criterios_k}}

![Critérios para K](../outputs/figures/fig_criterios_k.png)

**Figura 6 — Quatro critérios para K = 2…15 (Ward em azul; Ward → k-médias em laranja; linha pontilhada em K = 5).**
- **(a) Cotovelo do R².** Eixo y = SQE/SQT. Os ganhos ao acrescentar um grupo são 14,5 p.p. (2→3), 8,3 (3→4), 5,2 (4→5), 3,1 (5→6) e menos de 3 p.p. daí em diante [tab_criterios_k]. A curva verga entre 4 e 6. Em K = 5 o k-médias explica **61,1%** da SQT.
- **(b) Silhueta média.** Fica entre 0,21 e 0,35 para qualquer K. O máximo é 0,352 em K = 4, e K = 5 tem 0,326 [tab_criterios_k]. Toda a curva está na faixa que Kaufman e Rousseeuw leem como "estrutura fraca" (0,25–0,50). Os alimentos formam um **contínuo** com regiões mais densas, não nuvens isoladas.
- **(c) Calinski-Harabasz.** Cai sempre a partir de K = 2 (282 → 138), o comportamento que o livro descreve: o CH costuma favorecer K pequeno [tab_criterios_k].
- **(d) Saltos no dendrograma de Ward.** Barras = diferença entre a altura da fusão que reduz K a K − 1 e a anterior. O maior salto é em K = 2 (23,7) e o segundo em **K = 5 (9,8)**. Depois disso, nenhum passa de 3,7 [tab_alturas_ward].

{{tab:tab_alturas_ward}}

![BIC](../outputs/figures/fig_bic.png)

**Figura 7 — BIC das misturas gaussianas (§9.4) por estrutura de covariância.**
- **Leitura:** eixo x é o número de componentes; eixo y é o BIC (menor é melhor).
- **O que observar:**
  - Na covariância **livre**, o BIC tem **mínimo em K = 5** (7.159), contra 7.231 em K = 6 e 8.332 em K = 4 [tab_bic].
  - As estruturas esférica, comum e diagonal continuam caindo até K = 15. É o caso, citado pelo livro, em que o BIC tenta imitar distribuições assimétricas e com massa em zero empilhando componentes.
- **Decisão:** reforça K = 5. O mínimo da covariância livre é o único bem definido.

{{tab:tab_bic}}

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

{{tab:tab_modelo_final}}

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

{{tab:tab_perfil_mediana}}

{{tab:tab_perfil_media}}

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

{{tab:tab_representantes}}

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

{{tab:tab_contingencia}}

![Contingência](../outputs/figures/fig_contingencia.png)

**Figura 14 — Grupos TACO (linhas) × clusters (colunas).**
- **Leitura:** os números são contagens, e a cor indica a % da linha, isto é, a fração de cada grupo TACO que caiu em cada cluster. As linhas estão ordenadas pelo cluster modal.
- **O que observar:** um bloco diagonal claro no alto (frutas e verduras no cluster 1; carnes, pescados e ovos no 2; gorduras no 5) e linhas "espalhadas" no meio (Cereais, Preparados, Leite, Açucarados).

{{tab:tab_concordancia}}

{{tab:tab_permutacao}}

**Métricas de concordância** [tab_concordancia, tab_permutacao]:
- **ARI = 0,39.** Num teste de permutação, que embaralha os rótulos da TACO 2.000 vezes, o ARI tem média de 0,000 e máximo de 0,016, logo p < 0,001. A concordância é muito maior que a do acaso, mas está longe de 1.
- **NMI = 0,49.**
- **Homogeneidade = 0,39 e completude = 0,64.** Os grupos TACO tendem a ficar inteiros dentro de um cluster (completude alta), mas cada cluster mistura vários grupos TACO (homogeneidade baixa). É o esperado ao comparar 5 clusters com 15 grupos.
- **Cobertura = 80,6%.** Essa é a fração de alimentos que estão no cluster modal do seu grupo TACO. Os outros 111 alimentos (19,4%) ficam num cluster que não é o "do seu grupo" [saída de s06].
- **Pureza = 47,1%.** Em média, menos da metade de cada cluster vem do seu grupo TACO dominante.

{{tab:tab_taco_por_grupo}}

{{tab:tab_cluster_pureza}}

**Onde coincidem.** A análise recupera três **macrofamílias** de origem [tab_taco_por_grupo]:
- **Vegetal fresco:** 96,8% das Frutas e 81,8% das Verduras/hortaliças estão no cluster 1.
- **Animal:** 94,7% das Carnes, 97,9% dos Pescados e 85,7% dos Ovos estão no cluster 2.
- **Gordura:** 100% de Gorduras e óleos estão no cluster 5.

Mesmo assim, nenhum cluster corresponde a um único grupo TACO. O cluster 1 junta Frutas (43,8%) e Verduras (38,6%) com alimentos de outros 8 grupos, e o cluster 2 junta Carnes (61,7%) e Pescados (26,9%) [tab_cluster_pureza]. **A composição não distingue fruta de verdura, nem carne de peixe.**

**Onde divergem e por quê.**

{{tab:tab_divergentes}}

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

{{tab:tab_ari_por_k}}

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

{{tab:tab_sensibilidade}}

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

# Roteiro de fala — Análise de Agrupamentos na Tabela TACO

Alinhado com a versão final: `Agrupamentos_na_Tabela_TACO.zip` (`main.tex`, 721 linhas).

## Como usar

- Cada bloco `### N. Título` é um slide, na ordem do PDF. Os slides automáticos de índice que o tema põe no começo de cada seção aparecem como **[Índice]**.
- O texto entre aspas é a fala, palavra por palavra, escrita para ser **dita**: frases curtas, pausa em cada ponto.
- `[colchetes]` são ações (apontar, passar o slide). **Negrito** = ênfase na voz.
- `⏱` = tempo aproximado. Total: cerca de **30 minutos**.
- `> Nota:` são avisos só para você, não se fala.
- No fim: **Perguntas prováveis**, com respostas prontas.

Origem dos números: `outputs/tables/` (gerados por `src/run_all.py`), `outputs/intermediate/rotulos_final.parquet` e `Projeto_Alimentos.xlsx`. As distâncias arroz × batata × aveia (2,2 e 6,5) foram calculadas à parte sobre `outputs/intermediate/X_final.npy` (cálculo meu); não estão em nenhum slide.

---

## Abertura

### 1. Capa ⏱ 0:30

"Boa tarde a todos. Meu nome é [seu nome], e hoje eu vou apresentar uma análise de agrupamentos feita sobre a Tabela TACO, a Tabela Brasileira de Composição de Alimentos.

A pergunta que guia o trabalho é simples: **se juntarmos os alimentos pelo que eles contêm, os grupos que aparecem batem com a classificação oficial da tabela?**"

### 2. Sumário ⏱ 0:20

"A apresentação tem oito partes. Primeiro, o contexto e os dados. Depois, três decisões que todo agrupamento exige: quais variáveis usar, em que escala comparar e com qual método juntar. Em seguida, quantos grupos formar e que grupos apareceram. Por fim, a comparação com a tabela oficial e as conclusões."

---

## Seção 1 — Contexto e Dados

### [Índice] ⏱ 0:05

"Começando pelo contexto."

### 3. Tabela Brasileira de Composição de Alimentos ⏱ 1:15

"TACO é a sigla de **Ta**bela Brasileira de **Co**mposição de Alimentos.

[Item 1.] Ela funciona como um **dicionário nutricional**: para cada alimento consumido no Brasil, diz quanto há de cada nutriente em cem gramas da parte comestível.

[Item 2.] Foi feita pelo NEPA, o Núcleo de Estudos e Pesquisas em Alimentação da Unicamp, com apoio do governo federal. Nós usamos a quarta edição, de 2011.

[Item 3.] Por que ela existe? Porque as tabelas estrangeiras, como a do Departamento de Agricultura americano, não traziam muitos alimentos típicos brasileiros, ou traziam valores diferentes. Variedade, solo, clima e modo de preparo mudam a composição de um alimento.

[Item 4.] Por isso a TACO fez análises de laboratório, com métodos padronizados, em amostras compradas aqui no Brasil.

[Item 5.] E ela é usada por nutricionistas, em pesquisas de consumo alimentar e em políticas públicas, como a merenda escolar."

### 4. Problema (tabela dos 15 grupos) ⏱ 1:15

"A tabela organiza os 573 alimentos que usamos em **quinze grupos**.

[Percorra a tabela de cima para baixo.]

Os três maiores são carnes, com 114 alimentos, verduras, com 99, e frutas, com 95. Juntos, eles somam mais da metade da base. Na outra ponta, ovos, miscelâneas e industrializados têm sete alimentos ou menos.

Dois detalhes vão importar mais tarde.

Primeiro: o grupo é dado pelo **ingrediente**, não pelo preparo. O arroz integral cru e o arroz integral cozido estão os dois em 'Cereais', mesmo com composições muito diferentes por cem gramas.

Segundo: alguns grupos são definidos pela **origem**, como carnes e frutas. Outros, pelo **processamento**, como 'alimentos preparados' e 'produtos açucarados'."

> Nota: o slide diz "pela *origem*". Na fala, se quiser ser preciso, diga "pela origem e pelo tipo do alimento".

### 5. Problema (pergunta e receita) ⏱ 1:00

"E aqui está o problema.

[Aponte para a frase de cima.]

Se a gente **ignorar** esses rótulos e juntar os alimentos só pelo que eles **contêm**, proteína, gordura, sal, fibra, os grupos que aparecem são os mesmos?

[Aponte para a 'Receita', siga as setas.]

Para responder, seguimos seis passos, e cada um depende do anterior. Um: que informação temos de cada alimento. Dois: quais nutrientes usar para comparar. Três: como comparar números em miligramas com números em gramas, e o que fazer com valores extremos. Quatro: como juntar os alimentos parecidos. Cinco: onde parar de juntar, ou seja, quantos grupos formar. E seis, em laranja, o objetivo: os grupos batem com a TACO?

Uma regra vale para todos os passos: cada decisão foi tomada **olhando os dados**, e não por gosto."

### 6. Dados ⏱ 1:30

"Os dados têm uma linha por alimento e uma coluna por nutriente.

[Aponte para a tabela.]

Aqui estão três linhas como exemplo: arroz cozido, aveia crua e batata cozida, com proteína, gordura, carboidrato, fibra e água, tudo em gramas por cem gramas. **Guardem esses três**, porque eles vão voltar.

[Itens.]

São **573 alimentos**. A tabela original tem 597; os outros 24 ficaram de fora por terem algum valor não medido ou em reavaliação.

São **quinze nutrientes**: água, energia, proteína, gordura, colesterol, carboidrato, fibra, cinzas e sete minerais: cálcio, magnésio, fósforo, ferro, sódio, potássio e zinco.

Quando a TACO escreve 'traço', que é uma quantidade pequena demais para medir, ou 'não se aplica', como colesterol num vegetal, nós registramos zero.

[Parágrafo de baixo.]

E há uma **coluna escondida**: o grupo oficial. Os tamanhos variam muito, de cinco alimentos, nas Miscelâneas, que são coisas como café em pó, shoyu e gelatina, até 114, nas Carnes. Reparem no exemplo: arroz e aveia são 'Cereais', mas a batata é 'Verduras e hortaliças'."

### 7. O que é um agrupamento ⏱ 1:15

"Mas o que é, afinal, um agrupamento?

Imaginem uma despensa com 573 potes **sem rótulo**. Vocês só podem abrir e ver o que tem dentro. Agrupar é arrumar as prateleiras de modo que potes **parecidos** fiquem na **mesma** prateleira, potes **diferentes** fiquem em prateleiras **diferentes**, e cada pote fique em exatamente uma prateleira.

[Bloco 'Por que precisamos de um método?'.]

Por que não arrumar na mão? Porque não dá para testar todas as arrumações. Com só cinquenta potes e quatro prateleiras, já são mais de cinco vezes dez elevado a vinte e oito maneiras. Os métodos de agrupamento encontram arrumações **boas** sem testar todas.

[Bloco 'E os rótulos?'.]

E os grupos da TACO **não entram** na arrumação. Eles ficam escondidos. Só no fim comparamos as prateleiras com os rótulos, para ver se coincidem.

Daqui em diante eu vou chamar as prateleiras de **clusters**, para não confundir com os grupos da TACO."

---

## Seção 2 — Variáveis

### [Índice] + Divisor "Variáveis" ⏱ 0:05

"Primeira decisão: quais nutrientes usar para comparar."

### 8. Como medir se dois alimentos são parecidos (pergunta e fórmula) ⏱ 1:30

"Voltando aos três alimentos.

[Bloco 'Pergunta'.]

O **arroz cozido** se parece mais com a **aveia**, que é cereal como ele, ou com a **batata cozida**, que na tabela é verdura?

Olhando os números de antes: arroz e batata cozidos têm **muita água**, 69 e 86 gramas, e pouca proteína. A aveia crua tem só 9 gramas de água e mais de todo o resto. Então, pela composição, o arroz cozido parece mais com a batata. Se isso for verdade, a análise vai colocar arroz e batata no mesmo cluster, **contra** a classificação oficial. A resposta aparece no fim.

[Aponte para a fórmula.]

Para responder com rigor, precisamos de uma **distância**. Ela se calcula assim: para cada nutriente, pegamos a diferença entre os dois alimentos e elevamos ao quadrado, para o sinal não importar. Somamos essas diferenças nos doze nutrientes e tiramos a raiz quadrada.

É a distância euclidiana: a mesma régua do dia a dia, só que com doze dimensões em vez de duas ou três. **Quanto maior o número, mais diferentes os alimentos são.**"

> Nota: a fórmula soma até 12, e não 15. Se perguntarem, "doze" é o número de nutrientes que sobra depois da decisão do próximo slide.

### 9. Como medir se dois alimentos são parecidos (consequência e três colunas) ⏱ 2:00

"Essa fórmula tem uma consequência importante.

[Bloco 'Consequência'.]

Cada nutriente funciona como um **voto** sobre o quanto dois alimentos são diferentes. Se duas colunas medem **a mesma coisa**, essa coisa vota **duas vezes** e ganha peso extra, sem ninguém ter decidido isso. Por isso, antes de agrupar, procuramos colunas repetidas **disfarçadas**.

[Bloco 'Três colunas que repetem informação'.]

E encontramos três.

Um: a **energia**. Ela não é medida, é calculada. Cada grama de proteína dá cerca de quatro quilocalorias, cada grama de gordura, nove, e cada grama de carboidrato, quatro. São os **fatores de Atwater**: valores médios de quanta energia o corpo aproveita de cada grama de nutriente. Então a energia já está contida em proteína, gordura e carboidrato. Nos dados, uma regressão da energia sobre esses três nutrientes explica 99,7% da variação.

Dois: a **água**. Água, proteína, gordura, carboidrato e cinzas somam cem gramas. Sabendo os outros quatro, a água está determinada: é o que sobra.

Três: as **cinzas**. Cinza é o resíduo mineral que sobra quando se queima o alimento. Ela acompanha os minerais, e, nos alimentos salgados, principalmente o sal. E também entra no fechamento dos cem gramas.

A decisão: usamos **doze nutrientes** para comparar os alimentos. Energia, água e cinzas saem da distância, mas continuam disponíveis para **descrever** os clusters depois."

> Nota: "quem domina esse resíduo é o sal" (texto do slide) vale para os alimentos salgados, não para todos. A correlação de Spearman de cinzas é maior com fósforo (0,72) do que com sódio (0,65). Por isso a fala diz "nos alimentos salgados, principalmente o sal". Ver pergunta 3.
> O 99,7% é o R² da regressão da energia (`tab_regressao_energia`); não está no slide.

### 10. Os zeros também contam uma história (mapa de correlação) ⏱ 1:30

"Este mapa mostra a correlação entre cada par de nutrientes.

[Explique a leitura.] Cada quadrado cruza dois nutrientes. **Laranja** quer dizer que eles sobem juntos. **Azul** quer dizer que, quando um sobe, o outro desce. Quanto mais forte a cor, mais forte a relação. Usamos a correlação de Spearman, que compara a **ordem** dos alimentos, e não os valores brutos, para que poucos alimentos extremos não dominem o resultado.

E por que o título fala de zeros? Porque **58% dos alimentos têm colesterol zero e 38% têm fibra zero**. Numa análise comum, uma coluna com tantos zeros levantaria suspeita. Aqui não: **um zero não é falta de dado, é informação**. Planta não produz colesterol, então colesterol zero indica origem vegetal. Carne não tem fibra, então fibra zero indica origem animal, ou um produto refinado, como óleo e açúcar. O zero, sozinho, já diz se o alimento é planta ou bicho. Por isso essas duas colunas **ficam**."

> Nota: 58% e 38% não estão no slide (conferidos em `rotulos_final.parquet`: 58,1% e 38,2%).

### 11. Os zeros também contam uma história (interpretação) ⏱ 2:00

"O que o mapa mostra, em cinco padrões.

[Item 1.] **A água dilui tudo.** Energia e umidade têm correlação de menos 0,98. Mais água deixa menos espaço nos cem gramas para proteína, gordura e carboidrato.

[Item 2.] **Existe um bloco animal.** Proteína, fósforo, zinco, ferro e colesterol sobem juntos, com correlações entre 0,73 e 0,88. São as carnes, os peixes e os ovos.

[Item 3.] **Animal contra vegetal.** O colesterol é oposto à fibra, menos 0,67, e ao carboidrato, menos 0,62. E fibra e carboidrato andam juntos, 0,68. Esse eixo vai reaparecer no mapa dos alimentos.

[Item 4.] **Cinzas segue os minerais**: fósforo 0,72, sódio 0,65, magnésio 0,61. Faz sentido, porque cinza é o resíduo mineral. Mais um motivo para ela ser redundante.

[Item 5.] **Alguns nutrientes têm lógica própria.** O cálcio é fraco com quase tudo. E sódio e potássio têm correlação de praticamente zero, 0,04: o sódio vem do sal que a gente adiciona; o potássio é natural do alimento.

[Bloco 'O que isso mostra'.]

Conclusão: os nutrientes se organizam em dois blocos, animal e vegetal, o que já antecipa os clusters finais. E a redundância forte aparece justamente nas variáveis que cortamos: energia, água e cinzas."

> Nota: no bloco do slide há um erro de digitação: "antecipando **dos** clusters" → "antecipando **os** clusters".

---

## Seção 3 — Escala

### [Índice] + Divisor "Escala" ⏱ 0:05

"Segunda decisão: como comparar números de tamanhos muito diferentes."

### 12. Unidades diferentes ⏱ 2:00

"Temos dois problemas de escala.

[Bloco 'Problema 1'.]

O primeiro: as **unidades** são diferentes. A gordura vai de zero a cem gramas. O sódio vai de zero a **22.300 miligramas**, no caldo de carne em tablete. Na conta da distância, uma diferença de mil miligramas de sódio pesaria muito mais do que uma diferença de cinquenta gramas de gordura, só porque o número é maior.

[Bloco 'Problema 2'.]

A primeira solução é **padronizar**, o chamado escore Z. Cada valor vira 'quantos desvios-padrão ele está acima ou abaixo da média'. Assim, todos os nutrientes passam a falar a mesma língua e pesam igual.

Mas só padronizar não basta, e esse é o segundo problema: os **valores extremos**. A maioria dos alimentos tem pouco ferro e pouco sódio, mas alguns têm centenas de vezes mais. Mesmo padronizados, eles ficam tão longe de todos que puxam a análise sozinhos. Só padronizando, **1% dos alimentos responde por 23% de toda a variação** dos dados, e o método acaba criando um cluster com um único alimento.

[Bloco 'Solução: log(1+x)'.]

A solução é aplicar o **logaritmo** antes de padronizar. Ele faz o **dobro valer o mesmo passo** em qualquer nível: ir de 100 para 200 miligramas e ir de 1.000 para 2.000 miligramas viram a mesma distância, 0,69. E o 'mais um' dentro do log garante que o zero continue sendo zero, o que importa, porque acabamos de ver que o zero é informação.

Com o logaritmo, a fatia daquele 1% mais extremo cai de 23% para **5,6%**."

> Nota: o bloco "Problema 2" do slide traz a padronização, que é a solução do Problema 1. A fala acima contorna isso. Os números 23% e 5,6% vêm de `tab_escala_comparacao` e sustentam a conclusão 2; não estão neste slide.

### 13. O efeito do logaritmo, nutriente por nutriente ⏱ 1:00

"Aqui está o efeito do logaritmo em cada nutriente.

[Linha de cima, cinza.] Em cinza, os valores originais: quase todos os alimentos amontoados perto de zero e uma cauda longa à direita, com poucos alimentos muito extremos.

[Linha de baixo, azul.] Em azul, depois do logaritmo: os valores se espalham de forma muito mais equilibrada.

Em números: a assimetria do ferro cai de 12,8 para 1,8, e a do sódio, de 12,5 para 0,2. Assimetria zero é uma distribuição simétrica.

A decisão: **logaritmo e depois padronização**."

---

## Seção 4 — Método

### [Índice] + Divisor "Método" ⏱ 0:05

"Terceira decisão: como juntar os parecidos."

### 14. O agrupamento hierárquico ⏱ 2:00

"O método que usamos é o **agrupamento hierárquico**.

[Bloco 'De maneira resumida'.]

Ele funciona em três passos. Começa com 573 clusters, um para cada alimento. Junta os **dois clusters mais parecidos**. E repete, até sobrar um cluster só.

Cada junção vira um galho de uma árvore, chamada **dendrograma**. Para obter K clusters, basta **cortar** a árvore na altura certa.

[Bloco 'Distância entre grupos'.]

Mas há um detalhe que muda tudo. No começo, cada cluster tem um alimento só, e a distância entre eles é a que já vimos. Depois de algumas junções, os clusters têm **vários** alimentos. Por exemplo: um cluster com arroz e batata cozidos, e outro com aveia e grão-de-bico. Entre eles existem quatro pares de alimentos, e portanto quatro distâncias possíveis. Qual usar?

A **ligação** é a regra que escolhe.

A ligação **simples** usa a distância do par **mais próximo**.

A **completa** usa a do par **mais distante**.

A **média** usa a média de **todos os pares**.

E a de **Ward** pensa diferente. Ela pergunta: se eu juntar esses dois clusters, os alimentos vão ficar muito espalhados em volta da média do cluster novo? E junta o par que **menos espalha**."

### 15. Dendrogramas ⏱ 1:15

"Cada regra produz uma árvore diferente. Aqui estão as quatro, na TACO.

[Explique a leitura.] Os alimentos estão na base. Os galhos sobem juntando clusters, e a **altura** de cada junção mostra o quanto eram diferentes os dois clusters que se juntaram.

[Aponte para a ligação simples.] Olhem a **simples**: ela forma uma **escada**. Basta um par de alimentos próximos para juntar dois clusters, então os clusters vão se encadeando e engolindo tudo, um alimento de cada vez.

[Aponte para Ward.] Agora olhem a de **Ward**: os galhos se dividem em blocos de tamanhos parecidos. É exatamente o que queremos para formar grupos úteis."

### 16. A forma de juntar muda completamente o resultado ⏱ 1:30

"A tabela confirma em números. Cortamos as quatro árvores em cinco clusters.

[Explique as colunas.] A cofenética mede se a árvore preserva as distâncias. O **R²** mede quanto das diferenças entre alimentos é explicado pelos clusters: quanto maior, melhor. A silhueta mede o quanto os clusters estão separados. 'Maior grupo' é a porcentagem dos alimentos que caiu no maior cluster. E 'ARI versus Ward' mede o quanto cada divisão se parece com a de Ward, onde um é idêntica.

[Coluna 'Maior grupo'.] A **simples** joga 99% dos alimentos num cluster só. A **média**, 90%. Ou seja: um cluster gigante e quatro minúsculos. Isso não serve para nada. A **completa** põe metade dos alimentos num cluster.

[Linha Ward.] **Ward** tem o maior R², 0,59, e clusters equilibrados: 222, 171, 107, 45 e 28 alimentos."

### 17. Por que Ward, se ele tira a pior nota num indicador? ⏱ 1:15

"Mas uma pergunta é justa.

[Coluna 'Cofenética'.] Ward tem a **menor** correlação cofenética, 0,60. A média tem a maior, 0,82. Por que, então, escolher Ward?

Porque a cofenética responde **outra pergunta**. Ela mede se a árvore inteira respeita as distâncias entre os alimentos, e não se o corte gera uma boa divisão. A ligação média tem a maior cofenética e, ao ser cortada, põe 90% dos alimentos num cluster só.

[Bloco 'O que isso mostra'.]

Ward é a ligação que produz os clusters mais equilibrados: o maior tem 39% dos alimentos. A lição é que **um indicador alto não garante uma boa divisão**.

A decisão: método de **Ward**."

---

## Seção 5 — Quantos grupos

### [Índice] + Divisor "Quantos grupos" ⏱ 0:05

"Quarta decisão: quantos grupos formar."

### 18. Não há número certo de grupos: decidimos com cinco critérios ⏱ 1:30

"Não existe um número 'certo' de grupos. O que existe são critérios, e cada um responde a uma pergunta diferente.

[Percorra a tabela.]

O **cotovelo do R²** pergunta: a partir de quantos clusters criar mais um quase não melhora?

Os **saltos da árvore** perguntam: em que ponto a árvore teve que juntar clusters muito diferentes? Um salto grande quer dizer que ali dois clusters diferentes foram forçados a se juntar, então é bom cortar antes.

A **silhueta** pergunta: cada alimento está mais perto do seu cluster do que do cluster vizinho?

O **BIC** pergunta: qual número de grupos explica melhor os dados sem complicar demais?

E a **estabilidade** pergunta: se refizermos tudo com 80% dos alimentos, os clusters se repetem?

É como pedir a opinião de cinco juízes. Nenhum é perfeito sozinho. Escolhemos onde a maioria concorda e onde os grupos fazem sentido."

### 19. Encontrando K ⏱ 2:00

"Aqui estão quatro desses critérios. Em todos os painéis, o eixo horizontal é o número de clusters, K.

[Painel do R².] O R² sempre sobe, porque mais clusters sempre explicam mais. O que importa é **quanto** ele sobe. De dois para três clusters, ganhamos 14,5 pontos percentuais; de três para quatro, 8,3; de quatro para cinco, 5,2; e de cinco para seis, só 3,1. A curva 'dobra' entre quatro e seis. É o cotovelo.

[Painel da silhueta.] A silhueta fica entre 0,21 e 0,35 para qualquer número de clusters. Isso indica estrutura **fraca**: os alimentos formam um contínuo, sem fronteiras nítidas. Ela não aponta um número.

[Painel de Calinski-Harabasz.] O índice de Calinski-Harabasz, que compara a separação entre clusters com a dispersão dentro deles, cai desde dois clusters. É o comportamento esperado para dados com estrutura fraca.

[Painel dos saltos.] Os saltos da árvore de Ward: o maior salto está em dois clusters, e o **segundo maior está em cinco**."

### 20. Mais dois critérios apontam para 5 ⏱ 1:30

"Mais dois critérios.

[Gráfico da esquerda.] O **BIC** pune ao mesmo tempo os modelos que erram e os modelos complicados demais. **Menor é melhor**. Cada curva é uma versão do modelo, com mais ou menos liberdade para o formato dos grupos. Na versão mais flexível, o mínimo fica exatamente em **cinco**: 7.159, contra 7.231 com seis.

[Gráfico da direita.] A **estabilidade**: sorteamos 80% dos alimentos duzentas vezes e refizemos os clusters em cada sorteio. Depois medimos o quanto os resultados concordam: perto de um quer dizer que os clusters se repetem. Até cinco clusters, a concordância fica acima de 0,87. Com seis, cai para 0,83, e com sete, para 0,78. Ou seja, a partir de seis os clusters começam a mudar dependendo de quais alimentos entram."

### 21. O que cada critério indicou ⏱ 0:45

"Resumindo o que cada juiz disse.

O cotovelo aponta entre quatro e seis. Os saltos da árvore, dois e depois cinco. A silhueta não decide. O BIC aponta cinco. E a estabilidade é firme até cinco.

[Bloco 'Decisão'.]

A decisão é **K igual a cinco**: é onde três critérios apontam, saltos, BIC e estabilidade, e o cotovelo concorda. Dois clusters seria simples demais: a divisão seria só 'alimentos pobres em nutrientes' contra 'alimentos densos'."

---

## Seção 6 — Os grupos

### [Índice] + Divisor "Os grupos" ⏱ 0:05

"Agora, que grupos apareceram."

### 22. Um ajuste fino: o k-médias ⏱ 1:15

"Antes de mostrar os grupos, um ajuste fino.

A árvore de Ward **nunca desfaz** uma junção. Se um alimento foi juntado cedo no cluster 'errado', ele fica lá para sempre.

O **k-médias** corrige isso. Para cada cluster calculamos o **centroide**, que é o 'alimento médio' do cluster: a média de cada nutriente. Cada alimento é levado para o cluster cujo centroide está mais perto. Os centroides são recalculados. E isso se repete até nenhum alimento mudar de lugar. Usamos os clusters de Ward como ponto de partida.

[Bloco 'Resultado'.]

O ajuste mudou **58 alimentos** de cluster, e o R² subiu de 58,6% para **61,1%**.

E, para conferir: recomeçamos o k-médias de cem pontos de partida aleatórios, e o melhor resultado é praticamente igual. Partir de Ward já leva à melhor solução encontrada."

### 23. A árvore de Ward cortada em 5 clusters ⏱ 1:00

"Esta é a árvore final, cortada em cinco.

[Aponte para a base.] Cada folha, embaixo, é um alimento, e a cor é o cluster final, depois do ajuste do k-médias.

[Aponte para o topo.] A primeira divisão, lá em cima, separa dois mundos. De um lado, vegetais, gorduras e açúcares, que são pobres em proteína e minerais. Do outro, proteína animal, preparações e grãos secos.

Folhas de outra cor dentro de um galho são os alimentos que o k-médias mudou de lugar."

### 24. Quem está no centro de cada cluster e quem está na fronteira ⏱ 2:30

"Agora, quem são os cinco clusters. Os nomes **fomos nós que demos**, olhando os números e os alimentos de cada um. O método só entrega 'cluster um, dois, três'.

[Tabela da esquerda: os três alimentos mais próximos do centroide.]

O cluster **um**, **Vegetais e amiláceos**, tem 210 alimentos: cebola, cajá-manga, abóbora cozida. São alimentos com muita água, sem sal, sem gordura e sem colesterol.

O cluster **dois**, **Proteína animal**, tem 175: pernil de porco, sobrecoxa de frango. Mediana de 21 gramas de proteína, colesterol e nenhum carboidrato.

O cluster **três**, **Preparações e panificados**, tem 99: baião de dois, empada, pão francês. São salgados, com mediana de 272 miligramas de sódio, e com carboidrato.

O cluster **quatro**, **Grãos secos e sementes**, tem 55: aveia, grão-de-bico, farinha de centeio. Pouca água, cerca de 10 gramas, e muita fibra, magnésio e ferro.

O cluster **cinco**, **Gorduras, açúcares e bebidas**, tem 34: refrigerantes, chantilly, óleos. Quase sem proteína e sem minerais: são as calorias vazias.

[Gráfico da direita: silhueta.]

À direita, a silhueta de cada alimento. Cada barra é um alimento. Barra para a direita: o alimento está bem encaixado no seu cluster. Barra para a esquerda, negativa: ele estaria melhor no cluster vizinho.

Os clusters um e dois não têm nenhum alimento negativo: são bem definidos. Os clusters três e quatro concentram 31 dos 34 negativos. Eles são **zonas de transição**, o que faz sentido para preparações que misturam ingredientes de vários tipos.

A silhueta média é 0,33, o que indica estrutura fraca, coerente com o contínuo que vimos na escolha de K."

> Nota: tamanhos e medianas vêm de `tab_perfil_mediana`; não estão no slide.

### 25. Um mapa dos 573 alimentos ⏱ 1:45

"Por fim, um mapa de todos os alimentos.

Não dá para desenhar doze nutrientes ao mesmo tempo. A **análise de componentes principais** cria dois eixos que resumem o máximo possível deles. É como a sombra de um objeto de três dimensões projetada numa parede: perde-se um pouco, mas a forma geral aparece. Esses dois eixos guardam **67%** da informação. Cada ponto é um alimento, com a cor do seu cluster, e as setas mostram para onde cada nutriente puxa.

[Eixo horizontal.] O eixo horizontal vai de alimentos pobres em nutrientes, à esquerda, a alimentos ricos, à direita.

[Eixo vertical.] O eixo vertical opõe o vegetal, com fibra e carboidrato, ao animal, com colesterol, gordura e sal. É o mesmo eixo animal-contra-vegetal que vimos no mapa de correlação.

[Aponte para o centro.] O cluster três fica no **meio**: preparações misturam ingredientes de vários tipos.

E reparem: **não há espaços vazios** entre as nuvens. Os clusters são **fatias de um contínuo**, não caixas separadas. É por isso que a silhueta é baixa."

---

## Seção 7 — Comparação

### [Índice] + Divisor "Comparação" ⏱ 0:05

"Chegamos à pergunta principal: os grupos batem com a tabela?"

### 26. Como comparar duas classificações ⏱ 2:00

"Como comparar duas classificações?

Peguem **dois alimentos quaisquer**. Em cada classificação, eles estão juntos ou separados. As duas classificações **concordam** sobre esse par se ambas os põem juntos, ou se ambas os põem separados.

Com 573 alimentos, há **163.878 pares**. O **ARI**, o índice de Rand ajustado, resume essa concordância descontando o que se acertaria por sorte. Ele vale **um** para classificações idênticas e **zero** para concordância de puro acaso.

[Bloco 'O teste do sorteio'.]

O nosso ARI é **0,39**. É muito ou pouco? Para responder, fizemos um teste: embaralhamos os rótulos da tabela ao acaso **duas mil vezes** e calculamos o ARI de cada sorteio. O maior valor obtido foi **0,016**. O nosso é 0,39. A concordância é **real**, não sorte, com p menor que 0,001.

Mas 0,39 também está longe de um. A concordância é real, porém **parcial**. Os próximos slides mostram onde ela acontece e onde não."

### 27. Comparando cada grupo da tabela contra os clusters ⏱ 1:45

"Este cruzamento mostra onde está a concordância.

[Explique a leitura.] Cada linha é um grupo da TACO, e cada coluna é um cluster. O número em cada célula diz quantos alimentos daquele grupo caíram naquele cluster. A cor é a porcentagem do grupo: quanto mais escura, maior a fatia. Uma linha com uma única célula escura quer dizer que o grupo ficou quase inteiro num cluster só.

[Linhas concentradas.] Há linhas concentradas. Frutas e verduras vão para o cluster um. Carnes, pescados e ovos, para o dois. Gorduras, para o cinco.

[Linhas espalhadas.] E há linhas espalhadas. Cereais, leite, alimentos preparados e produtos açucarados se dividem entre quatro ou cinco clusters. É ali que as duas lógicas brigam."

### 28. Onde coincide ⏱ 1:30

"A tabela resume o cruzamento grupo a grupo.

[Explique as colunas.] Para cada grupo da TACO: quantos alimentos ele tem, qual é o cluster onde cai a maioria, que porcentagem cai nesse cluster e por quantos clusters o grupo se espalha.

[Primeiro item.] A coincidência acontece nas **grandes famílias de origem**: 97% das frutas, 98% dos pescados, 95% das carnes e 100% das gorduras caem num único cluster.

[Segundo item.] **Mas** reparem: pela composição, fruta e verdura são o **mesmo** cluster, e carne e peixe também. Os dados não enxergam essas fronteiras da TACO. Para a composição, uma maçã e uma abobrinha são parecidas, e um filé de frango e um filé de peixe também.

[Aponte para as linhas de Cereais, Preparados e Leite.] No outro extremo, em cereais, preparados e leite, só pouco mais da metade de cada grupo cai no mesmo cluster. Nos açucarados, apenas 35%."

### 29. Onde diverge ⏱ 2:30

"E onde diverge? A tabela traz exemplos de alimentos que saíram do cluster da maioria do seu grupo.

[Explique as colunas.] 'Maioria do grupo' é o cluster para onde foi a maior parte daquele grupo da TACO. 'Caiu em' é para onde foi este alimento. E a última coluna traz o número que explica a troca. A legenda dos clusters está embaixo.

Os exemplos se dividem em três mecanismos.

[Bloco 'Teor de água'.]

Primeiro: a **água**. Cozinhar enche o alimento de água e dilui os nutrientes; secar faz o contrário. O arroz cozido, com 69 gramas de água, e o feijão-fradinho cozido, com 80, vão para o cluster dos vegetais, embora sejam cereal e leguminosa. A água de coco, com 94 gramas de água, também, embora seja bebida. No sentido oposto, o leite desnatado em pó, com só 3 gramas de água, vai para os grãos secos. E o parmesão, um queijo concentrado, com 36 gramas de proteína, vai para a proteína animal, junto das carnes.

[Bloco 'Refino'.]

Segundo: o **refino**. Tirar a casca e a fibra muda o alimento de cluster. A aveia, com 9 gramas de fibra, vai para os grãos secos. O amido de milho, que é praticamente só carboidrato, 87 gramas, vai para o cluster das gorduras e açúcares, junto com o açúcar refinado.

[Bloco 'Mistura'.]

Terceiro: a **mistura de ingredientes**. Uma receita fica parecida com o seu ingrediente principal. A coxinha, que na TACO está em 'Carnes', é na verdade massa com sal, e vai para as preparações. O pão de queijo, que curiosamente a TACO coloca em 'Verduras', também vai para as preparações. E a salada de legumes, que é um 'alimento preparado', é quase só legume, e vai para os vegetais.

[Volte ao exemplo do começo.]

E isso responde à pergunta do começo. O arroz cozido se parece mais com a aveia ou com a batata? Medindo a distância nos doze nutrientes, o arroz está a **2,2** da batata e a **6,5** da aveia: quase três vezes mais perto da batata. E de fato arroz e batata cozidos caem no **mesmo** cluster, o dos vegetais, enquanto a aveia vai para os grãos secos. Para a TACO, arroz e aveia são 'Cereais'. Para os dados, o que pesa é a **água do cozimento**.

A chave de leitura: a TACO classifica **o que o alimento é**. O agrupamento classifica **do que ele é feito, por cem gramas**."

> Nota: as distâncias 2,2 e 6,5 são para "Arroz, tipo 1, cozido" (o do slide Dados), calculadas à parte (cálculo meu, sobre `X_final.npy`). O arroz da tabela é o tipo 2 (1,9 da batata, 6,0 da aveia). Os dois arrozes cozidos e a batata inglesa cozida estão no cluster 1; a aveia, no 4.

---

## Seção 8 — Conclusões

### [Índice] + Divisor "Conclusões" ⏱ 0:05

"Para fechar."

### 30. Conclusões em cinco frases ⏱ 1:45

"As conclusões cabem em cinco frases.

Um, **variáveis**: energia, água e cinzas repetem informação de outras colunas. Por isso comparamos os alimentos por doze nutrientes.

Dois, **escala**: sem logaritmo, 1% dos alimentos, os mais extremos, responderia por quase um quarto da variação e dominaria a análise.

Três, **método**: Ward, ajustado pelo k-médias, foi o que gerou clusters de tamanhos razoáveis.

Quatro, **quantos**: os critérios concordam em **cinco clusters**, que são fatias de um contínuo, não caixas fechadas.

Cinco, **TACO**: a concordância é **real, mas parcial**, com ARI de 0,39. Ela coincide nas grandes famílias de origem e diverge onde há refino, cozimento ou mistura.

[Bloco 'Em uma linha'.]

Em uma linha: a TACO diz **o que o alimento é**; a composição diz **do que ele é feito**. As duas só concordam para alimentos in natura."

> Nota: o item 3 do slide diz "foi o **único** que gerou". A ligação completa (maior cluster com 50%) não é um desastre; a fala usa "foi o que gerou" para não abrir flanco.

### 31. Lições para qualquer análise de agrupamento ⏱ 1:30

"E algumas lições que valem para qualquer análise de agrupamento.

[Bloco 'Antes de agrupar'.]

Antes de agrupar: procure colunas que são **calculadas** a partir de outras, como somas e fórmulas. Pergunte se um zero é falta de dado ou se é **informação**. E veja se poucos pontos extremos estão dominando a análise.

[Bloco 'Ao escolher e validar'.]

Ao escolher e validar: nenhuma nota isolada decide. Aqui, a melhor cofenética e a melhor silhueta apontariam para resultados ruins. Escolha o número de grupos onde **vários critérios concordam** e os grupos fazem sentido. E, ao comparar com uma classificação externa, teste contra o acaso e **explique** as divergências.

[Bloco 'Próximo passo'.]

Como próximos passos: refazer a análise em **matéria seca**, ou seja, com os nutrientes calculados sem a água, para separar o efeito do cozimento. E testar o k-medoides com a distância de Manhattan, que é menos sensível a valores extremos.

Muito obrigado. Fico à disposição para perguntas."

### 32. Referências

[Não se fala. Deixe na tela durante as perguntas, ou volte para o slide de conclusões.]

---

## Perguntas prováveis e respostas

**1. Por que Ward, se a ligação média tem cofenética maior?**
"Porque a cofenética mede se a árvore inteira preserva as distâncias, e não se o corte gera uma boa divisão. A ligação média, cortada em cinco, põe 90% dos alimentos num cluster só. Ward tem o maior R², 0,59, e clusters equilibrados."

**2. Por que correlação de Spearman e não de Pearson?**
"Porque os nutrientes têm valores muito extremos, e o Pearson se deixa levar por poucos alimentos. O Spearman usa a posição de cada alimento no ranking, então um caldo em tablete vira só 'o primeiro colocado', sem peso desproporcional. Ele também capta relações que sobem juntas sem ser em linha reta."

**3. As cinzas são dominadas pelo sal?**
"Nos alimentos salgados, sim. No conjunto todo, a cinza acompanha vários minerais: a correlação é 0,72 com fósforo, 0,65 com sódio e 0,61 com magnésio. O motivo principal para tirá-la é outro: água, proteína, gordura, carboidrato e cinzas somam cem gramas, então ela está quase determinada pelas outras colunas. Existe um Pearson de 0,96 entre cinzas e sódio, mas ele é puxado por seis alimentos muito salgados; sem eles, cai para 0,62."

**4. A silhueta de 0,33 não é baixa demais? Os grupos existem mesmo?**
"É baixa, e a gente assume isso. Ela indica estrutura fraca: os alimentos formam um contínuo, e os clusters são fatias desse contínuo. Mas os clusters são estáveis, com concordância acima de 0,87 em duzentas reamostragens, e interpretáveis. São uma segmentação útil, não 'espécies' naturais de alimentos."

**5. Por que não usar quinze clusters, o mesmo número da TACO?**
"Testamos. Com quinze clusters, o ARI com a TACO cai para 0,34, pior do que com cinco. O máximo é 0,42, com sete. A divergência não é falta de detalhe; as duas classificações seguem lógicas diferentes."

**6. Por que log de um mais x, e não só log?**
"Porque muitos alimentos têm zero, e log de zero não existe. O 'mais um' faz o zero continuar zero, e o zero aqui é informação."

**7. O ARI de 0,39 é bom ou ruim?**
"Contra o acaso, é muito alto: em duas mil permutações, o máximo foi 0,016. Contra a concordância perfeita, que seria um, está longe. Por isso a conclusão é 'real, mas parcial'."

**8. Os fatores de Atwater vieram de uma regressão?**
"Não. Foram medidos em laboratório no fim do século dezenove: queimando cada nutriente, medindo o calor e descontando o que o corpo não aproveita. A nossa regressão só confirma que a TACO usou esses fatores: R² de 0,997, com pesos de 4,3, 8,8 e 3,9."

**9. Por que tirar a água, se ela explica tanta coisa?**
"Ela sai da distância porque é determinada pelas outras: água é cem menos o resto. Mas continua na descrição dos clusters. E testamos recolocar a água: o ARI com a TACO fica em 0,38, praticamente igual."

**10. As conclusões dependem das escolhas que vocês fizeram?**
"Testamos mudar uma decisão de cada vez: outro método, outras variáveis, recolocar a água, usar só macronutrientes. Em todas as alternativas razoáveis, o ARI com a TACO ficou entre 0,36 e 0,39. A única exceção é tirar o logaritmo: o ARI cai para 0,20 e aparece um cluster com três alimentos."

**11. E os alimentos com 'traço' que viraram zero?**
"É uma limitação que reconhecemos. Traço é uma quantidade pequena demais para medir, então zero é uma boa aproximação. O caso mais delicado são os óleos e azeites, que a TACO não analisou para minerais e que entram como 'sem minerais'."

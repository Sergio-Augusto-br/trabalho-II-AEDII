# Trabalho Prático II — AED II

## 1. Identificação

- Instituição: Universidade Federal do Amazonas — UFAM.
- Unidade: Instituto de Ciências Exatas e Tecnologia — ICET.
- Curso: Engenharia de Software.
- Disciplina: Algoritmos e Estruturas de Dados II.
- Tema: Planejamento de Caminhos para Robôs Móveis com Grafos e PRM Simplificado.
- Versão da especificação: 1.0.

## 2. Objetivo

Desenvolver um simulador de planejamento de caminhos em um ambiente bidimensional contendo obstáculos, utilizando grafos, PRM simplificado e algoritmos de busca.

O sistema deverá permitir a comparação entre BFS, DFS e Dijkstra, considerando a conectividade do grafo, a quantidade de vértices visitados, a distância percorrida e o desempenho computacional.

## 3. Tecnologias aprovadas

| Componente | Tecnologia |
|---|---|
| Linguagem | Python 3 |
| Interface | Terminal (CLI) |
| Visualização | Matplotlib |
| Ambiente | Plano cartesiano 100 × 100 |
| Obstáculos | Retângulos aleatórios |
| Planejamento | PRM simplificado |
| Grafo | Não direcionado e ponderado |
| Representação | Lista de adjacência |
| Buscas | BFS, DFS e Dijkstra |
| Reprodutibilidade | Seed configurável |
| Exportação | PNG, CSV e JSON |
| Testes | unittest |
| Automatização | Execução em lote |

## 4. Configuração inicial proposta

| Parâmetro | Valor padrão |
|---|---|
| Largura | 100 |
| Altura | 100 |
| Seed | 101 |
| Obstáculos | 10 |
| Dimensão mínima dos obstáculos | 8 |
| Dimensão máxima dos obstáculos | 20 |
| Posição inicial S | (5, 5) |
| Posição objetivo G | (95, 95) |
| Amostras N | 100 |
| Vizinhos K | 5 |

A seed definitiva deverá corresponder à seed atribuída ao grupo pelo professor.

As posições S e G, a seed, N e K deverão ser configuráveis.

## 5. Arquitetura

Fluxo principal:

1. Receber a configuração do usuário.
2. Gerar os obstáculos.
3. Validar o ambiente.
4. Gerar as amostras do PRM.
5. Identificar os K vizinhos mais próximos.
6. Verificar colisões.
7. Construir o grafo.
8. Executar os algoritmos selecionados.
9. Reconstruir os caminhos.
10. Calcular as métricas.
11. Visualizar os resultados.
12. Exportar os resultados quando solicitado.

## 6. Organização do projeto

    trabalho-pratico-II/
    ├── src/
    │   ├── __init__.py
    │   ├── configuracao.py
    │   ├── mapa.py
    │   ├── geometria.py
    │   ├── grafo.py
    │   ├── prm.py
    │   ├── fronteiras.py
    │   ├── buscas.py
    │   ├── metricas.py
    │   ├── visualizacao.py
    │   ├── exportacao.py
    │   └── experimentos.py
    ├── tests/
    │   ├── __init__.py
    │   ├── test_configuracao.py
    │   ├── test_mapa.py
    │   ├── test_geometria.py
    │   ├── test_grafo.py
    │   ├── test_prm.py
    │   ├── test_fronteiras.py
    │   ├── test_buscas.py
    │   ├── test_metricas.py
    │   ├── test_exportacao.py
    │   └── test_integracao.py
    ├── resultados/
    ├── docs/
    ├── main.py
    ├── requirements.txt
    ├── .gitignore
    ├── README.md
    ├── PROJETO.md
    ├── AGENTS.md
    └── ROADMAP.md

## 7. Requisitos funcionais

### 7.1. Ambiente

- RF01 — Gerar automaticamente um ambiente 100 × 100.
- RF02 — Gerar obstáculos retangulares aleatórios.
- RF03 — Permitir configurar a seed.
- RF04 — Permitir configurar S e G.
- RF05 — Validar as posições inicial e objetivo.
- RF06 — Verificar a existência física de um caminho.
- RF07 — Descartar mapas fisicamente inválidos.

### 7.2. PRM e grafo

- RF08 — Gerar N amostras em regiões livres.
- RF09 — Incluir S e G no grafo.
- RF10 — Permitir configurar N.
- RF11 — Permitir configurar K.
- RF12 — Identificar os K vizinhos mais próximos.
- RF13 — Verificar colisões entre segmentos e obstáculos.
- RF14 — Criar somente arestas livres de colisão.
- RF15 — Calcular pesos utilizando a distância euclidiana.
- RF16 — Armazenar o grafo em uma lista de adjacência.

### 7.3. Algoritmos de busca

- RF17 — Implementar BFS.
- RF18 — Implementar DFS.
- RF19 — Implementar Dijkstra.
- RF20 — Compartilhar o mesmo grafo entre os algoritmos.
- RF21 — Registrar a ordem de visita.
- RF22 — Registrar a quantidade de vértices visitados.
- RF23 — Reconstruir caminhos por predecessores.
- RF24 — Calcular a quantidade de vértices e arestas do caminho.
- RF25 — Calcular a distância total.
- RF26 — Informar quando não houver caminho.

### 7.4. Visualização

- RF27 — Visualizar ambiente e obstáculos.
- RF28 — Visualizar S e G.
- RF29 — Visualizar os vértices do PRM.
- RF30 — Visualizar as arestas.
- RF31 — Destacar os vértices explorados.
- RF32 — Destacar os caminhos encontrados.
- RF33 — Comparar visualmente BFS, DFS e Dijkstra.
- RF34 — Visualizar separadamente mapa, PRM e buscas.

### 7.5. Métricas e experimentos

- RF35 — Registrar a quantidade de vértices.
- RF36 — Registrar a quantidade de arestas.
- RF37 — Calcular o grau médio.
- RF38 — Medir o tempo de construção do grafo.
- RF39 — Medir o tempo de execução das buscas.
- RF40 — Suportar experimentos com N = 50, 100, 200 e 500.
- RF41 — Automatizar experimentos.
- RF42 — Consolidar resultados em tabelas.
- RF43 — Gerar gráficos estatísticos.

A implementação desses mecanismos não autoriza a execução antecipada dos experimentos oficiais.

### 7.6. Interface e exportação

- RF44 — Configurar o sistema pelo terminal.
- RF45 — Selecionar algoritmos individualmente.
- RF46 — Executar todos os algoritmos sobre o mesmo grafo.
- RF47 — Exportar visualizações em PNG.
- RF48 — Exportar métricas em CSV.
- RF49 — Exportar configurações, mapas e grafos em JSON.
- RF50 — Organizar automaticamente os arquivos produzidos.

## 8. Requisitos não funcionais

- RNF01 — Utilizar Python 3.
- RNF02 — Utilizar Matplotlib.
- RNF03 — Garantir reprodutibilidade da geração.
- RNF04 — Garantir ausência de colisões nas arestas.
- RNF05 — Garantir reciprocidade das arestas.
- RNF06 — Preservar o grafo durante as buscas.
- RNF07 — Manter arquitetura modular.
- RNF08 — Utilizar nomes descritivos.
- RNF09 — Utilizar unittest.
- RNF10 — Validar entradas do usuário.
- RNF11 — Separar medição de busca e renderização.
- RNF12 — Apresentar mensagens claras no terminal.
- RNF13 — Documentar instalação e execução.
- RNF14 — Implementar as estruturas e algoritmos principais sem bibliotecas prontas.
- RNF15 — Garantir condições experimentais equivalentes.

## 9. Regras de negócio

- RN01 — Os vértices devem estar dentro do ambiente.
- RN02 — Os vértices não podem ocupar obstáculos.
- RN03 — As arestas não podem atravessar obstáculos.
- RN04 — Não permitir laços ou arestas duplicadas.
- RN05 — Os pesos devem corresponder à distância euclidiana.
- RN06 — S e G devem integrar o grafo.
- RN07 — Mapas fisicamente inválidos devem ser descartados.
- RN08 — Grafos desconectados devem ser preservados para análise.
- RN09 — Os algoritmos devem utilizar o mesmo grafo em cada comparação.
- RN10 — Cada busca deve possuir seu próprio estado de exploração.
- RN11 — Alterar o algoritmo não deve reconstruir o grafo.
- RN12 — Alterar N ou K deve invalidar o PRM anterior.
- RN13 — A ausência de caminho é um resultado experimental válido.

## 10. Contratos técnicos propostos

### 10.1. Mapa

Deverá armazenar dimensões, obstáculos, origem, destino e seed.

Cada obstáculo deverá possuir:

- x;
- y;
- largura;
- altura.

A validação física poderá utilizar uma grade auxiliar, independentemente do PRM. A resolução e o método de validação deverão ser documentados.

A validação por grade é uma aproximação: não deverá ser apresentada como prova exata de inexistência de caminhos contínuos.

Na Etapa 03, `Mapa` armazena largura, altura, seed, S, G e uma tupla de obstáculos, sem dados do PRM. `gerar_obstaculos` usa uma instância local de `random.Random`, sorteia largura e altura no intervalo configurado e depois x e y para manter o retângulo completamente dentro de 100 × 100. Rejeita retângulos que ocupem S ou G; a sobreposição entre obstáculos é permitida. O limite inicial é de 1.000 tentativas por obstáculo.

`validar_mapa` verifica estrutura, dimensões, limites, posições livres e consistência com a configuração quando fornecida. A conectividade física é avaliada separadamente por `existe_caminho_fisico`, sem usar o PRM.

A grade auxiliar usa resolução padrão de 1 unidade, parametrizável, e quatro vizinhos. Seus pontos são cruzamentos `(x_i, y_j)` de linhas cartesianas, incluindo os limites do ambiente; uma última faixa menor é acrescentada quando a resolução não divide 100. Cada posição é testada por `ponto_livre`, e cada deslocamento por `segmento_livre`. S e G são ligados aos cantos próximos da célula que os contém por segmentos livres; também é aceita conexão direta livre entre S e G. A busca de conectividade usa uma fila FIFO e não fornece caminhos para as buscas oficiais.

`gerar_mapa` reutiliza o mesmo `Random` em até 100 candidatos, descartando mapas inválidos. Os parâmetros originais não são alterados. Esgotados os limites de tentativas, ocorre falha controlada. A grade possui limite de 1.000.000 de posições para evitar consumo excessivo de memória. A resposta negativa da grade pode ser um falso negativo em corredores estreitos; não prova inexistência de caminho no espaço contínuo. Alterações em N ou K não mudam o mapa gerado.

### 10.2. Grafo

`src/grafo.py` implementa `Grafo` sem bibliotecas de grafos. `Vertice(identificador: str, ponto: Ponto)` e `Aresta(origem: str, destino: str, peso: float)` são dataclasses imutáveis. IDs são strings não vazias e sem espaços externos; `S`, `G` e `V1` são usados pelo PRM, mas o grafo não impõe esses papéis. O índice `dict[Ponto, str]` impede coordenadas coincidentes sem procurar linearmente nos vértices.

O estado interno contém `dict[str, Vertice]`, uma lista de adjacência `dict[str, dict[str, float]]` e um contador de arestas não direcionadas. `adicionar_aresta` exige extremos existentes, calcula o peso por `distancia_euclidiana`, exige resultado finito e positivo, e grava o mesmo valor nos dois sentidos. Laços são rejeitados. Duplicações na mesma ordem ou na inversa retornam `False` sem alterar peso nem contagem; uma inserção nova retorna `True`. O grafo vazio, vértices isolados e componentes desconexos são válidos. `grau_medio` retorna `2E/V`, ou `0.0` se não houver vértices.

Operações públicas: `adicionar_vertice(id, ponto) -> Vertice`, `obter_vertice(id) -> Vertice`, `possui_vertice(id) -> bool`, `listar_vertices() -> tuple[Vertice, ...]`, `quantidade_vertices() -> int`, `adicionar_aresta(origem, destino) -> bool`, `possui_aresta(origem, destino) -> bool`, `obter_peso(origem, destino) -> float`, `obter_vizinhos(id) -> Mapping[str, float]`, `listar_arestas() -> tuple[Aresta, ...]`, `quantidade_arestas() -> int`, `grau(id) -> int`, `grau_medio() -> float` e `validar_integridade() -> None`. Consultas individuais de itens ausentes lançam `KeyError`; `possui_aresta` devolve `False` se a origem não existir. `validar_integridade` lança `ValueError` ao encontrar inconsistência.

As tuplas de listagem e as dataclasses impedem alterações acidentais. Os vizinhos são expostos por uma visão viva somente leitura, sem copiar toda a lista; quem precisar de um retrato pode converter `items()` para tupla. Vértices e vizinhos preservam a ordem de inserção dos dicionários Python. A listagem de arestas percorre primeiro a ordem dos vértices e depois a dos vizinhos, emitindo cada aresta só no vértice inserido antes. Um exemplo é `S -> G: 5.0` e `G -> S: 5.0`, com `quantidade_arestas() == 1`.

| Operação | Tempo médio ou amortizado | Pior caso relevante | Espaço adicional |
| --- | --- | --- | --- |
| Inserir vértice e consultar vértice | `O(1)` | `O(V)` por hash/realocação | `O(1)` amortizado |
| Inserir aresta, consultar peso ou existência | `O(1)` | `O(V + E)` por colisões de hash/realocação | `O(1)` amortizado |
| Obter visão de vizinhos; percorrê-la | `O(1)`; `O(d)` | `O(V)` por hash; `O(d)` | `O(1)` |
| Listar vértices | `O(V)` | `O(V)` | `O(V)` |
| Listar arestas | `O(V + E)` | até `O(V² + EV)` com hashes patológicos | `O(V + E)` |
| Contar vértices/arestas, grau e grau médio | `O(1)` | `O(V)` apenas para busca por ID com hash patológico | `O(1)` |
| Validar integridade | `O(V + E)` | até `O(V² + EV)` com hashes patológicos | `O(1)` além de temporários |
| Armazenamento da lista de adjacência | — | — | `O(V + E)` |

`d` é o grau do vértice consultado. A listagem de arestas constrói um mapa temporário de posições e uma tupla de saída. A auditoria percorre vértices e as duas entradas de cada aresta, verifica índice de coordenadas, extremos, laços, reciprocidade, igualdade e validade euclidiana dos pesos e a identidade `soma dos graus = 2E`; ela deve ser solicitada após construir o grafo, não após cada inserção. O custo de operações aritméticas sobre números de tamanho arbitrário não está incluído na tabela.

Exemplo mínimo:

```python
from src.geometria import Ponto
from src.grafo import Grafo

grafo = Grafo()
grafo.adicionar_vertice("S", Ponto(0, 0))
grafo.adicionar_vertice("G", Ponto(3, 4))
grafo.adicionar_aresta("S", "G")
assert grafo.obter_peso("G", "S") == 5.0
assert grafo.quantidade_arestas() == 1
grafo.validar_integridade()
```

Limitações: `Grafo` não verifica limites espaciais nem colisão com obstáculos; essas verificações pertencem ao PRM. Distâncias são representadas em `float`; conexões cuja distância calculada seja zero ou não finita são rejeitadas. A visão de vizinhos reflete inserções posteriores, portanto deve ser congelada pelo consumidor que precise de um estado fixo.

### 10.3. PRM

`src/prm.py` implementa o PRM simplificado como transformação de um `Mapa` já gerado em um `Grafo`; nenhuma busca de caminho é executada. A validade estrutural e a coerência do mapa com a configuração são verificadas por `validar_mapa`. A verificação física por grade pertence à geração do mapa e não é repetida pelo PRM.

Operações públicas:

- `gerar_amostras(mapa: Mapa, n: int, gerador: Random, limite_tentativas: int | None = None) -> tuple[Ponto, ...]`
- `identificar_vizinhos_mais_proximos(grafo: Grafo, identificador: str, k: int) -> tuple[str, ...]`
- `construir_arestas(grafo: Grafo, mapa: Mapa, k: int) -> int` (quantidade de arestas novas)
- `validar_prm(grafo: Grafo, mapa: Mapa, configuracao: Configuracao) -> None`
- `construir_prm(mapa: Mapa, configuracao: Configuracao, limite_tentativas: int | None = None) -> Grafo`

O gerador do PRM é `Random(f"AEDII-PRM-v1:{configuracao.seed}")`, separado do gerador do mapa e do estado global de `random`. A string fixa dispensa `hash()` e não contém N ou K. Para o mesmo mapa e seed, mudar K conserva as amostras; aumentar N conserva como prefixo as amostras já aceitas, desde que ambas as gerações completem. `gerar_amostras` sorteia x e y uniformemente nos limites, constrói `Ponto`, aplica `ponto_livre` e rejeita coincidências com S, G e amostras anteriores por meio de um conjunto. O limite padrão é de `1000 × N` pares sorteados; o esgotamento gera `RuntimeError` explicativo. Não há retorno parcial nem regeneração automática do mapa.

A ordem de inserção é `S, V1, ..., VN, G`, resultando em `N + 2` vértices. Para cada vértice, todas as distâncias euclidianas até os outros são calculadas e ordenadas; empates são desfeitos pela ordem de inserção. Os primeiros K são escolhidos **antes** de verificar colisão. Cada par não direcionado é testado uma vez com `segmento_livre`, que rejeita cruzamento, tangência e toque de obstáculos retangulares. Um conjunto auxiliar registra os pares já processados, inclusive os rejeitados, mas nunca é usado para determinar ordem de processamento. Candidatos rejeitados não são substituídos por outros mais distantes. Uma seleção de apenas um extremo basta para tentar a aresta; assim, o grau final pode superar K. As arestas livres são inseridas somente pelos métodos públicos de `Grafo`, que garantem reciprocidade, peso euclidiano e contagem única.

`validar_prm` é a auditoria espacial separada: reutiliza `validar_mapa` e `Grafo.validar_integridade`, exige `N + 2` vértices com IDs e ordem esperados, confere S e G com o mapa, aplica `ponto_livre` a todos os vértices e `segmento_livre` a cada aresta listada uma vez. A auditoria estrutural do grafo já verifica unicidade de coordenadas, pesos e reciprocidade. A construção chama essa auditoria uma vez no fim, sem exigir conexão entre S e G. Grafos desconectados e vértices isolados são resultados válidos; o PRM não altera N, K, seed, mapa ou amostras para forçar conectividade.

Pseudocódigo da implementação:

```text
construir_prm(mapa, configuração):
    validar_mapa(mapa, configuração)
    gerador ← Random("AEDII-PRM-v1:" + seed)
    amostras ← gerar_amostras(mapa, N, gerador, orçamento)
    grafo ← Grafo()
    inserir S, V1, ..., VN, G nessa ordem
    processados ← conjunto vazio
    para cada vértice na ordem de inserção:
        candidatos ← ordenar os demais por (distância euclidiana, ordem)
        para cada um dos primeiros K candidatos:
            par ← extremos em ordem de inserção
            se par já foi processado: continuar
            marcar par como processado
            se segmento_livre(par): grafo.adicionar_aresta(par)
    validar_prm(grafo, mapa, configuração)
    retornar grafo, mesmo que desconectado
```

Sejam `N` amostras, `V = N + 2` vértices, `K` candidatos por vértice, `M` obstáculos, `T` tentativas de amostragem e `E` arestas aceitas. Os custos médios abaixo assumem acesso usual `O(1)` a dicionários e conjuntos; hashes patológicos podem ampliar esses custos.

| Operação | Tempo | Espaço auxiliar máximo |
| --- | --- | --- |
| Validar mapa antes da construção | `O(M)` | `O(1)` |
| Amostrar N pontos em até T tentativas | `O(T(M + 1))` | `O(N)` |
| Calcular distâncias e ordenar candidatos de um vértice | `O(V log V)` | `O(V)` |
| Selecionar vizinhos de todos os vértices | `O(V² log V)` | `O(V)` por seleção |
| Testar pares candidatos e inserir arestas livres | `O(VK(M + 1))` | `O(VK)` para pares processados |
| Auditar o PRM completo | `O((V + E)(M + 1))` | `O(V + E)` para listagens |
| Armazenar o grafo | — | `O(V + E)` |

O espaço de pico, incluindo grafo, candidatos e conjunto de pares, é `O(V + E + VK)`. Não há matriz de distâncias. `segmento_livre` valida os extremos e percorre até M obstáculos; `construir_arestas` também executa a seleção completa de vizinhos. A complexidade total de `construir_prm`, incluindo a auditoria final, é `O(T(M+1) + V² log V + VK(M+1) + (V+E)(M+1))` em média.

Exemplo de desenvolvimento reduzido:

```python
from src.configuracao import Configuracao
from src.mapa import gerar_mapa
from src.prm import construir_prm, validar_prm

configuracao = Configuracao(seed=7, quantidade_obstaculos=0, n=3, k=2)
mapa = gerar_mapa(configuracao)
grafo = construir_prm(mapa, configuracao)
assert grafo.quantidade_vertices() == 5
validar_prm(grafo, mapa, configuracao)
```

Referências consultadas: o [PDF do trabalho](docs/Trabalho_Prático_II___AED_II.pdf), o [código](https://github.com/AtsushiSakai/PythonRobotics/blob/master/PathPlanning/ProbabilisticRoadMap/probabilistic_road_map.py) e a [documentação](https://atsushisakai.github.io/PythonRobotics/modules/5_path_planning/prm_planner/prm_planner.html) do PythonRobotics, e o [artigo de Kavraki et al. (1996)](https://web.ics.purdue.edu/~rvoyles/Classes/ROSprogramming/Kavraki_Latombe.PRM_PathPlanning.TRA96.pdf) sobre roadmaps probabilísticos. O endereço DOI da editora exigia JavaScript, mas o texto integral do artigo foi consultado no PDF vinculado. PythonRobotics usa KDTree, obstáculos pontuais com raio de robô, limite máximo de comprimento, procura vizinhos até obter K conexões livres e executa Dijkstra; este projeto usa força bruta, retângulos e colisão analítica, fixa os K candidatos antes das colisões, não limita comprimento e devolve o grafo sem busca. Essas escolhas seguem o contrato acadêmico e não copiam a implementação externa.

Limitações: a amostragem uniforme pode esgotar o orçamento em espaço livre pequeno ou representar mal passagens estreitas; um mapa fisicamente válido pode gerar um PRM desconectado. A busca por vizinhos usa ordenação completa e, portanto, custo `O(V² log V)` para todos os vértices. Distâncias e pesos seguem a precisão de `float`.

### 10.4. Buscas

`src/fronteiras.py` implementa `FronteiraFIFO[T]` com `deque`, `FronteiraLIFO[T]` com lista Python e `FronteiraPrioridade` com `heapq`. Todas oferecem `adicionar`, `remover` e `esta_vazia`; a remoção em fronteira vazia lança `IndexError`. A prioridade recebe `(identificador: str, custo: float)`, exige custo finito não negativo e retorna `(custo, identificador)`. Um contador crescente desempata custos iguais pela ordem de inserção, sem depender da ordem alfabética dos IDs.

`src/buscas.py` oferece `busca_em_largura(grafo: Grafo, origem: str, destino: str) -> ResultadoBusca`, `busca_em_profundidade(...) -> ResultadoBusca` e `dijkstra(...) -> ResultadoBusca`. As três funções consultam apenas métodos públicos do mesmo `Grafo`, não alteram seus vértices, arestas ou pesos e mantêm estado de exploração local. IDs ausentes lançam `KeyError` claro; conectividade não é exigida.

`ResultadoBusca` é uma dataclass imutável com `algoritmo: str`, `origem: str`, `destino: str`, `sucesso: bool`, `ordem_visitados: tuple[str, ...]`, `quantidade_visitados: int`, `caminho: tuple[str, ...]`, `quantidade_vertices_caminho: int`, `quantidade_arestas_caminho: int` e `distancia_total: float | None`. Um vértice é visitado quando é removido da fronteira e processado pela primeira vez. A origem integra a contagem; o destino também, quando alcançado. Entradas repetidas da pilha e obsoletas do heap não aumentam a contagem. Na ausência de solução, `sucesso=False`, caminho vazio, quantidades de caminho zero e `distancia_total=None`. Se origem e destino forem o mesmo vértice, há um visitado, caminho unitário e distância `0.0`. Tempo de execução pertence à Etapa 07 e não integra esta dataclass.

BFS usa FIFO e marca descobertos ao enfileirar; os vizinhos são lidos na ordem de inserção de `Grafo.obter_vizinhos`. Ela minimiza o número de arestas, sem priorizar peso. DFS usa pilha e empilha os vizinhos em ordem inversa, de modo que o primeiro listado seja processado antes; fixa o predecessor na primeira remoção processada e ignora cópias pendentes. Dijkstra mantém a menor distância conhecida, relaxa cada conexão com os pesos armazenados, atualiza o predecessor apenas em melhoria estrita e ignora entradas cujo custo já foi superado. Em empate, o primeiro predecessor permanece; o heap desempata pela ordem de inserção. Não são recalculadas distâncias geométricas durante as buscas.

A reconstrução é compartilhada: segue predecessores do destino até a origem, detecta lacunas ou ciclos e inverte a sequência. Depois, cada par consecutivo é conferido no grafo e seus pesos são somados. Essa validação não altera o grafo.

Pseudocódigo resumido:

```text
BFS: enfileirar origem; descobrir origem
     enquanto fila não vazia:
         remover vértice; registrar visita; se destino, reconstruir
         enfileirar vizinhos ainda não descobertos e registrar predecessores

DFS: empilhar (origem, sem predecessor)
     enquanto pilha não vazia:
         remover par; ignorar vértice já processado
         registrar visita e predecessor; se destino, reconstruir
         empilhar vizinhos não processados em ordem inversa

Dijkstra: melhor[origem] = 0; inserir origem no heap com custo 0
          enquanto heap não vazio:
              remover menor custo; ignorar entrada obsoleta/finalizada
              registrar visita; se destino, reconstruir
              para cada vizinho: relaxar se o custo novo for menor
```

Exemplo geométrico de desenvolvimento: `S=(0,0)`, `A=(0,10)`, `B=(3,0)`, `C=(7,0)`, `G=(10,0)`, com arestas inseridas na ordem `S–B`, `S–A`, `B–C`, `C–G`, `A–G`. BFS encontra `S–A–G` com duas arestas e distância `10 + √200 ≈ 24,14`; DFS explora `S–B–C–G` com três arestas e distância `10`; Dijkstra também escolhe `S–B–C–G` por seu menor custo. Esses valores são verificações unitárias de um grafo controlado, não resultados experimentais.

```python
from src.buscas import busca_em_largura, busca_em_profundidade, dijkstra
from src.geometria import Ponto
from src.grafo import Grafo

grafo = Grafo()
for identificador, ponto in (
    ("S", Ponto(0, 0)), ("A", Ponto(0, 10)),
    ("B", Ponto(3, 0)), ("C", Ponto(7, 0)),
    ("G", Ponto(10, 0)),
):
    grafo.adicionar_vertice(identificador, ponto)
for origem, destino in (
    ("S", "B"), ("S", "A"), ("B", "C"),
    ("C", "G"), ("A", "G"),
):
    grafo.adicionar_aresta(origem, destino)

for busca in (busca_em_largura, busca_em_profundidade, dijkstra):
    resultado = busca(grafo, "S", "G")
    print(resultado.algoritmo, resultado.caminho, resultado.distancia_total)
```

| Busca | Tempo médio | Espaço auxiliar | Motivo |
| --- | --- | --- | --- |
| BFS | `O(V + E)` | `O(V)` | Cada vértice é enfileirado uma vez; cada lista de vizinhos é percorrida uma vez. |
| DFS | `O(V + E)` | `O(V + E)` | Cada vértice é processado uma vez; entradas pendentes repetidas podem ocupar a pilha. |
| Dijkstra | `O((V + E) log V)` | `O(V + E)` | Heap binário pode conter entradas obsoletas; cada melhoria insere nova entrada. |

O registro da ordem de visita custa até `O(V)`; reconstrução e soma dos pesos custam `O(L)` tempo para um caminho de L vértices, com `O(L)` espaço para a sequência reconstruída. Esses custos estão contidos nos limites da tabela. O heap pode alcançar `O(E)` entradas, e `log E = O(log V)` no grafo simples. Os custos não incluem amostragem nem construção do PRM.

Referências efetivamente consultadas: [notas CS50 sobre busca](https://cs50.harvard.edu/ai/notes/0/) e seu [exemplo `maze.py`](https://cdn.cs50.net/ai/2020/spring/lectures/0/src0/maze.py) para pilha, fila, exploração e predecessores; [documentação oficial de `heapq`](https://docs.python.org/3/library/heapq.html) para o heap mínimo; [PythonRobotics](https://github.com/AtsushiSakai/PythonRobotics/blob/master/PathPlanning/ProbabilisticRoadMap/probabilistic_road_map.py) para comparação conceitual do Dijkstra em PRM; e o [artigo original de Dijkstra (1959)](https://www.math.u-szeged.hu/~hajnal/courses/BSc_Opkut/Dijkstra.pdf), também identificado pelo [DOI](https://doi.org/10.1007/BF01386390). O exemplo CS50 trata células de labirinto; aqui os estados são IDs de vértices e os custos vêm da lista de adjacência. Nenhuma implementação externa foi copiada integralmente.

Limitações: BFS minimiza arestas, mas pode produzir maior distância geométrica; DFS não garante otimalidade; Dijkstra encontra o menor custo apenas entre as arestas do grafo recebido, não no espaço contínuo. A ordem de inserção das adjacências determina os desempates; mudanças nessa ordem podem mudar caminhos empatados. O espaço da DFS pode crescer com entradas repetidas na pilha.

### 10.5. Métricas

`src/metricas.py` consolida valores do grafo e dos resultados de busca sem alterar seus algoritmos. Contratos públicos:

- `calcular_metricas_grafo(grafo: Grafo) -> MetricasGrafo`
- `calcular_metricas_busca(resultado: ResultadoBusca, tempo_execucao_ns: int) -> MetricasBusca`
- `medir_construcao_prm(mapa: Mapa, configuracao: Configuracao) -> MedicaoPRM`
- `medir_busca(grafo: Grafo, origem: str, destino: str, algoritmo: str) -> MetricasBusca`
- `medir_todas_buscas(grafo: Grafo, origem: str = "S", destino: str = "G") -> dict[str, MetricasBusca]`
- `tempo_ns_para_ms(tempo_ns: int) -> float`

`MetricasGrafo` é uma dataclass imutável com `quantidade_vertices`, `quantidade_arestas` e `grau_medio`. Consulta os métodos públicos de `Grafo`, que já armazenam as contagens sem percorrer a estrutura. Arestas não direcionadas são contadas uma vez: `V = |V|`, `E = |E|`, `grau_medio = 2E/V` se `V > 0`, e `0.0` se `V = 0`. A identidade de auditoria é `soma dos graus = 2E`.

`MetricasBusca` guarda somente `resultado: ResultadoBusca` e `tempo_execucao_ns: int`, evitando duplicar os campos do resultado. Propriedades de consulta expõem `algoritmo`, `sucesso`, `quantidade_visitados`, `quantidade_vertices_caminho`, `quantidade_arestas_caminho` e `distancia_total`; `resultado` mantém a ordem de visita e o caminho para usos futuros. `calcular_metricas_busca` verifica tipo, tempo inteiro não negativo, algoritmo conhecido, ordem e contagem de visitados, extremos e contagens do caminho e a convenção de falha. Não repete a auditoria de arestas das buscas. Para um caminho com `L` vértices, há `L-1` arestas e a distância é a soma dos pesos; não se arredonda o valor guardado. Na falha, `sucesso=False`, visitados permanecem, caminho vazio, ambas as contagens do caminho são zero e `distancia_total=None`. Para `origem == destino`, caminho unitário e distância `0.0`.

`MedicaoPRM` é uma dataclass imutável com `grafo`, `tempo_construcao_ns` e `metricas_grafo`. O registro congelado não impede mudanças explícitas no objeto `Grafo` por sua API. `medir_construcao_prm` lê `time.perf_counter_ns()` imediatamente antes e depois de `construir_prm`; o intervalo inclui amostragem, construção de arestas e auditoria final feita por essa função. Não inclui a geração inicial do mapa, consolidação das métricas, apresentação ou exportação. Se a construção falhar, a exceção original é propagada e não há medição completa.

`medir_busca` aceita exatamente `bfs`, `dfs` e `dijkstra` e devolve `MetricasBusca` com o `ResultadoBusca` da própria execução. O cronômetro envolve só a função selecionada, incluindo exploração, reconstrução e soma de pesos. Construção do PRM, consolidação, renderização, impressão, exportação e espera por interação ficam fora. A busca não altera o grafo. `medir_todas_buscas` chama BFS, DFS e Dijkstra nessa ordem sobre a mesma instância, sem regenerar mapa nem PRM e com cronômetros separados. Cada algoritmo usa estado interno próprio. Erros de identificador são rejeitados antes de iniciar o relógio; leituras regressivas do relógio causam `ValueError`.

Coordenadas e distância são expressas em unidades cartesianas, sem interpretação como metros ou outra unidade física. O grau médio é adimensional. Tempos internos são inteiros em nanossegundos; `tempo_ns_para_ms` calcula `tempo_ns / 1_000_000` para futura apresentação. A resolução efetiva do relógio, ruído do sistema, escalonamento e aquecimento do interpretador podem afetar medições curtas. Não se conclui que um algoritmo é mais rápido por uma única execução. Repetições, estatística, tabelas e resultados oficiais pertencem à fase experimental após autorização.

Exemplo reduzido de uso:

```python
from src.geometria import Ponto
from src.grafo import Grafo
from src.metricas import calcular_metricas_grafo, medir_todas_buscas

grafo = Grafo()
grafo.adicionar_vertice("S", Ponto(0, 0))
grafo.adicionar_vertice("G", Ponto(3, 4))
grafo.adicionar_aresta("S", "G")
estrutura = calcular_metricas_grafo(grafo)
resultados = medir_todas_buscas(grafo)
assert (estrutura.quantidade_vertices, estrutura.quantidade_arestas) == (2, 1)
assert resultados["dijkstra"].distancia_total == 5.0
```

Complexidade sob hashing usual: `calcular_metricas_grafo` e `tempo_ns_para_ms` são `O(1)` tempo e espaço; `calcular_metricas_busca` é `O(Vv + L)` tempo e `O(Vv)` espaço temporário para conferir unicidade dos visitados, com `Vv` visitados e `L` vértices no caminho. As duas leituras do relógio e a subtração têm sobrecarga `O(1)`, embora as chamadas Python tenham custo real. `medir_construcao_prm` herda o custo de `construir_prm`, `O(T(M+1) + V² log V + VK(M+1) + (V+E)(M+1))`, incluindo auditoria final. `medir_busca` herda `O(V+E)` de BFS/DFS ou `O((V+E) log V)` de Dijkstra, além da conferência do resultado. `medir_todas_buscas` soma os custos das três execuções e mantém três resultados, sem reconstruir o grafo. Esses custos de PRM e busca pertencem às operações chamadas, não a uma consulta estrutural isolada de métricas.

### 10.6. Visualização

`src/visualizacao.py` consome `Mapa`, `Grafo`, `ResultadoBusca` e, opcionalmente, `MetricasBusca` e `Configuracao`. Não amostra pontos, não constrói PRM, não executa buscas, não mede tempo e não abre janela. As funções estáticas retornam `matplotlib.figure.Figure`, compatível com `Figure.savefig`; o consumidor decide quando salvar ou chamar `plt.show()`. A animação retorna `matplotlib.animation.FuncAnimation` e expõe a figura em `animacao.figura`, devendo o consumidor manter a referência da animação.

Contratos públicos:

- `visualizar_mapa(mapa: Mapa, *, tamanho_figura=(8, 7), mostrar_informacoes=True) -> Figure`
- `visualizar_prm(mapa: Mapa, grafo: Grafo, *, configuracao=None, mostrar_arestas=True, mostrar_identificadores=False, mostrar_informacoes=True, tamanho_figura=(8, 7)) -> Figure`
- `visualizar_busca(mapa: Mapa, grafo: Grafo, resultado: ResultadoBusca, metricas: MetricasBusca | None = None, *, mostrar_arestas=True, mostrar_visitados=True, mostrar_identificadores=False, mostrar_informacoes=True, tamanho_figura=(8, 7)) -> Figure`
- `visualizar_comparacao(mapa: Mapa, grafo: Grafo, resultados: Mapping[str, ResultadoBusca | MetricasBusca], *, configuracao=None, mostrar_arestas=True, mostrar_visitados=True, mostrar_identificadores=False, mostrar_informacoes=True, tamanho_figura=(22, 8)) -> Figure`
- `animar_busca(mapa: Mapa, grafo: Grafo, resultado: ResultadoBusca, intervalo_ms: int = 100, *, mostrar_arestas=True, mostrar_identificadores=False, tamanho_figura=(8, 7)) -> FuncAnimation`
- `atualizar_quadro_exploracao(quadro, grafo, resultado, visitados, atual, caminho, contador)` atualiza os artistas da animação e é testável sem chamar métodos privados do Matplotlib.

O mapeamento de comparação exige `bfs`, `dfs` e `dijkstra`, associados a resultados do algoritmo correto; aceita diretamente a saída de `medir_todas_buscas`. Os três painéis compartilham objeto `Mapa`, objeto `Grafo`, limites, escala e convenção visual. A configuração é opcional e serve apenas para exibir N e K quando coerente com mapa e quantidade de vértices; K jamais é inferido do grau. As coordenadas vêm dos objetos recebidos e os eixos usam `set_aspect("equal")`, limites `0..mapa.largura` e `0..mapa.altura`, grade discreta e rótulos X/Y. O mapa acadêmico atual mede 100 × 100, mas o módulo de desenho não fixa esse valor internamente.

`CORES` centraliza a paleta: livre `#F8FAFC`, obstáculo `#1E293B`, aresta `#94A3B8`, amostra `#64748B`, visitado `#EAB308`, origem `#DC2626`, destino `#16A34A`, BFS `#2563EB`, DFS `#9333EA`, Dijkstra `#0D9488`. S é triângulo e G é estrela, permitindo distinção além da cor. Obstáculos usam `matplotlib.patches.Rectangle`; amostras e visitados usam `Axes.scatter`; as arestas não direcionadas vêm exclusivamente de `Grafo.listar_arestas()` e são agrupadas em uma `matplotlib.collections.LineCollection`, uma vez por par. A função valida as conexões consecutivas do caminho antes de desenhar `ResultadoBusca.caminho`; jamais liga a ordem de visitados como se fosse o caminho. Legendas ficam fora dos dados para não ocultar S, G ou a rota.

Em sucesso, o caminho recebe a cor do algoritmo. Em falha, o PRM e os visitados continuam visíveis, o título informa ausência de caminho, nenhuma linha de rota é criada e a distância é exibida como indisponível. Visitados, tamanho do caminho, distância e tempo são formatados em texto quando disponíveis; o arredondamento não altera os objetos originais. A visualização pode ser criada depois de `medir_busca`, sem fazer nova leitura do relógio. A animação usa `FuncAnimation` com um quadro inicial, um quadro para cada ID de `ordem_visitados` e um quadro final com rota ou aviso de falha. Os artistas de visitados, vértice atual, caminho e contador são atualizados; mapa, obstáculos, pontos e arestas ficam estáticos. O contador mostra o último ID processado. A reprodução descreve a ordem de processamento, não o estado completo das fronteiras nem uma trajetória física do robô.

Exemplo reduzido, separado da fase experimental:

```python
from src.configuracao import Configuracao
from src.mapa import gerar_mapa
from src.prm import construir_prm
from src.metricas import medir_todas_buscas
from src.visualizacao import visualizar_comparacao, animar_busca

configuracao = Configuracao(seed=7, quantidade_obstaculos=0, n=3, k=4)
mapa = gerar_mapa(configuracao)
grafo = construir_prm(mapa, configuracao)
resultados = medir_todas_buscas(grafo)
figura = visualizar_comparacao(mapa, grafo, resultados, configuracao=configuracao)
animacao = animar_busca(mapa, grafo, resultados["bfs"].resultado)
# O consumidor pode salvar figura com figura.savefig(caminho_png, dpi=300).
```

`Figure.savefig(..., dpi=300)` é adequado para PNG de relatório; a organização dos arquivos e CSV/JSON foram implementados na Etapa 10. GIF e vídeo permanecem fora do escopo. Os testes usam backend Agg e diretórios temporários. Uma demonstração de desenvolvimento com N=8 e K=8 foi salva separadamente em `resultados/demonstracao_etapa08/`, sem natureza experimental acadêmica. Em grafos densos, arestas e anotações podem prejudicar a leitura; os controles permitem ocultá-las ou ampliar a figura. Fontes e resolução de renderização dependem do ambiente.

Referências efetivamente consultadas: [API de patches do Matplotlib](https://matplotlib.org/stable/api/patches_api.html), [API de coleções](https://matplotlib.org/stable/api/collections_api.html), [módulo de animação](https://matplotlib.org/stable/api/animation_api.html), [`FuncAnimation`](https://matplotlib.org/stable/api/_as_gen/matplotlib.animation.FuncAnimation.html) e [visualização conceitual de PRM no PythonRobotics](https://github.com/AtsushiSakai/PythonRobotics/blob/master/PathPlanning/ProbabilisticRoadMap/probabilistic_road_map.py). Este projeto usa os contratos e os dados próprios, sem copiar o código externo.

### 10.7. Configuração e geometria implementadas na Etapa 02

`Configuracao` centraliza os parâmetros e valida o ambiente acadêmico fixo de 100 × 100, seed inteira, quantidade não negativa de obstáculos, dimensões dos obstáculos, S e G distintos e dentro dos limites, N positivo e `1 ≤ K ≤ N + 1`. Booleanos não são aceitos como números ou inteiros. A seed 101 permanece provisória até a atribuição do professor.

`Ponto` e `Retangulo` são estruturas imutáveis com números reais finitos. O retângulo usa `(x, y)` como canto inferior esquerdo e dimensões positivas. A geometria usa coordenadas contínuas; os limites do ambiente são inclusivos e as bordas dos obstáculos são ocupadas. O robô é representado por um ponto, sem raio físico. Um segmento que toca uma borda ou um vértice do obstáculo está em colisão.

A distância entre dois pontos é calculada pela norma euclidiana com `math.hypot`. A interseção de um segmento com um retângulo é determinada analiticamente por recorte paramétrico: `P(t) = A + t(B − A)`, `0 ≤ t ≤ 1`. Cada eixo restringe o intervalo admissível de `t` aos valores cuja coordenada está no intervalo fechado do retângulo. Há colisão se a interseção dos intervalos permanecer não vazia. Eixos paralelos e segmentos degenerados são tratados pela pertença da coordenada constante ao intervalo fechado.

As comparações usam os valores de ponto flutuante recebidos, sem tolerância artificial. Assim, casos extremamente próximos da borda estão sujeitos à precisão numérica da representação de entrada; uma folga geométrica deliberada exigirá uma convenção própria em etapa posterior. A validação de S e G contra obstáculos será feita na Etapa 03.

## 11. Reprodutibilidade

Utilizar geradores pseudoaleatórios locais e independentes para mapa e PRM.

A mesma configuração, sob a mesma implementação, deverá reproduzir os mesmos obstáculos, vértices e arestas.

A ordem dos vizinhos deverá ser determinística.

Os tempos de execução não precisam ser idênticos entre execuções.

## 12. Interface CLI implementada

`main.py` é a camada de orquestração: interpreta argumentos com `argparse`, mantém uma `Sessao` para o menu e chama `gerar_mapa`, `medir_construcao_prm`, `medir_busca` e as funções de `src/visualizacao.py`. Não replica algoritmos, regras geométricas ou cronômetros. Os valores padrão pertencem somente a `Configuracao`; a seed 101 é provisória. Os erros de entrada são validados antes de alterar a sessão. A formatação textual acrescenta custo de apresentação fora dos intervalos medidos.

Comandos de desenvolvimento:

    python main.py
    python main.py --help
    python main.py --seed 7 --n 3 --k 4 --obstacles 0 --algorithm all
    python main.py --start 10 10 --goal 80 50 --algorithm bfs
    python main.py --algorithm dfs --visualize
    python main.py --algorithm dijkstra --animate dijkstra
    python main.py --interactive --seed 7

Argumentos: `--seed` (inteiro), `--n` (inteiro positivo), `--k` (inteiro positivo, no máximo N+1), `--start X Y` e `--goal X Y` (coordenadas finitas no mapa e distintas), `--obstacles` (inteiro não negativo), `--algorithm {bfs,dfs,dijkstra,all}`, `--visualize`, `--animate {bfs,dfs,dijkstra}` e `--interactive`. `--help` apenas apresenta ajuda. Sem argumentos, abre o menu; argumentos não interativos constroem mapa e PRM, executam a operação solicitada e encerram. A opção `--animate` usa a busca já executada ou a executa uma vez; pode acompanhar `all` ou o mesmo algoritmo individual. Combinações com outro algoritmo individual são rejeitadas. `--interactive` pode receber configuração inicial, mas não operações de execução. Sem busca, `--visualize` mostra mapa e PRM. `all` mede as três buscas no mesmo grafo e apresenta tabela sem ranking.

O menu oferece configuração, geração do mapa, construção do PRM, BFS, DFS, Dijkstra, comparação, visualizações, animação e métricas. Buscas criam mapa e PRM ausentes automaticamente. A sessão guarda mapa, PRM, tempo de construção e métricas de cada busca. Mudança de seed, S, G ou obstáculos invalida tudo; mudança de N/K preserva mapa e invalida PRM e buscas. A mesma configuração reutiliza objetos e resultados; operações explícitas de regeneração descartam derivados. Alterações inválidas preservam o estado anterior. Ctrl+C e Ctrl+D encerram o menu com segurança.

A CLI arredonda apenas a apresentação em milissegundos e usa `N/D` para distância ausente. `--visualize` e `--animate` exigem backend gráfico; backend não interativo produz mensagem clara, sem troca de backend em execução. As funções gráficas retornam figuras e animações; a CLI mantém a referência da animação até `plt.show()` retornar e fecha as figuras depois. Não há janelas sem pedido explícito. A exportação foi acrescentada na Etapa 10; lote e modo experimental permanecem pendentes. Referência técnica: [API oficial do argparse](https://docs.python.org/3/library/argparse.html).

## 13. Identidade visual proposta

| Elemento | Cor |
|---|---|
| Ambiente livre | #F8FAFC |
| Obstáculos | #1E293B |
| Arestas | #94A3B8 |
| Vértices não visitados | #64748B |
| Vértices explorados | #EAB308 |
| Origem | #DC2626 |
| Destino | #16A34A |
| BFS | #2563EB |
| DFS | #9333EA |
| Dijkstra | #0D9488 |

A visualização deverá manter a proporção cartesiana 1:1, incluir legendas e diferenciar os elementos também por marcadores e espessuras.

A animação da ordem de exploração foi implementada na Etapa 08 e pode ser aberta pela CLI da Etapa 09.

## 14. Exportação implementada na Etapa 10

`src/exportacao.py` serializa objetos já calculados. Contratos públicos: `exportar_configuracao(configuracao, caminho)`, `exportar_mapa(mapa, caminho)`, `exportar_grafo(grafo, caminho)`, `exportar_buscas(resultados, caminho)`, `exportar_metricas_csv(configuracao, medicao_prm, resultados, caminho)`, `exportar_figuras(mapa, grafo, resultados, diretorio, dpi=300, configuracao=None)` e `exportar_execucao(configuracao, mapa, medicao_prm, resultados, diretorio_base="resultados", formatos="all")`. Os primeiros retornam `Path`, `exportar_figuras` retorna um dicionário nome→`Path`, e a operação integrada retorna `ResultadoExportacao(diretorio, arquivos)`.

Estrutura integrada: `resultados/desenvolvimento/seed_<seed>/N_<n>_K_<k>/execucao_<sequência>/`. Cada pasta é criada de forma exclusiva; caminhos existentes não são substituídos. `configuracao.json` acompanha qualquer formato para registrar a configuração completa, os algoritmos executados e o horário UTC da exportação. O horário é operacional e não participa da reprodutibilidade dos dados. A pasta `experimentos_oficiais` permanece reservada e é rejeitada como base da exportação comum. `ErroExportacao` informa diretório e arquivos concluídos em caso de falha parcial; não há transação conjunta entre formatos.

Esquema JSON versão 1, UTF-8, indentado e com `allow_nan=False`: `mapa.json` contém dimensões, seed, S/G e retângulos; `grafo.json` contém tipo não direcionado ponderado, V, E, grau médio, todos os vértices e uma entrada por aresta com peso armazenado; `buscas.json` contém somente buscas executadas, com ordem de visitados, caminho, contagens, distância e tempos ns/ms. Caminho ausente é lista vazia e distância é `null`. A lista de adjacência pode ser reconstruída conceitualmente criando cada vértice e adicionando cada aresta em ambos os sentidos com seu peso; a importação não integra esta etapa.

O CSV usa `csv.DictWriter`, vírgula, `newline=""`, UTF-8, ponto decimal, booleanos `true`/`false` e distância vazia para falhas. `CSV_COLUNAS` fixa a ordem: versão, seed, largura/altura, coordenadas S/G, quantidade e limites dos obstáculos, N/K, algoritmo, V/E/grau médio, sucesso, visitados, vértices/arestas do caminho, distância e tempos de construção/busca em ns/ms. Cada algoritmo executado ocupa uma linha; não há CSV sem busca. Planilhas em localidade brasileira devem importar com separador vírgula e localidade numérica que reconheça ponto decimal.

PNG usa as funções já existentes de visualização e `Figure.savefig`, com 300 DPI por padrão, fundo branco e margens ajustadas. Gera mapa e PRM, painéis das buscas disponíveis e comparação apenas com BFS, DFS e Dijkstra. Não chama `plt.show()`; fecha apenas figuras que cria. Visualização, serialização e escrita ficam fora dos cronômetros. A CLI acrescenta `--export [png|csv|json|all]`, `--output DIRETORIO` e opção 13 no menu. `--export` sem valor equivale a `all`; `--output` exige exportação. PNG/JSON aceitam ausência de buscas; CSV/`all` exigem ao menos uma. Exportação pode coexistir com visualização e animação, salvando arquivos antes de abrir janelas. O menu exige mapa e PRM existentes e nunca reconstrói dados para exportar.

Complexidade adicional: mapa `O(M)`, grafo `O(V+E)`, buscas `O(A(L+P))`, CSV `O(A)` linhas; espaço temporário proporcional aos dados serializados em JSON. PNG depende de `M+V+E+L+P` artistas e da área em pixels da figura, que domina memória e tamanho do arquivo. A validação integrada do PRM percorre vértices, arestas e obstáculos antes de criar a pasta. Nenhum desses custos integra os tempos de PRM ou buscas. Referências consultadas: [CSV](https://docs.python.org/3/library/csv.html), [JSON](https://docs.python.org/3/library/json.html), [pathlib](https://docs.python.org/3/library/pathlib.html) e [`Figure.savefig`](https://matplotlib.org/stable/api/_as_gen/matplotlib.figure.Figure.savefig.html).

## 15. Experimentos

STATUS: BLOQUEADOS ATÉ AUTORIZAÇÃO DO USUÁRIO.

O experimento obrigatório deverá variar N entre 50, 100, 200 e 500.

A proposta inicial consiste em manter o mesmo mapa, seed, K, S e G.

Cada configuração deverá produzir um único grafo, compartilhado por BFS, DFS e Dijkstra.

Experimentos complementares poderão investigar:

- Diferentes valores de K.
- Diferentes seeds.
- Diferentes posições de S e G.
- Diferentes quantidades de obstáculos.

Esses experimentos complementares dependem de aprovação do protocolo final.

Nenhum resultado experimental deverá ser inventado ou produzido antecipadamente.

## 16. Restrições

Não utilizar bibliotecas prontas para implementar grafos, BFS, DFS, Dijkstra, PRM ou planejamento de caminhos.

Não utilizar NetworkX, igraph, OMPL ou rotinas equivalentes para substituir os algoritmos principais.

Bibliotecas auxiliares permitidas no projeto incluem random, math, collections, heapq, time, argparse, csv, json, pathlib, dataclasses, unittest e Matplotlib, respeitando as restrições do professor.

Não desenvolver:

- Aplicação web.
- Banco de dados.
- Autenticação.
- Integração com robôs físicos.
- Frameworks de robótica.

## 17. Entregáveis acadêmicos

- Código-fonte.
- README com integrantes, seed, dependências e instruções.
- Relatório acadêmico.
- Imagens do mapa, PRM e caminhos.
- Tabelas e gráficos experimentais.
- Preparação para a defesa.

## 18. Referências do projeto

Documento principal: Trabalho_Prático_II___AED_II.pdf.

Referências técnicas complementares:

- BFS e DFS: [CS50 AI — Lecture 0: Search](https://cs50.harvard.edu/ai/notes/0/) e [exemplo `maze.py`](https://cdn.cs50.net/ai/2020/spring/lectures/0/src0/maze.py), para `Node`, `StackFrontier`, `QueueFrontier`, exploração e reconstrução de caminhos.
- Dijkstra e PRM: [repositório PythonRobotics](https://github.com/AtsushiSakai/PythonRobotics), [implementação de PRM](https://github.com/AtsushiSakai/PythonRobotics/blob/master/PathPlanning/ProbabilisticRoadMap/probabilistic_road_map.py) e [documentação do PRM](https://atsushisakai.github.io/PythonRobotics/modules/5_path_planning/prm_planner/prm_planner.html).
- Fila de prioridade: [documentação de `heapq`](https://docs.python.org/3/library/heapq.html).

Referências científicas:

- Dijkstra, E. W. (1959). [A note on two problems in connexion with graphs](https://doi.org/10.1007/BF01386390).
- Kavraki et al. (1996). [Probabilistic roadmaps for path planning in high-dimensional configuration spaces](https://doi.org/10.1109/70.508439).
- Sakai et al. (2018). [PythonRobotics: a Python code collection of robotics algorithms](https://arxiv.org/abs/1808.10703).

Essas referências deverão orientar uma implementação própria, sem substituir as exigências do PDF do professor ou o trabalho autoral dos integrantes.

## 19. Controle de aprovação

As tecnologias principais estão aprovadas.

A estrutura detalhada de módulos, os contratos técnicos, a identidade visual e os comandos apresentados constituem propostas de implementação.

A execução dos experimentos oficiais permanece condicionada à autorização expressa do usuário.

## 17. Etapa 11 — Infraestrutura experimental

A implementação de src/experimentos.py prepara a variação obrigatória de N=50,100,200,500 apenas para planejamento. A execução oficial continua bloqueada na API, na CLI e no menu. O único executor disponível limita N a 12, três configurações e três repetições de cada tipo. O comando --experiment --dry-run calcula um plano sem efeitos; --experiment --development --n-values 3 6 9 --k 2 executa casos reduzidos. --experiment isolado informa o bloqueio. O menu oferece somente uma informação de bloqueio.

ConfiguracaoExperimento é imutável e reutiliza as validações de Configuracao para cada N derivado. A bateria usa uma seed, um Mapa, os mesmos obstáculos, S, G e K; N é a única variação. Cada repetição de construção chama medir_construcao_prm e produz um PRM novo. Cada repetição de busca chama medir_busca no mesmo grafo, com estado independente. A amostragem atual utiliza uma seed textual estável independente de N; logo N menor é prefixo dos pontos amostrados para N maior. Essa propriedade foi observada e testada sem alterar o algoritmo. Vizinhos e arestas podem mudar com N.

ResultadoExecucaoExperimental registra configuração, construção, buscas repetidas e caminhos exportados. ResultadoBateria registra mapa, execuções, falhas, estado e diretório. Uma linha consolidada corresponde a uma busca concluída; contém ID, repetição de construção e busca, seed, N, K, obstáculos, S/G, algoritmo, V, E, grau, conexão S-G, sucesso, visitados, tamanho e distância do caminho, tempos de construção e de busca em ns e ms. A conexão S-G é inferida das buscas concluídas; fica indisponível se nenhuma terminou. Distância indisponível é célula vazia. O tempo da construção aparece repetido nas linhas de seus algoritmos, mas estatisticas_construcao conta cada PRM uma vez. resumir_observacoes exclui ausentes e usa statistics para média, mediana, extremos e desvio padrão amostral, indisponível quando n<2. Repetições temporais no mesmo mapa/grafo não sustentam taxa de sucesso independente; seeds diferentes requerem baterias distintas.

As oito funções de gráfico GEX-01 a GEX-08 são produzidas por gerar_graficos_experimentais sobre registros já medidos: arestas, grau, visitados, arestas do caminho, distância, tempo de construção, tempo de busca e sucesso. O GEX-08 usa uma linha por algoritmo; círculo significa caminho encontrado e X ausência. Nos demais gráficos por algoritmo, pequenos deslocamentos visuais horizontais separam pontos coincidentes, com as marcas em N real. Os gráficos não executam algoritmos, não desenham valores ausentes nem barras de erro sem dados. Cores BFS #2563EB, DFS #9333EA e Dijkstra #0D9488. A saída PNG é publicada a 300 DPI. Os formatos opcionais CSV, JSON e PNG usam a infraestrutura de exportacao.py; protocolo, mapa JSON, configuração por construção, consolidado e estado são arquivos mínimos de rastreabilidade.

Organização: resultados/desenvolvimento/baterias/<id>_<sequência>/ contém protocolo.json, mapa.json, mapa.png quando aplicável, N_<n>_K_<k>/construcao_<repetição>/, resultados_consolidados.csv, graficos/GEX-*.png quando aplicável e estado.json. Diretórios e arquivos são exclusivos; a pasta experimentos_oficiais é rejeitada. Falhas de mapa, construção, busca ou exportação são registradas separadamente e permitem continuar onde ainda houver trabalho válido. PRM sem conexão S-G e busca sem caminho são resultados válidos; interrupção marca a bateria como interrompida. A exportação não é uma transação global: arquivos anteriores continuam auditáveis.

Para C configurações, Rc construções por configuração, Rb repetições de busca e A algoritmos, executam-se C×Rc PRMs e C×Rc×Rb×A buscas sobre um mapa. A construção custa aproximadamente O(V² log V) na seleção de vizinhos, mais colisões e auditoria; BFS/DFS custam O(V+E) e Dijkstra com heap, O((V+E) log V). Consolidação é O(B), com B buscas concluídas. Exportação acrescenta custo de serialização/I/O; renderização acrescenta o desenho das figuras. Esses custos não entram nos cronômetros de PRM ou busca. Os resultados em memória retêm um grafo por construção e ordens/caminhos por busca, O(Σ(V+E)+Σcomprimentos das buscas); o limite de desenvolvimento evita crescimento grande. Consumo em fluxo será avaliado antes de uma bateria oficial.

Limitações: seed 101 é provisória, a política oficial de repetições ainda será definida e uma bateria com uma seed não representa variabilidade entre mapas. Nenhuma conclusão estatística oficial pode ser inferida das demonstrações reduzidas. A execução oficial depende das Etapas 12 e 13, protocolo aprovado e autorização expressa.

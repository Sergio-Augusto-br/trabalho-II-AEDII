# Planejamento de caminhos para robôs móveis com grafos e PRM simplificado

Trabalho Prático II — Algoritmos e Estruturas de Dados II, Engenharia de Software, ICET/UFAM.

Integrantes: Jhonatan Gonzaga, Rodrigo Torres Rodrigues e Sérgio Augusto Simões da Silva. Seed atribuída ao grupo: **101**.

## 1. Introdução

O planejamento de caminhos procura uma sequência de movimentos que leve uma origem a um destino sem cruzar obstáculos. Neste trabalho, o problema serve para estudar representação de grafos, conectividade, busca em largura (BFS), busca em profundidade (DFS) e custos de caminho. Um Probabilistic Roadmap simplificado (PRM) converte amostras do espaço livre em um grafo para as buscas. Dijkstra foi incluído como extensão opcional prevista no enunciado.

## 2. Descrição do problema

O ambiente é um plano cartesiano de 100 × 100 unidades com dez obstáculos retangulares gerados com seed 101. A origem é S=(5,5) e o destino G=(95,95). O robô é tratado como um ponto: não se modelam largura, orientação, dinâmica ou incerteza física. O mapa é aceito somente quando uma grade auxiliar de resolução 1, com quatro vizinhos e segmentos livres de colisão, encontra conexão entre S e G. Essa verificação é independente do PRM, mas a resposta negativa pode ser um falso negativo em corredores estreitos.

## 3. Representação do grafo

O grafo é não direcionado, ponderado e armazenado em lista de adjacência própria: cada vértice guarda seus vizinhos e os pesos das arestas. Cada aresta aparece nos dois sentidos na adjacência e é contada uma vez. Identificadores e coordenadas são únicos, sem laços nem duplicações. O peso é a distância euclidiana entre os extremos. O PRM valida limites, ocupação por obstáculos, reciprocidade, pesos e colisão das conexões. Um grafo desconectado é preservado como resultado válido.

## 4. Implementação do PRM

Para cada N, o algoritmo sorteia N pontos livres distintos com um gerador `random.Random` separado do gerador do mapa, acrescenta S e G, identifica os K=5 vizinhos geometricamente mais próximos de cada vértice e testa os segmentos contra os retângulos. Os K candidatos são selecionados **antes** da verificação de colisão; candidatos rejeitados não são substituídos. Uma escolha por qualquer um dos extremos basta para tentar a conexão. A amostragem é reproduzível para a seed 101; N menor forma um prefixo das amostras de N maior, mas as arestas podem mudar quando N cresce. O PRM não reconstrói o grafo para forçar uma solução.

## 5. Implementação das buscas

BFS usa fila FIFO e encontra um caminho com o menor número de arestas no grafo. DFS usa pilha LIFO e encontra um caminho conforme a ordem determinística dos vizinhos, sem garantia de menor tamanho. Dijkstra usa fila de prioridade mínima e relaxamento de arestas para minimizar a soma dos pesos euclidianos. As três buscas recebem o mesmo grafo por configuração e mantêm estados próprios. Um vértice é contado como visitado quando sai da fronteira e é processado pela primeira vez. O caminho é reconstruído por predecessores; sem solução, a distância fica indisponível, nunca zero por convenção.

## 6. Metodologia experimental

Conforme o [protocolo aprovado](PROTOCOLO_EXPERIMENTAL.md), foi gerado um único mapa com seed 101. Variou-se N em 50, 100, 200 e 500, mantendo K, S, G e os obstáculos fixos. Para cada N construiu-se um PRM; BFS, DFS e Dijkstra foram executados cinco vezes sobre esse mesmo grafo. As cinco repetições capturam variação de tempo, não variação estrutural do grafo. Os tempos foram coletados com `perf_counter_ns`: construção do PRM e cada busca separadamente, fora de renderização, impressão e exportação. A execução ocorreu em Linux x86_64, Python 3.14.7, CPU Intel Core i5-13420H, Matplotlib 3.11.2 e NumPy 2.5.5. Os [arquivos brutos e sua identificação](RESULTADOS_ETAPA15.md) permitem conferir a coleta.

## 7. Tabelas e gráficos

Todos os quatro grafos conectaram S a G. O número de vértices é N+2.

| N | Vértices | Arestas | Grau médio | Construção, ms |
| ---: | ---: | ---: | ---: | ---: |
| 50 | 52 | 138 | 5,3077 | 3,814 |
| 100 | 102 | 277 | 5,4314 | 8,245 |
| 200 | 202 | 574 | 5,6832 | 22,527 |
| 500 | 502 | 1453 | 5,7888 | 108,650 |

O tempo de construção é uma única observação por N. As distâncias estão em unidades do mapa; os tempos abaixo são medianas de cinco buscas, em milissegundos.

| N | Algoritmo | Visitados | Arestas do caminho | Distância | Tempo mediano, ms |
| ---: | --- | ---: | ---: | ---: | ---: |
| 50 | BFS | 37 | 11 | 193,266 | 0,025 |
| 50 | DFS | 46 | 24 | 301,253 | 0,046 |
| 50 | Dijkstra | 37 | 12 | 190,156 | 0,074 |
| 100 | BFS | 94 | 14 | 170,905 | 0,045 |
| 100 | DFS | 46 | 45 | 395,834 | 0,048 |
| 100 | Dijkstra | 92 | 14 | 163,118 | 0,171 |
| 200 | BFS | 202 | 20 | 161,749 | 0,095 |
| 200 | DFS | 167 | 40 | 237,851 | 0,148 |
| 200 | Dijkstra | 202 | 20 | 158,344 | 0,360 |
| 500 | BFS | 485 | 29 | 168,889 | 0,226 |
| 500 | DFS | 172 | 142 | 530,743 | 0,173 |
| 500 | Dijkstra | 501 | 33 | 161,042 | 0,911 |

Os oito gráficos oficiais estão em [`figuras/experimentais/`](figuras/experimentais/GEX-01.png): arestas, grau médio, visitados, tamanho e distância do caminho, tempos de construção e busca, e sucesso. A [análise detalhada](ANALISE_RESULTADOS.md) apresenta intervalos temporais e as dez respostas solicitadas pelo professor.

### Mapas e caminhos encontrados

As figuras a seguir mostram o mesmo mapa e o mesmo PRM para N=100, K=5 e seed 101. Os caminhos de BFS, DFS e Dijkstra correspondem aos resultados da tabela acima; as cinco repetições de cada busca produziram o mesmo caminho. Fonte: elaboração própria a partir da bateria oficial.

**Figura 1 — Mapa gerado com origem, destino e obstáculos.**

![Mapa do ambiente com origem, destino e obstáculos](figuras/entregaveis/mapa.png)

**Figura 2 — PRM construído sobre o mapa, com 102 vértices e 277 arestas.**

![PRM com vértices e arestas sobre o mapa](figuras/entregaveis/prm.png)

**Figura 3 — Caminho da BFS: 14 arestas, distância de 170,905 unidades e 94 vértices visitados.**

![Mapa com vértices explorados e caminho encontrado pela BFS](figuras/entregaveis/bfs.png)

**Figura 4 — Caminho da DFS: 45 arestas, distância de 395,834 unidades e 46 vértices visitados.**

![Mapa com vértices explorados e caminho encontrado pela DFS](figuras/entregaveis/dfs.png)

**Figura 5 — Caminho de Dijkstra: 14 arestas, distância de 163,118 unidades e 92 vértices visitados.**

![Mapa com vértices explorados e caminho encontrado por Dijkstra](figuras/entregaveis/dijkstra.png)

## 8. Discussão dos resultados

Neste mapa, a quantidade de arestas aumentou com N e todos os PRMs encontraram conexão. A conectividade física do mapa não garante que qualquer PRM a representará; um conjunto de amostras ou conexões insuficiente pode falhar. Não ocorreu falha nesta bateria. A DFS visitou mais vértices que a BFS somente em N=50. Em N=100, 200 e 500, a DFS encontrou G mais cedo na ordem de exploração, apesar de produzir caminhos com mais arestas e maior distância. O número de visitas, portanto, não mede sozinho a qualidade do caminho.

A BFS minimizou o número de arestas. Dijkstra obteve distância menor nos quatro grafos, inclusive em N=50 e N=500 usando mais arestas que a BFS. Mais amostras não garantiram caminho geometricamente melhor: a distância de Dijkstra foi 158,344 em N=200 e 161,042 em N=500. Como K permaneceu fixo, a adição de vértices mudou a seleção dos vizinhos e as arestas disponíveis. A influência de K foi discutida conceitualmente, pois o PDF não exige sua variação experimental e nenhuma bateria complementar foi aprovada.

Os tempos observados cresceram com N para a construção e, em geral, para as buscas, mas a ordem fixa de execução e o pequeno número de repetições limitam a comparação temporal. Tempos de construção não têm repetição. Uma única seed e um único mapa não permitem estimar taxa geral de sucesso ou variabilidade entre ambientes.

## 9. Conclusões

O sistema gerou mapa reproduzível, construiu PRMs com lista de adjacência própria e executou BFS, DFS e Dijkstra sobre os mesmos grafos. Nesta configuração, os quatro valores obrigatórios de N produziram caminhos. A coleta ilustra que menor número de arestas e menor distância são objetivos diferentes; aumentar N com K fixo também não implica melhoria monotônica do caminho. As conclusões são restritas ao mapa, seed e parâmetros aprovados. A grade física é aproximada e o modelo não representa um robô com volume.

## Referências

- UFAM/ICET. *Trabalho Prático II — Planejamento de Caminhos para Robôs Móveis com Grafos e PRM Simplificado*. Enunciado fornecido pelo professor, [`Trabalho_Prático_II___AED_II.pdf`](Trabalho_Prático_II___AED_II.pdf).
- Dijkstra, E. W. (1959). *A note on two problems in connexion with graphs*. Numerische Mathematik, 1, 269–271.
- Kavraki, L. E. et al. (1996). *Probabilistic roadmaps for path planning in high-dimensional configuration spaces*. IEEE Transactions on Robotics and Automation, 12(4), 566–580.

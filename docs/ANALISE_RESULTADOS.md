# Análise dos resultados oficiais — Etapa 17

Fonte: `resultados/experimentos_oficiais/baterias/oficial_seed_101_001/resultados_consolidados.csv`, SHA-256 `223b17a6666d7fb2a875d3c0f292fca75f94f28a0ed71af4421a7679945dd79d`. Protocolo e integridade da coleta: `docs/PROTOCOLO_EXPERIMENTAL.md` e `docs/RESULTADOS_ETAPA15.md`. Uma seed e um mapa, K=5, uma construção por N, cinco medições temporais por algoritmo. Todas as buscas encontraram caminho. Valores de caminho e exploração foram idênticos nas cinco repetições de cada configuração; os tempos abaixo são medianas das cinco observações, com mínimo e máximo entre parênteses. Distâncias em unidades cartesianas; tempos em milissegundos.

## Grafo e construção

| N | V | E | Grau médio | Construção (ms), observação única |
| ---: | ---: | ---: | ---: | ---: |
| 50 | 52 | 138 | 5,3077 | 3,814 |
| 100 | 102 | 277 | 5,4314 | 8,245 |
| 200 | 202 | 574 | 5,6832 | 22,527 |
| 500 | 502 | 1453 | 5,7888 | 108,650 |

O grafo contém sempre N+2 vértices, pois S e G são incluídos. A quantidade de arestas cresceu de 138 para 1453, e o grau médio de 5,31 para 5,79. O grau pode ultrapassar K porque basta um extremo selecionar o outro como candidato. O custo de construção cresceu nesta coleta, mas há apenas uma medição por N; não há intervalo temporal de construção.

## Buscas

| N | Busca | Visitados | Vértices do caminho | Arestas do caminho | Distância | Busca: mediana (mín–máx) ms |
| ---: | --- | ---: | ---: | ---: | ---: | ---: |
| 50 | BFS | 37 | 12 | 11 | 193,266 | 0,025 (0,022–0,051) |
| 50 | DFS | 46 | 25 | 24 | 301,253 | 0,046 (0,042–0,061) |
| 50 | Dijkstra | 37 | 13 | 12 | 190,156 | 0,074 (0,071–0,096) |
| 100 | BFS | 94 | 15 | 14 | 170,905 | 0,045 (0,044–0,067) |
| 100 | DFS | 46 | 46 | 45 | 395,834 | 0,048 (0,045–0,059) |
| 100 | Dijkstra | 92 | 15 | 14 | 163,118 | 0,171 (0,164–0,191) |
| 200 | BFS | 202 | 21 | 20 | 161,749 | 0,095 (0,091–0,120) |
| 200 | DFS | 167 | 41 | 40 | 237,851 | 0,148 (0,144–0,165) |
| 200 | Dijkstra | 202 | 21 | 20 | 158,344 | 0,360 (0,357–0,388) |
| 500 | BFS | 485 | 30 | 29 | 168,889 | 0,226 (0,213–0,247) |
| 500 | DFS | 172 | 143 | 142 | 530,743 | 0,173 (0,171–0,184) |
| 500 | Dijkstra | 501 | 34 | 33 | 161,042 | 0,911 (0,895–0,924) |

O tempo medido inclui exploração e reconstrução, mas exclui visualização e exportação. A ordem fixa BFS–DFS–Dijkstra, o mesmo mapa e a ausência de repetição da construção limitam inferências de desempenho. Estes tempos descrevem esta máquina e esta coleta, sem estabelecer uma hierarquia universal de velocidade.

## Respostas às questões da seção 18 do PDF

**a) Amostras e arestas.** Nesta coleta, E aumentou com N: 138, 277, 574 e 1453. O número de vértices aumentou de 52 para 502. A razão E/V e o grau médio também cresceram moderadamente; não se deve extrapolar essa relação como lei universal.

**b) Mais amostras garantem caminho melhor?** Não. A distância de Dijkstra caiu até N=200 (158,344) e subiu em N=500 (161,042). Para BFS, subiu de 161,749 em N=200 para 168,889 em N=500. Com K fixo, novos pontos podem mudar os vizinhos selecionados e, portanto, remover conexões anteriores do PRM.

**c) Caminho físico sem caminho no PRM?** Não ocorreu nesta bateria: os quatro PRMs conectaram S a G. É possível em geral, pois o teste físico usa uma grade auxiliar e o PRM depende de amostras e arestas suficientes para representar a passagem.

**d) Quem visitou mais vértices?** Em N=50, DFS visitou 46 e BFS 37. Em N=100, 200 e 500, BFS visitou mais: 94 contra 46, 202 contra 167 e 485 contra 172. A ordem de exploração e a posição de G no grafo determinam quando cada busca para.

**e) BFS e DFS encontram sempre o mesmo caminho?** Não. Os comprimentos diferiram em todos os quatro grafos: BFS teve 11, 14, 20 e 29 arestas, enquanto DFS teve 24, 45, 40 e 142.

**f) Menor número de arestas?** BFS minimiza a quantidade de arestas em um grafo não ponderado. Nesta coleta encontrou 11, 14, 20 e 29 arestas; DFS encontrou mais em todos os casos. Dijkstra minimiza o custo ponderado, podendo usar mais arestas.

**g) Menos arestas implica menor distância?** Não. Em N=50, BFS usou 11 arestas e percorreu 193,266 unidades; Dijkstra usou 12 e percorreu 190,156. Em N=100 e 200, ambos usaram o mesmo número de arestas, mas Dijkstra percorreu menos. Em N=500, Dijkstra usou 33 contra 29 da BFS e ainda percorreu menos: 161,042 contra 168,889.

**h) Influência de K.** K define quantos vizinhos próximos são candidatos por vértice antes da colisão. Valores maiores podem criar mais arestas livres e melhorar a conectividade, mas este protocolo manteve K=5; não há evidência medida para quantificar seu efeito.

**i) K muito pequeno.** Pode deixar vértices isolados ou componentes separadas, mesmo com passagem física livre. A busca então pode registrar ausência de caminho válida.

**j) K muito grande.** Aumenta candidatos, testes de colisão, arestas e custo de construção e exploração; nem todo candidato vira aresta por causa dos obstáculos. Pode tornar o desenho do PRM difícil de ler. Essas consequências são estruturais, não resultados de uma bateria complementar.

## Gráficos oficiais

- [GEX-01 — Arestas por N](figuras/experimentais/GEX-01.png) e [GEX-02 — Grau médio por N](figuras/experimentais/GEX-02.png).
- [GEX-03 — Vértices visitados](figuras/experimentais/GEX-03.png), [GEX-04 — Arestas do caminho](figuras/experimentais/GEX-04.png) e [GEX-05 — Distância total](figuras/experimentais/GEX-05.png).
- [GEX-06 — Construção](figuras/experimentais/GEX-06.png), [GEX-07 — Tempo de busca](figuras/experimentais/GEX-07.png) e [GEX-08 — Sucesso](figuras/experimentais/GEX-08.png).

Os pontos dos gráficos representam observações existentes; não são curvas ajustadas. O gráfico de construção contém uma observação por N. Com uma seed e um mapa, não é possível estimar probabilidade geral de sucesso nem afirmar qual N ou algoritmo será melhor em outros mapas.

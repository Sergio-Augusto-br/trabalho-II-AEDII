# Protocolo experimental aprovado — Etapa 14

Autorização do usuário nesta conversa: executar as etapas restantes do `ROADMAP.md`; confirmação explícita da seed 101 e dos parâmetros abaixo. O PDF do professor exige variar N em 50, 100, 200 e 500 (seção 16). Não exige bateria complementar. A influência de K (seção 18, questões h–j) será discutida conceitualmente, sem experimentos adicionais.

| Parâmetro | Valor aprovado |
| --- | --- |
| Ambiente | 100 × 100 |
| Seed | 101, atribuída ao grupo |
| Obstáculos | 10 retângulos, dimensões de 8 a 20 |
| Origem S | (5, 5) |
| Destino G | (95, 95) |
| K | 5 |
| N | 50, 100, 200, 500 |
| Construções do PRM | 1 por N |
| Repetições temporais | 5 por algoritmo e grafo |
| Algoritmos | BFS, DFS e Dijkstra, nessa ordem, sobre o mesmo grafo por N |
| Complementares | Nenhum |

O mapa deve ser gerado uma vez com seed 101 e reutilizado. A amostragem do PRM usa gerador independente, mantendo o prefixo dos pontos ao crescer N. Cada algoritmo terá estado de exploração próprio. Medir construção e cada busca com `perf_counter_ns`, sem incluir geração do mapa, renderização, impressão ou exportação. Registrar todas as cinco medições, sem inferir variabilidade entre mapas a partir delas; resumir tempos por mediana e intervalo mínimo–máximo. Contagens e distâncias do grafo devem coincidir entre repetições da mesma configuração.

Executar em `.venv` neste ambiente Linux x86_64, Python 3.14.7, Matplotlib 3.11.2, NumPy 2.5.5, CPU Intel Core i5-13420H. Registrar versões e data de execução no resultado; manter backend gráfico não interativo. Não apresentar os tempos como comparação universal de desempenho. Preservar PRMs desconectados e distâncias ausentes. Salvar dados brutos antes de produzir tabelas e gráficos.

O executor oficial deve exigir uma autorização explícita na chamada, separada da existência de função ou flag experimental. A confirmação deste protocolo fornece a autorização humana para esta execução; a proteção técnica deve continuar ativa para chamadas futuras.

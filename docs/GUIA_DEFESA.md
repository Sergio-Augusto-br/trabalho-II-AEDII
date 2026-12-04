# Roteiro para a defesa — Etapa 20

Este roteiro prepara a demonstração, mas a explicação oral e a participação de todos os integrantes dependem de ensaio humano. Use o [relatório acadêmico](RELATORIO_ACADEMICO.md), a [análise das questões](ANALISE_RESULTADOS.md) e os [dados oficiais preservados](dados/oficial_seed_101/resultados_consolidados.csv).

## Explicação do sistema

1. **Mapa:** `Configuracao` fixa o ambiente 100 × 100; `gerar_mapa` usa `random.Random(seed)` e gera retângulos dentro dos limites, sem cobrir S ou G. `existe_caminho_fisico` verifica uma conexão aproximada por grade, independente do PRM. Mostre [`mapa.png`](figuras/entregaveis/mapa.png).
2. **Lista de adjacência:** `Grafo` mantém um dicionário de vértices e, para cada ID, um dicionário de vizinhos com pesos. `adicionar_aresta` grava as duas direções e conta uma aresta apenas uma vez. Mostre `src/grafo.py` e [`grafo.json`](dados/oficial_seed_101/N_100_K_5/grafo.json).
3. **PRM:** `gerar_amostras` aceita N pontos livres distintos; `identificar_vizinhos_mais_proximos` ordena candidatos por distância; `construir_arestas` verifica colisão e insere conexões livres. S e G completam N+2 vértices. Mostre [`prm.png`](figuras/entregaveis/prm.png).
4. **Colisão:** `segmento_intersecta_retangulo` usa interseção geométrica de segmento com retângulo, incluindo toque ou tangência; `segmento_livre` rejeita a aresta se algum obstáculo for atingido. Mostre `src/geometria.py` e os testes de borda em `tests/test_geometria.py`.
5. **BFS:** `busca_em_largura` usa fila FIFO; o primeiro caminho encontrado até G minimiza a quantidade de arestas. Vértices são contados ao sair da fila pela primeira vez. Mostre [`bfs.png`](figuras/entregaveis/bfs.png).
6. **DFS:** `busca_em_profundidade` usa pilha LIFO; vizinhos são empilhados em ordem inversa para manter desempate determinístico. Encontra um caminho, sem garantir mínimo. Mostre [`dfs.png`](figuras/entregaveis/dfs.png).
7. **Dijkstra:** usa heap mínimo e relaxamento quando encontra custo acumulado menor. Minimiza a soma dos pesos, que são distâncias euclidianas. Mostre [`dijkstra.png`](figuras/entregaveis/dijkstra.png).

## Demonstração controlada

Execute na raiz do projeto, com a `.venv` ativa. Os comandos abaixo usam grafos pequenos de demonstração e não alteram a bateria oficial.

```bash
python main.py --seed 101 --n 3 --k 2 --obstacles 0 --algorithm all
python main.py --seed 101 --n 6 --k 2 --obstacles 0 --algorithm all
python main.py --seed 101 --n 6 --k 4 --obstacles 0 --algorithm all
python main.py --seed 102 --n 6 --k 4 --obstacles 0 --start 10 10 --goal 80 80 --algorithm all
```

O primeiro comando foi verificado nesta preparação: V=5, E=6, BFS e Dijkstra encontraram caminho de 2 arestas e distância 131,222; DFS encontrou 4 arestas e distância 150,407. Tempos de demonstração variam e não integram os resultados oficiais.

Para comparar uma saída visual sem alterar os dados oficiais, use `--visualize` com N pequeno, se houver backend interativo. Em ambiente sem janela, use `--export` e confira os PNGs no diretório de desenvolvimento.

## Interpretação e perguntas prováveis

- **Por que V=N+2?** As amostras livres são acrescidas de S e G.
- **Por que grau médio pode superar K?** Uma conexão é tentada quando qualquer extremo escolhe o outro entre seus K candidatos.
- **Por que o mapa pode ter caminho e o PRM não?** A amostragem e o conjunto limitado de arestas podem omitir uma passagem física.
- **BFS acha a menor distância?** Não: minimiza arestas. Em N=50, BFS usou 11 arestas e 193,266 unidades; Dijkstra usou 12 arestas e 190,156 unidades.
- **Mais amostras sempre melhoram a rota?** Não neste protocolo: a distância de Dijkstra subiu de 158,344 em N=200 para 161,042 em N=500, com K fixo.
- **Quem visitou mais vértices?** Depende do grafo e da ordem de exploração. DFS visitou mais em N=50; BFS visitou mais nos outros três grafos.
- **Qual a influência de K?** Afeta a quantidade de candidatos e a conectividade, mas K não foi variado na bateria obrigatória; esta resposta é conceitual.
- **O que as cinco repetições medem?** Variação temporal das buscas no mesmo grafo, não diversidade entre mapas.

## Verificação dos entregáveis

| Exigência do PDF | Arquivo |
| --- | --- |
| Código-fonte | `main.py`, `src/`, `tests/` |
| README com integrantes, seed, dependências e execução | `README.md` |
| Relatório com metodologia, resultados, discussão e conclusões | `docs/RELATORIO_ACADEMICO.md` |
| Mapa, PRM, BFS e DFS | `docs/figuras/entregaveis/` |
| Tabelas, gráficos e questões | `docs/ANALISE_RESULTADOS.md`, `docs/figuras/experimentais/` |
| Dados para conferência | `docs/dados/oficial_seed_101/` |

Pendência humana: cada integrante deve ensaiar a explicação de funções e a interpretação dos resultados antes da defesa. A bateria contém somente uma seed e um mapa; não extrapole suas conclusões para todos os ambientes.

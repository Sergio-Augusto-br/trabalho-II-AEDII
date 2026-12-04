# Planejamento de Caminhos para Robôs Móveis

Simulador acadêmico de planejamento de caminhos em um ambiente bidimensional, utilizando grafos, **PRM simplificado (Probabilistic Roadmap)** e os algoritmos **BFS, DFS e Dijkstra**.

## Contexto acadêmico

- **Instituição:** Universidade Federal do Amazonas (UFAM)
- **Unidade:** Instituto de Ciências Exatas e Tecnologia (ICET)
- **Curso:** Engenharia de Software
- **Disciplina:** Algoritmos e Estruturas de Dados II
- **Atividade:** Trabalho Prático II

### Integrantes

| Nome | Matrícula |
| --- | --- |
| Jhonatan Gonzaga | 22552010 |
| Rodrigo Torres Rodrigues | 22550444 |
| Sérgio Augusto Simões da Silva | 22551470 |

## Objetivo

Aplicar estruturas de grafos e algoritmos de busca ao problema de encontrar caminhos livres de obstáculos entre uma origem e um destino. O projeto permite comparar a exploração, a conectividade, o comprimento dos caminhos e o custo computacional das buscas sob condições equivalentes.

O simulador representa o robô como um ponto em um espaço cartesiano contínuo. Não controla um robô físico.

## Funcionalidades

- Geração automática e reproduzível de mapas com obstáculos retangulares.
- Validação da conectividade física do ambiente por grade auxiliar.
- Configuração da seed, origem, destino, quantidade de obstáculos, N e K.
- Construção de PRM com detecção geométrica de colisões.
- Grafo não direcionado e ponderado, implementado com lista de adjacência.
- Busca em largura (BFS), busca em profundidade (DFS) e Dijkstra.
- Visualização do mapa, grafo, exploração e caminhos encontrados.
- Animação da ordem de processamento dos vértices.
- Comparação dos algoritmos sobre o mesmo grafo.
- Exportação de figuras PNG, métricas CSV e dados JSON.
- Planejamento experimental e execução de baterias reduzidas de desenvolvimento.
- Interface de linha de comando e menu interativo.

## Tecnologias

| Tecnologia | Aplicação |
| --- | --- |
| Python 3 | Implementação do simulador |
| Matplotlib | Visualização, animação e gráficos |
| `random`, `math` | Amostragem e operações geométricas |
| `collections.deque`, `heapq` | Fronteiras das buscas |
| `argparse` | Interface de linha de comando |
| `time`, `statistics` | Medições e estatísticas |
| `json`, `csv`, `pathlib` | Exportação |
| `unittest` | Testes automatizados |

As estruturas de grafo e os algoritmos de PRM e busca são implementados no próprio projeto, sem bibliotecas prontas de planejamento de caminhos.

## Instalação

Pré-requisitos: Python 3, `venv` e `pip`. Esta versão foi validada com Python 3.14.7; `requirements.txt` fixa Matplotlib 3.11.2 e NumPy 2.5.5, importado diretamente pela animação.

Após baixar ou clonar o repositório, abra um terminal na raiz do projeto. No Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Para verificar as dependências:

```bash
python -m pip check
```

## Utilização

### Menu interativo

```bash
python main.py
```

O menu permite consultar e alterar parâmetros, gerar o mapa, construir o PRM, executar buscas, comparar resultados, visualizar figuras, animar a exploração e exportar os dados da sessão.

### Linha de comando

Consultar as opções disponíveis:

```bash
python main.py --help
```

Comparar os três algoritmos em um cenário reduzido:

```bash
python main.py --seed 7 --n 12 --k 5 --obstacles 1 --algorithm all --visualize
```

Executar individualmente:

```bash
python main.py --seed 7 --n 12 --k 5 --obstacles 1 --algorithm bfs --visualize
python main.py --seed 7 --n 12 --k 5 --obstacles 1 --algorithm dfs --visualize
python main.py --seed 7 --n 12 --k 5 --obstacles 1 --algorithm dijkstra --visualize
```

Alterar origem e destino:

```bash
python main.py --seed 7 --n 12 --k 5 --start 10 10 --goal 80 50 --algorithm all
```

Animar a exploração:

```bash
python main.py --seed 7 --n 12 --k 5 --obstacles 1 --algorithm dijkstra --animate dijkstra
```

Exportar resultados sem abrir janelas:

```bash
python main.py --seed 7 --n 12 --k 5 --obstacles 1 --algorithm all --export
```

### Parâmetros

| Argumento | Descrição | Padrão |
| --- | --- | --- |
| `--seed` | Seed de geração | 101 (atribuída ao grupo) |
| `--n` | Número de pontos amostrados | 100 |
| `--k` | Número de vizinhos candidatos | 5 |
| `--obstacles` | Quantidade de obstáculos | 10 |
| `--start X Y` | Origem | (5, 5) |
| `--goal X Y` | Destino | (95, 95) |
| `--algorithm` | `bfs`, `dfs`, `dijkstra` ou `all` | Seleção explícita |
| `--visualize` | Exibe figuras | Desativado |
| `--animate` | Anima a busca indicada | Desativado |
| `--interactive` | Abre o menu | Automático sem argumentos |
| `--export` | `png`, `csv`, `json` ou `all` | Sem exportação |
| `--output` | Diretório-base de saída | `resultados/` |

Quando `--export` é informado sem formato, todos os formatos são exportados. As janelas gráficas requerem um backend interativo do Matplotlib; execuções sem visualização podem ser realizadas sem display.

## Funcionamento

```mermaid
flowchart TD
    A[Configuração] --> B[Geração de obstáculos]
    B --> C{Mapa fisicamente válido?}
    C -->|Não| B
    C -->|Sim| D[Amostragem de N pontos livres]
    D --> E[Inclusão de S e G]
    E --> F[Seleção dos K vizinhos mais próximos]
    F --> H[Verificação de colisões]
    H --> I[Grafo ponderado]
    I --> J[BFS]
    I --> L[DFS]
    I --> M[Dijkstra]
    J --> P[Métricas e caminhos]
    L --> P
    M --> P
    P --> Q[Visualização e exportação]
```

A geração do mapa possui limites de tentativas; se forem esgotados, a execução informa uma falha operacional.

### Ambiente e PRM

O ambiente possui dimensões fixas de 100 × 100 unidades cartesianas. Os obstáculos têm dimensões padrão entre 8 e 20 unidades e podem se sobrepor, mas não podem ocupar S ou G.

O PRM gera N pontos livres distintos e inclui os dois extremos, totalizando N + 2 vértices. Para cada vértice, seleciona os K vizinhos mais próximos pela distância euclidiana, com `1 ≤ K ≤ N + 1`. Uma aresta só é inserida se o segmento estiver livre de colisões, incluindo tangências com obstáculos.

O peso de cada aresta é a distância euclidiana:

$$
w(u,v)=\sqrt{(x_u-x_v)^2+(y_u-y_v)^2}
$$

A seleção dos vizinhos não precisa ser mútua; por isso, o grau de um vértice pode superar K. Um candidato rejeitado por colisão não é substituído por outro mais distante.

### Algoritmos de busca

| Algoritmo | Estrutura | Objetivo | Complexidade temporal |
| --- | --- | --- | --- |
| BFS | Fila FIFO | Menor quantidade de arestas | O(V + E) |
| DFS | Pilha LIFO | Encontrar um caminho válido | O(V + E) |
| Dijkstra | Heap mínimo | Menor soma de pesos | O((V + E) log V) |

V representa o número de vértices e E o número de arestas. As complexidades referem-se às buscas, sem incluir a construção do PRM.

BFS não garante a menor distância geométrica; DFS não garante otimalidade; Dijkstra encontra o menor custo entre os caminhos existentes no grafo, não necessariamente no espaço contínuo.

As buscas mantêm estados independentes e compartilham a mesma estrutura de grafo. Um PRM desconectado é preservado, mesmo quando o mapa admite um caminho físico.

## Métricas

| Categoria | Indicadores |
| --- | --- |
| Grafo | Vértices, arestas e grau médio (2E/V) |
| Exploração | Sucesso, ordem e quantidade de vértices visitados |
| Caminho | Sequência de vértices, número de vértices e arestas, distância total |
| Desempenho | Tempo de construção do PRM e tempo de busca |

Os tempos são registrados com `time.perf_counter_ns()` e apresentados também em milissegundos. A medição da construção inclui a validação final do PRM, mas não a geração do mapa. A medição da busca inclui a reconstrução do caminho, mas não a visualização ou exportação.

Quando não há caminho, a distância é indisponível (`null` no JSON e campo vazio no CSV), e não zero.

## Visualização

| Elemento | Cor |
| --- | --- |
| Obstáculos | `#1E293B` |
| Arestas | `#94A3B8` |
| Vértices amostrados | `#64748B` |
| Vértices visitados | `#EAB308` |
| Origem S | `#DC2626` |
| Destino G | `#16A34A` |
| Caminho BFS | `#2563EB` |
| Caminho DFS | `#9333EA` |
| Caminho Dijkstra | `#0D9488` |

As figuras utilizam escala cartesiana 1:1. A animação representa a ordem de exploração registrada pela busca, não o deslocamento físico do robô.

## Estrutura do projeto

```text
.
├── src/
│   ├── configuracao.py   # Parâmetros e validação
│   ├── geometria.py      # Pontos, retângulos e colisões
│   ├── mapa.py           # Geração e validação do ambiente
│   ├── grafo.py          # Lista de adjacência ponderada
│   ├── prm.py            # Amostragem e construção do roadmap
│   ├── fronteiras.py     # Fila, pilha e fila de prioridade
│   ├── buscas.py         # BFS, DFS e Dijkstra
│   ├── metricas.py       # Contagens, distâncias e tempos
│   ├── visualizacao.py   # Figuras e animações
│   ├── exportacao.py     # PNG, CSV e JSON
│   └── experimentos.py   # Planejamento, baterias reduzidas e execução oficial autorizada
├── tests/               # Testes unitários e integrados
├── docs/                # Documentação complementar
├── resultados/          # Saídas locais
├── main.py              # CLI e sessão interativa
├── requirements.txt
├── README.md
├── PROJETO.md
├── ROADMAP.md
├── AGENTS.md
└── .gitignore
```

## Exportação

As execuções comuns geram diretórios exclusivos em `resultados/desenvolvimento/seed_<seed>/N_<n>_K_<k>/execucao_<número>/`.

| Arquivo | Conteúdo |
| --- | --- |
| `configuracao.json` | Parâmetros da execução |
| `mapa.json` | Ambiente, obstáculos, origem e destino |
| `grafo.json` | Vértices, arestas e pesos |
| `buscas.json` | Caminhos, exploração e métricas |
| `metricas.csv` | Uma linha por busca executada |
| `mapa.png`, `prm.png` | Representações do ambiente e do grafo |
| `bfs.png`, `dfs.png`, `dijkstra.png` | Buscas executadas |
| `comparacao.png` | Comparação quando os três resultados existem |

Os PNGs são exportados a 300 DPI. Arquivos existentes não são sobrescritos. A pasta `resultados/` é ignorada pelo Git, exceto `.gitkeep`.

## Resultados e entregáveis acadêmicos

A seed **101** foi confirmada como a seed do grupo. O [protocolo experimental](docs/PROTOCOLO_EXPERIMENTAL.md) fixa mapa 100 × 100, dez obstáculos, S=(5,5), G=(95,95), K=5 e N=50, 100, 200 e 500. A [bateria oficial](docs/RESULTADOS_ETAPA15.md) foi executada após autorização do usuário, com um PRM e cinco medições de cada busca por N; terminou sem falhas operacionais. Os dados brutos locais estão em `resultados/experimentos_oficiais/baterias/oficial_seed_101_001/`, pasta ignorada pelo Git. Uma [cópia versionada dos dados essenciais](docs/dados/oficial_seed_101/resultados_consolidados.csv) preserva o CSV completo, protocolo, mapa, estado, quatro grafos e uma busca por N. A API exige uma frase de autorização explícita e confere os parâmetros aprovados; o menu e a CLI não oferecem execução oficial automática.

- [Relatório acadêmico](docs/RELATORIO_ACADEMICO.md) e [análise detalhada das dez questões do professor](docs/ANALISE_RESULTADOS.md).
- [Mapa](docs/figuras/entregaveis/mapa.png), [PRM](docs/figuras/entregaveis/prm.png), [caminho BFS](docs/figuras/entregaveis/bfs.png), [caminho DFS](docs/figuras/entregaveis/dfs.png) e [caminho Dijkstra](docs/figuras/entregaveis/dijkstra.png), para N=100. As figuras foram reconstruídas deterministicamente e comparadas com mapa, grafo, caminhos e visitas da coleta oficial.
- Oito gráficos experimentais em [`docs/figuras/experimentais/`](docs/figuras/experimentais/GEX-01.png).
- [Roteiro para a defesa](docs/GUIA_DEFESA.md), com explicação dos módulos, demonstração controlada e conferência dos entregáveis.

Limitações: a grade auxiliar de resolução 1 pode rejeitar corredores contínuos estreitos; o PRM pode permanecer desconectado apesar de existir passagem física. O modelo trata o robô como ponto. Uma seed e um mapa não permitem estimar a taxa de sucesso em ambientes diferentes. As cinco repetições medem variação temporal no mesmo grafo; houve somente uma construção por N. A abertura de janelas depende de backend gráfico disponível.

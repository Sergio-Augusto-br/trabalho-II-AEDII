# AGENTS.md — Instruções para o agente de desenvolvimento

## 1. Contexto

Este repositório contém o Trabalho Prático II da disciplina de Algoritmos e Estruturas de Dados II do curso de Engenharia de Software do ICET/UFAM.

O objetivo é implementar um simulador de planejamento de caminhos utilizando grafos, PRM simplificado, BFS, DFS e Dijkstra.

O projeto possui finalidade acadêmica e didática.

## 2. Documentos de referência

Antes de implementar qualquer funcionalidade, consultar:

1. Trabalho_Prático_II___AED_II.pdf, quando disponível.
2. PROJETO.md.
3. ROADMAP.md.
4. README.md, quando existente.

As exigências acadêmicas do professor e as decisões explícitas do usuário deverão ser respeitadas.

Em caso de conflito, comunicar a divergência antes de prosseguir.

## 3. Regra crítica: bloqueio experimental

**É EXPRESSAMENTE PROIBIDO EXECUTAR OS EXPERIMENTOS OFICIAIS SEM AUTORIZAÇÃO DO USUÁRIO.**

Durante o desenvolvimento, é permitido:

- Executar testes unitários.
- Executar testes de integração.
- Utilizar grafos pequenos e controlados.
- Gerar mapas de desenvolvimento.
- Verificar visualizações.
- Testar a exportação utilizando dados de teste.
- Implementar os mecanismos de automatização experimental.

Durante o desenvolvimento, é proibido:

- Executar a bateria oficial com N = 50, 100, 200 e 500 para coleta de resultados acadêmicos.
- Produzir tabelas experimentais oficiais.
- Produzir gráficos experimentais oficiais.
- Apresentar resultados de desenvolvimento como resultados científicos.
- Inventar métricas ou resultados.
- Iniciar experimentos complementares sem aprovação.

O modo experimental deverá permanecer protegido por um mecanismo explícito de autorização.

A existência de uma função ou argumento experimental não representa autorização para executá-lo.

## 4. Ponto de controle obrigatório

Após concluir a implementação e a validação do sistema, interromper o desenvolvimento e apresentar:

1. Funcionalidades implementadas.
2. Requisitos atendidos.
3. Resultado dos testes.
4. Pendências identificadas.
5. Limitações conhecidas.
6. Proposta de protocolo experimental.

Emitir a seguinte mensagem:

"Implementação e validação concluídas. Chegamos à fase dos experimentos oficiais. Aguardo sua autorização para prosseguir."

Não iniciar os experimentos automaticamente.

## 5. Tecnologias obrigatórias

- Python 3.
- Matplotlib.
- Interface CLI.
- Lista de adjacência implementada no projeto.
- unittest.
- Exportação PNG, CSV e JSON.

Não alterar a stack tecnológica sem autorização.

## 6. Restrições de implementação

Não utilizar bibliotecas prontas para substituir:

- Grafos.
- BFS.
- DFS.
- Dijkstra.
- PRM.
- Planejamento de caminhos.
- Operações principais de conectividade.

Não utilizar NetworkX, igraph, OMPL ou equivalentes para implementar o núcleo do projeto.

Estruturas auxiliares da biblioteca padrão, como collections.deque e heapq, poderão ser utilizadas.

A lógica dos algoritmos deverá ser implementada e explicada no código do projeto.

Não copiar integralmente implementações externas.

Referências externas deverão ser identificadas quando influenciarem diretamente a implementação.

## 7. Desenvolvimento incremental

Implementar somente a etapa solicitada pelo usuário.

Não antecipar etapas do ROADMAP.md.

Para cada etapa:

1. Inspecionar o estado atual do repositório.
2. Identificar os requisitos relacionados.
3. Apresentar um plano breve.
4. Implementar as funcionalidades autorizadas.
5. Criar ou atualizar os testes.
6. Executar os testes pertinentes.
7. Corrigir problemas introduzidos.
8. Atualizar a documentação.
9. Apresentar um resumo das alterações.
10. Aguardar orientação para a próxima etapa.

Não declarar uma etapa concluída sem evidências de validação.

## 8. Padrões de código

- Seguir PEP 8.
- Utilizar nomes descritivos em português, preservando siglas e nomes técnicos.
- Utilizar snake_case para funções e variáveis.
- Utilizar PascalCase para classes.
- Utilizar type hints.
- Utilizar docstrings nas funções e classes relevantes.
- Evitar duplicação.
- Evitar dependências desnecessárias.
- Separar lógica de domínio, interface e visualização.
- Evitar complexidade arquitetural incompatível com um trabalho acadêmico.

Os comentários devem explicar decisões, invariantes e algoritmos, não apenas repetir instruções do código.

## 9. Arquitetura

Preservar os módulos definidos em PROJETO.md.

O núcleo de geração de mapas, grafos, PRM e buscas não deverá depender do Matplotlib.

A visualização deverá consumir os resultados produzidos pelo núcleo.

A interface CLI deverá coordenar os módulos, sem concentrar toda a lógica em main.py.

Os experimentos deverão reutilizar as mesmas implementações utilizadas pelo modo normal.

## 10. Reprodutibilidade

Utilizar instâncias locais de random.Random.

Manter a geração do mapa independente da amostragem do PRM.

Garantir ordem determinística de processamento e desempate entre vizinhos.

Não utilizar estados aleatórios globais que comprometam a reprodução.

Registrar a configuração utilizada nos resultados exportados.

## 11. Integridade do ambiente

Validar:

- Limites do ambiente.
- Dimensões dos obstáculos.
- Posições S e G.
- Ausência de obstáculos sobre S e G.
- Existência de caminho físico conforme o método de validação adotado.

O método de validação física deverá ser independente da conectividade do PRM.

Evitar ciclos infinitos na geração de mapas e amostras.

Definir limites de tentativas e mensagens de erro claras.

## 12. Integridade do grafo

Garantir:

- Identificadores únicos.
- Coordenadas válidas.
- Ausência de laços.
- Ausência de arestas duplicadas.
- Reciprocidade das conexões.
- Pesos euclidianos.
- Ausência de colisões.
- Lista de adjacência consistente.

Contabilizar cada aresta não direcionada apenas uma vez.

Não reconstruir o grafo somente porque uma busca não encontrou caminho.

## 13. Algoritmos de busca

BFS deverá utilizar uma fila FIFO.

DFS deverá utilizar uma pilha LIFO ou implementação recursiva equivalente.

Dijkstra deverá utilizar relaxamento de arestas e seleção por menor custo acumulado.

Todos os algoritmos deverão:

- Receber o mesmo grafo para comparação.
- Manter estados de exploração independentes.
- Registrar a ordem de visita.
- Reconstruir o caminho por predecessores.
- Informar sucesso ou ausência de solução.
- Preservar a estrutura original do grafo.

Definir claramente o significado de vértice visitado.

Adotar uma convenção consistente de contagem entre os algoritmos.

Não confundir menor número de arestas com menor distância geométrica.

## 14. Métricas

Utilizar time.perf_counter ou equivalente.

Medir separadamente:

- Construção do grafo.
- Execução de cada busca.

Não incluir no tempo de busca:

- Renderização gráfica.
- Exportação de arquivos.
- Impressão de resultados.
- Espera por interação do usuário.

Quando não houver caminho, registrar a ausência de solução sem atribuir custo zero.

## 15. Visualização

Utilizar Matplotlib.

Representar:

- Ambiente livre.
- Obstáculos.
- Origem e destino.
- Vértices.
- Arestas.
- Vértices explorados.
- Caminhos encontrados.

Preservar proporções espaciais.

Não desenhar caminhos ou arestas que não existam no grafo.

Não produzir visualizações fictícias como resultados reais.

Animações são opcionais e não devem atrasar o atendimento aos requisitos principais.

## 16. Testes

Utilizar unittest.

Comando padrão:

    python -m unittest discover -s tests -v

Os testes deverão verificar:

- Reprodutibilidade.
- Validação de coordenadas.
- Colisões.
- Geração de obstáculos.
- Conectividade física.
- Construção do PRM.
- Integridade da lista de adjacência.
- BFS.
- DFS.
- Dijkstra.
- Grafos desconectados.
- Reconstrução de caminhos.
- Métricas.
- Exportação.
- Integração dos módulos.

Utilizar casos determinísticos sempre que possível.

Os testes não devem depender de janelas gráficas interativas.

Utilizar backend não interativo do Matplotlib quando necessário.

Testes do mecanismo experimental deverão utilizar casos reduzidos, dados de teste e diretórios temporários.

## 17. Segurança e organização do repositório

Não excluir arquivos existentes sem autorização.

Não sobrescrever alterações do usuário.

Não executar operações destrutivas.

Não modificar arquivos fora do escopo da tarefa.

Não criar commits ou enviar alterações ao repositório remoto sem autorização.

Manter no .gitignore:

- .venv/
- __pycache__/
- *.pyc
- Arquivos temporários.
- Resultados de desenvolvimento não destinados ao versionamento.

## 18. Comunicação

Ao finalizar cada etapa, informar:

- O que foi implementado.
- Arquivos criados ou modificados.
- Requisitos atendidos.
- Testes executados.
- Resultados dos testes.
- Problemas ou limitações.
- Próxima etapa recomendada.

Não ocultar falhas.

Não declarar que testes passaram sem executá-los.

Não afirmar que uma funcionalidade está pronta quando ainda existem pendências relevantes.

## 19. Prioridade acadêmica

Priorizar:

1. Correção dos algoritmos.
2. Atendimento às exigências do professor.
3. Compreensão do código pelos integrantes.
4. Reprodutibilidade.
5. Qualidade das visualizações.
6. Automatização.

Evitar funcionalidades que não contribuam para os objetivos acadêmicos.

## 20. Estado inicial

- Planejamento técnico: aprovado.
- Implementação: não iniciada.
- Validação: pendente.
- Experimentos oficiais: bloqueados.
- Relatório experimental: pendente.

## 21. Referências técnicas e científicas aprovadas

Estas fontes orientam a implementação autoral futura; as exigências do PDF do professor têm prioridade para o PRM. Não copiar integralmente implementações externas.

- BFS e DFS: [CS50 AI — Lecture 0: Search](https://cs50.harvard.edu/ai/notes/0/) e [exemplo `maze.py`](https://cdn.cs50.net/ai/2020/spring/lectures/0/src0/maze.py). Referência conceitual para `Node`, `StackFrontier`, `QueueFrontier`, exploração e reconstrução de caminhos.
- Dijkstra e PRM: [repositório PythonRobotics](https://github.com/AtsushiSakai/PythonRobotics), [implementação de PRM](https://github.com/AtsushiSakai/PythonRobotics/blob/master/PathPlanning/ProbabilisticRoadMap/probabilistic_road_map.py) e [documentação do PRM](https://atsushisakai.github.io/PythonRobotics/modules/5_path_planning/prm_planner/prm_planner.html).
- Fila de prioridade: [documentação de `heapq`](https://docs.python.org/3/library/heapq.html).
- Dijkstra, E. W. (1959): [A note on two problems in connexion with graphs](https://doi.org/10.1007/BF01386390).
- Kavraki et al. (1996): [Probabilistic roadmaps for path planning in high-dimensional configuration spaces](https://doi.org/10.1109/70.508439).
- Sakai et al. (2018): [PythonRobotics: a Python code collection of robotics algorithms](https://arxiv.org/abs/1808.10703).

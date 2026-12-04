# ROADMAP — Trabalho Prático II de AED II

## 1. Objetivo

Organizar o desenvolvimento incremental do simulador de planejamento de caminhos, estabelecendo tarefas, dependências e critérios de aceite.

## 2. Estado geral

- [x] Definição da stack tecnológica.
- [x] Definição dos requisitos.
- [x] Planejamento da arquitetura.
- [x] Preparação do ambiente.
- [x] Implementação.
- [x] Validação.
- [x] Autorização experimental.
- [x] Experimentação.
- [x] Relatório.
- [ ] Entrega ao professor e defesa presencial (dependem dos integrantes).

## FASE 1 — Preparação

### Etapa 01 — Ambiente de desenvolvimento

Tarefas:

- [x] Verificar a versão do Python.
- [x] Criar ambiente virtual .venv.
- [x] Criar estrutura de diretórios.
- [x] Criar requirements.txt.
- [x] Instalar Matplotlib.
- [x] Configurar .gitignore.
- [x] Criar README inicial.
- [x] Verificar a execução do Python.
- [x] Verificar a execução do unittest.

Verificação da Etapa 01: Python 3.12.3 e Matplotlib 3.11.2 funcionaram no ambiente virtual; `pip check` não encontrou dependências quebradas. A descoberta `unittest` executou e encontrou 0 testes (código de saída 5), pois os arquivos de teste ainda são reservados para etapas futuras. Isso não constitui validação funcional do simulador.

Critérios de aceite:

- Ambiente virtual funcional.
- Dependências instaladas.
- Estrutura de pastas organizada.
- Nenhum algoritmo implementado antecipadamente.

## FASE 2 — Implementação

### Etapa 02 — Configuração e geometria

Arquivos principais:

- src/configuracao.py
- src/geometria.py

Tarefas:

- [x] Definir configuração do ambiente.
- [x] Representar pontos e obstáculos.
- [x] Validar parâmetros.
- [x] Implementar distância euclidiana.
- [x] Implementar teste de ponto dentro de obstáculo.
- [x] Implementar teste de interseção segmento-retângulo.
- [x] Criar testes unitários.

Verificação da Etapa 02: 46 testes de configuração e geometria aprovados; compilação Python e `pip check` sem falhas. A checagem de S e G contra obstáculos gerados e a conectividade física pertencem à Etapa 03.

Critérios de aceite:

- Coordenadas inválidas são rejeitadas.
- Distâncias são calculadas corretamente.
- Segmentos que atravessam ou tocam obstáculos são rejeitados conforme a convenção documentada.
- Testes de casos geométricos passam.

### Etapa 03 — Geração e validação do mapa

Arquivos principais:

- src/mapa.py
- tests/test_mapa.py

Tarefas:

- [x] Implementar geração aleatória de obstáculos.
- [x] Utilizar seed configurável.
- [x] Impedir obstáculos sobre S e G.
- [x] Implementar validação física independente do PRM.
- [x] Implementar descarte de mapas inválidos.
- [x] Definir limite de tentativas.
- [x] Criar testes.

Verificação da Etapa 03: 78 testes aprovados no total, sendo 46 anteriores e 32 novos. Compilação Python e `pip check` sem falhas. A conectividade por grade é uma aproximação e pode rejeitar um mapa com caminho contínuo estreito.

Critérios de aceite:

- A mesma configuração reproduz o mapa.
- S e G estão em regiões livres.
- Mapas aceitos possuem um caminho válido segundo o método de validação.
- Mapas bloqueados são rejeitados.
- A geração não entra em ciclo infinito.

### Etapa 04 — Estrutura de grafos

Arquivos principais:

- src/grafo.py
- tests/test_grafo.py

Tarefas:

- [x] Implementar representação de vértices.
- [x] Implementar lista de adjacência.
- [x] Implementar inserção de arestas.
- [x] Implementar conexões recíprocas.
- [x] Implementar consulta de vizinhos.
- [x] Implementar contagem de vértices.
- [x] Implementar contagem de arestas.
- [x] Impedir duplicações e laços.
- [x] Criar testes.

Critérios de aceite:

- Grafo não direcionado e ponderado.
- Arestas armazenadas nos dois sentidos.
- Contagem correta das arestas.
- Nenhuma biblioteca pronta de grafos utilizada.

### Etapa 05 — PRM simplificado

Arquivos principais:

- src/prm.py
- tests/test_prm.py

Dependências: etapas 02, 03 e 04.

Tarefas:

- [x] Gerar N amostras livres.
- [x] Garantir amostras únicas.
- [x] Adicionar S e G.
- [x] Calcular distâncias entre vértices.
- [x] Identificar K vizinhos mais próximos.
- [x] Verificar colisões.
- [x] Construir as arestas.
- [x] Garantir reprodutibilidade.
- [x] Criar testes.

Critérios de aceite:

- Grafo possui N + 2 vértices para S e G distintos.
- Nenhum vértice ocupa obstáculos.
- Nenhuma aresta atravessa obstáculos.
- Mesma configuração reproduz o mesmo grafo.
- Grafos desconectados são preservados.

### Etapa 06 — Algoritmos de busca

Arquivos principais:

- src/fronteiras.py
- src/buscas.py
- tests/test_fronteiras.py
- tests/test_buscas.py

Tarefas:

- [x] Implementar fila FIFO.
- [x] Implementar pilha LIFO.
- [x] Implementar BFS.
- [x] Implementar DFS.
- [x] Implementar fila de prioridade.
- [x] Implementar Dijkstra.
- [x] Registrar ordem de visita.
- [x] Registrar predecessores.
- [x] Reconstruir caminhos.
- [x] Tratar ausência de solução.
- [x] Criar testes.

Critérios de aceite:

- BFS encontra o caminho com menor número de arestas em grafos de teste.
- DFS encontra caminhos válidos.
- Dijkstra encontra o caminho de menor custo.
- Todos identificam corretamente a ausência de caminho.
- O grafo permanece inalterado.

### Etapa 07 — Métricas

Arquivos principais:

- src/metricas.py
- tests/test_metricas.py

Tarefas:

- [x] Calcular número de vértices.
- [x] Calcular número de arestas.
- [x] Calcular grau médio.
- [x] Calcular vértices visitados.
- [x] Calcular tamanho do caminho.
- [x] Calcular distância total.
- [x] Medir tempo de construção.
- [x] Medir tempo das buscas.
- [x] Padronizar resultados sem solução.
- [x] Criar testes.

Critérios de aceite:

- Métricas consistentes com grafos conhecidos.
- Tempos de busca não incluem renderização.
- Ausência de caminho não é representada como custo zero.

### Etapa 08 — Visualização

Arquivo principal:

- src/visualizacao.py
- tests/test_visualizacao.py

Tarefas:

- [x] Desenhar ambiente.
- [x] Desenhar obstáculos.
- [x] Representar S e G.
- [x] Representar vértices.
- [x] Representar arestas.
- [x] Destacar vértices explorados.
- [x] Destacar caminhos.
- [x] Comparar algoritmos lado a lado.
- [x] Adicionar legendas.
- [x] Verificar proporção dos eixos.
- [x] Implementar exportação PNG (integrada na Etapa 10).

Critérios de aceite:

- Visualizações correspondem aos dados reais.
- Obstáculos e caminhos são distinguíveis.
- As figuras podem ser exportadas.
- Não existem conexões visualizadas que não pertençam ao grafo.

A animação da ordem de exploração foi autorizada e implementada nesta etapa. As figuras já podem ser salvas em PNG pelo consumidor com `Figure.savefig`; a exportação definitiva permanece na Etapa 10.

### Etapa 09 — Interface CLI

Arquivo principal:

- main.py

Tarefas:

- [x] Implementar argumentos com argparse.
- [x] Configurar seed.
- [x] Configurar N e K.
- [x] Configurar S e G.
- [x] Selecionar algoritmos.
- [x] Executar comparação.
- [x] Apresentar métricas no terminal.
- [x] Implementar ajuda.
- [x] Validar entradas.
- [x] Tratar erros.

Extensão proposta:

- [x] Implementar menu interativo.

Critérios de aceite:

- Usuário consegue controlar o programa pelo terminal.
- Alterações de parâmetros são aplicadas corretamente.
- Algoritmos compartilham o grafo na comparação.
- O modo experimental permanece bloqueado.

### Etapa 10 — Exportação

Arquivos principais:

- src/exportacao.py
- tests/test_exportacao.py

Tarefas:

- [x] Exportar mapas em JSON.
- [x] Exportar grafos em JSON.
- [x] Exportar métricas em CSV.
- [x] Organizar diretórios de saída.
- [x] Integrar exportação PNG.
- [x] Testar arquivos em diretórios temporários.

Critérios de aceite:

- Arquivos possuem formato válido.
- Configurações são identificáveis.
- Resultados sem solução são representados corretamente.
- Não são produzidos resultados experimentais oficiais.

### Etapa 11 — Automatização experimental

Arquivo principal:

- src/experimentos.py

Tarefas:

- [x] Implementar execução em lote.
- [x] Implementar configuração de valores de N.
- [x] Reutilizar o mesmo mapa em cada bateria.
- [x] Compartilhar o grafo entre os algoritmos.
- [x] Consolidar métricas.
- [x] Preparar geração de tabelas.
- [x] Preparar geração de gráficos.
- [x] Implementar bloqueio de execução experimental.
- [x] Testar com casos reduzidos.

Critérios de aceite:

- Mecanismo experimental funcional em testes controlados.
- Nenhuma bateria oficial executada.
- Nenhum resultado acadêmico produzido.
- Execução oficial protegida por autorização explícita.

## FASE 3 — Validação

### Etapa 12 — Testes integrados

- [x] Executar toda a suíte unittest.
- [x] Verificar geração de mapas.
- [x] Verificar integridade dos grafos.
- [x] Verificar colisões.
- [x] Verificar resultados das buscas.
- [x] Verificar reprodutibilidade.
- [x] Verificar interface CLI.
- [x] Verificar exportações.
- [x] Verificar bloqueio experimental.
- [x] Revisar falhas identificadas: nenhuma falha funcional após executar a suíte na `.venv` (271 testes aprovados); a dependência direta de NumPy foi declarada na Etapa 19.

Comando:

    python -m unittest discover -s tests -v

### Etapa 13 — Auditoria dos requisitos

- [x] Verificar RF01 até RF50.
- [x] Verificar RNF01 até RNF15.
- [x] Verificar RN01 até RN13.
- [x] Comparar o sistema com o PDF do professor.
- [x] Identificar funcionalidades ausentes.
- [x] Verificar dependências utilizadas.
- [x] Verificar documentação.
- [x] Verificar limitações.
- [x] Apresentar relatório de validação em `docs/RELATORIO_VALIDACAO_ETAPA13.md`.

## PONTO DE CONTROLE OBRIGATÓRIO

STATUS: PONTO DE CONTROLE CUMPRIDO; PROTOCOLO CONFIRMADO, PROTEÇÃO TÉCNICA IMPLEMENTADA E BATERIA OFICIAL EXECUTADA COM AUTORIZAÇÃO DO USUÁRIO.

Após a etapa 13, interromper o desenvolvimento e informar ao usuário:

"Implementação e validação concluídas. Chegamos à fase dos experimentos oficiais. Aguardo sua autorização para prosseguir."

Não executar as etapas seguintes automaticamente.

## FASE 4 — Experimentação

AUTORIZADA PELO USUÁRIO PARA O PROTOCOLO EM `docs/PROTOCOLO_EXPERIMENTAL.md`.

### Etapa 14 — Protocolo experimental

- [x] Confirmar a seed atribuída ao grupo: 101.
- [x] Confirmar mapa 100 × 100, S=(5,5), G=(95,95) e 10 obstáculos.
- [x] Confirmar K=5.
- [x] Confirmar N=50,100,200,500.
- [x] Definir cinco repetições temporais por busca e grafo.
- [x] Definir condições em `docs/PROTOCOLO_EXPERIMENTAL.md`.
- [x] Verificar complementares no PDF: nenhum obrigatório nem aprovado.
- [x] Obter autorização do usuário nesta conversa.

### Etapa 15 — Experimentos obrigatórios

Executar somente após aprovação.

STATUS: CONCLUÍDA. Coleta e verificação em `docs/RESULTADOS_ETAPA15.md`; dados brutos locais em `resultados/experimentos_oficiais/baterias/oficial_seed_101_001/`.

| Experimento | N | Algoritmos |
|---|---|---|
| EXP01-A | 50 | BFS, DFS e Dijkstra |
| EXP01-B | 100 | BFS, DFS e Dijkstra |
| EXP01-C | 200 | BFS, DFS e Dijkstra |
| EXP01-D | 500 | BFS, DFS e Dijkstra |

Manter fixos o mapa, a seed, K, S e G conforme protocolo aprovado.

Registrar:

- Vértices.
- Arestas.
- Grau médio.
- Sucesso.
- Vértices visitados.
- Vértices e arestas no caminho.
- Distância total.
- Tempo de construção.
- Tempo de busca.

### Etapa 16 — Experimentos complementares

Executar somente os experimentos aprovados.

STATUS: NÃO APLICÁVEL NESTE PROTOCOLO. O PDF exige apenas a variação de N; as questões sobre K serão respondidas conceitualmente na Etapa 17. Nenhuma bateria complementar foi aprovada ou executada.

Possibilidades:

- Variação de K.
- Variação de seed.
- Variação de S e G.
- Variação da quantidade de obstáculos.

### Etapa 17 — Análise dos resultados

- [x] Analisar conectividade.
- [x] Comparar BFS e DFS.
- [x] Comparar Dijkstra.
- [x] Investigar falhas do PRM (nenhuma observada; possibilidade discutida).
- [x] Analisar influência de N.
- [x] Analisar influência de K conceitualmente, sem bateria complementar.
- [x] Comparar número de arestas e distância.
- [x] Gerar tabelas em `docs/ANALISE_RESULTADOS.md`.
- [x] Gerar oito gráficos em `docs/figuras/experimentais/`.
- [x] Responder às questões do professor.

## FASE 5 — Entrega acadêmica

### Etapa 18 — Relatório

- [x] Introdução.
- [x] Descrição do problema.
- [x] Representação do grafo.
- [x] Implementação do PRM.
- [x] Implementação das buscas.
- [x] Metodologia experimental.
- [x] Tabelas e gráficos.
- [x] Discussão dos resultados.
- [x] Conclusões.

### Etapa 19 — Documentação final

- [x] Atualizar README.
- [x] Identificar integrantes.
- [x] Informar seed utilizada: 101.
- [x] Documentar dependências.
- [x] Documentar comandos.
- [x] Documentar arquitetura.
- [x] Documentar limitações.
- [x] Organizar resultados e figuras finais.

### Etapa 20 — Preparação da defesa

- [x] Preparar explicação da geração do mapa.
- [x] Preparar explicação da lista de adjacência.
- [x] Preparar explicação do PRM.
- [x] Preparar explicação da verificação de colisões.
- [x] Preparar explicação da BFS.
- [x] Preparar explicação da DFS.
- [x] Preparar explicação do Dijkstra.
- [x] Preparar demonstração de alteração de parâmetros.
- [x] Preparar interpretação dos resultados.
- [x] Verificar entregáveis e preservar dados essenciais em `docs/dados/`.

Roteiro em `docs/GUIA_DEFESA.md`. Ensaio oral e participação de todos os integrantes são pendências humanas.

## Regra de atualização

Cada tarefa deverá ser marcada como concluída somente após implementação e validação.

Não avançar automaticamente entre etapas sem orientação do usuário.

Não alterar o escopo aprovado sem comunicar a necessidade da alteração.

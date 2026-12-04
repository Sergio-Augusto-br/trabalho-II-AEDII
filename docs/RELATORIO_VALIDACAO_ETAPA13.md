# Relatório de validação — Etapa 13

Data da auditoria: 03/12/2026. Base: `Trabalho_Prático_II___AED_II.pdf` (cópia idêntica em `docs/`), `PROJETO.md`, `ROADMAP.md`, `README.md`, código e testes do repositório.

## Critério e evidência

**Atendido** significa que há implementação e evidência em teste local; **preparado** significa que o mecanismo existe, mas sua execução oficial está bloqueada; **pendente** significa que falta dado ou entregável. A suíte usa casos determinísticos e reduzidos. Ela não equivale à coleta experimental exigida pelo professor.

```text
Comando: .venv/bin/python -m unittest discover -s tests -v
Resultado: Ran 270 tests in 14.046s — OK
Dependências: .venv/bin/python -m pip check — No broken requirements found.
Ambiente validado: Python 3.14.7, Matplotlib 3.11.2, NumPy 2.5.5.
```

O comando `python -m unittest discover -s tests -v` fora da `.venv` executou 179 testes e falhou na importação de cinco módulos (`test_cli`, `test_experimentos`, `test_exportacao`, `test_integracao`, `test_visualizacao`) porque aquele interpretador não tinha Matplotlib. Isso é uma falha de ambiente, não um teste funcional reprovado. Nenhuma bateria oficial foi executada. Os testes experimentais usam N reduzido, mocks e diretórios temporários.

## RF01–RF50

| Requisitos | Situação | Evidência principal |
| --- | --- | --- |
| RF01 ambiente 100 × 100 | Atendido | `src/configuracao.py`, `src/mapa.py`; `tests/test_configuracao.py`, `tests/test_mapa.py` |
| RF02 obstáculos retangulares aleatórios | Atendido | `src/mapa.py:gerar_obstaculos`; `tests/test_mapa.py` |
| RF03 seed configurável | Atendido | `src/configuracao.py`, `main.py`; `tests/test_configuracao.py`, `tests/test_cli.py` |
| RF04 S e G configuráveis | Atendido | `src/configuracao.py`, `main.py`; `tests/test_configuracao.py` |
| RF05 validar S e G | Atendido | `src/configuracao.py`, `src/mapa.py`; `tests/test_configuracao.py`, `tests/test_mapa.py` |
| RF06 caminho físico | Atendido, por aproximação | `src/mapa.py:existe_caminho_fisico`; `tests/test_mapa.py` |
| RF07 descartar mapa inválido | Atendido, conforme RF06 | `src/mapa.py:gerar_mapa`; `tests/test_mapa.py` |
| RF08 N amostras livres | Atendido | `src/prm.py:gerar_amostras`; `tests/test_prm.py` |
| RF09 S e G no grafo | Atendido | `src/prm.py:construir_prm`; `tests/test_prm.py` |
| RF10 N configurável | Atendido | `src/configuracao.py`, `main.py`; `tests/test_configuracao.py` |
| RF11 K configurável | Atendido | `src/configuracao.py`, `main.py`; `tests/test_configuracao.py` |
| RF12 K vizinhos mais próximos | Atendido | `src/prm.py:identificar_vizinhos_mais_proximos`; `tests/test_prm.py` |
| RF13 colisão segmento/obstáculo | Atendido | `src/geometria.py:segmento_livre`; `tests/test_geometria.py` |
| RF14 somente arestas livres | Atendido | `src/prm.py:construir_arestas`, `validar_prm`; `tests/test_prm.py` |
| RF15 pesos euclidianos | Atendido | `src/grafo.py:adicionar_aresta`; `tests/test_grafo.py` |
| RF16 lista de adjacência | Atendido | `src/grafo.py:Grafo`; `tests/test_grafo.py` |
| RF17 BFS | Atendido | `src/buscas.py:busca_em_largura`; `tests/test_buscas.py` |
| RF18 DFS | Atendido | `src/buscas.py:busca_em_profundidade`; `tests/test_buscas.py` |
| RF19 Dijkstra | Atendido | `src/buscas.py:dijkstra`; `tests/test_buscas.py` |
| RF20 mesmo grafo | Atendido | `src/metricas.py:medir_todas_buscas`, `main.py:Sessao`; `tests/test_integracao.py` |
| RF21 ordem de visita | Atendido | `src/buscas.py:ResultadoBusca`; `tests/test_buscas.py` |
| RF22 quantidade visitada | Atendido | `src/buscas.py`, `src/metricas.py`; `tests/test_buscas.py` |
| RF23 predecessores | Atendido | `src/buscas.py:_reconstruir_caminho`; `tests/test_buscas.py` |
| RF24 vértices e arestas do caminho | Atendido | `src/buscas.py:_montar_resultado`; `tests/test_buscas.py` |
| RF25 distância total | Atendido | `src/buscas.py:_distancia_do_caminho`; `tests/test_buscas.py` |
| RF26 ausência de caminho | Atendido | `src/buscas.py`, `src/metricas.py`; `tests/test_buscas.py` |
| RF27 ambiente e obstáculos | Atendido | `src/visualizacao.py:visualizar_mapa`; `tests/test_visualizacao.py` |
| RF28 S e G | Atendido | `src/visualizacao.py`; `tests/test_visualizacao.py` |
| RF29 vértices PRM | Atendido | `src/visualizacao.py:visualizar_prm`; `tests/test_visualizacao.py` |
| RF30 arestas | Atendido | `src/visualizacao.py:visualizar_prm`; `tests/test_visualizacao.py` |
| RF31 explorados | Atendido | `src/visualizacao.py:visualizar_busca`; `tests/test_visualizacao.py` |
| RF32 caminhos | Atendido | `src/visualizacao.py:visualizar_busca`; `tests/test_visualizacao.py` |
| RF33 comparação visual | Atendido | `src/visualizacao.py:visualizar_comparacao`; `tests/test_visualizacao.py` |
| RF34 mapa, PRM e buscas separados | Atendido | `src/visualizacao.py`; `tests/test_visualizacao.py` |
| RF35 quantidade de vértices | Atendido | `src/metricas.py:calcular_metricas_grafo`; `tests/test_metricas.py` |
| RF36 quantidade de arestas | Atendido | `src/metricas.py:calcular_metricas_grafo`; `tests/test_metricas.py` |
| RF37 grau médio | Atendido | `src/grafo.py:grau_medio`; `tests/test_grafo.py` |
| RF38 tempo de construção | Atendido | `src/metricas.py:medir_construcao_prm`; `tests/test_metricas.py` |
| RF39 tempo das buscas | Atendido | `src/metricas.py:medir_busca`; `tests/test_metricas.py` |
| RF40 N = 50, 100, 200, 500 | Preparado | `src/experimentos.py:VALORES_N_OFICIAIS`, `planejar_experimentos`; execução oficial bloqueada |
| RF41 automatização | Preparado | `src/experimentos.py:executar_bateria_desenvolvimento`; `tests/test_experimentos.py` |
| RF42 tabelas | Preparado | `src/experimentos.py:consolidar_resultados`, `exportar_resultados_consolidados`; só dados de desenvolvimento |
| RF43 gráficos estatísticos | Preparado | `src/experimentos.py:gerar_graficos_experimentais`; só dados de desenvolvimento |
| RF44 configuração terminal | Atendido | `main.py:criar_parser`, menu; `tests/test_cli.py` |
| RF45 algoritmos individuais | Atendido | `main.py:Sessao.executar_busca`; `tests/test_cli.py` |
| RF46 todos sobre mesmo grafo | Atendido | `main.py:Sessao.executar_todas`; `tests/test_integracao.py` |
| RF47 PNG | Atendido | `src/exportacao.py:exportar_figuras`; `tests/test_exportacao.py` |
| RF48 CSV | Atendido | `src/exportacao.py:exportar_metricas_csv`; `tests/test_exportacao.py` |
| RF49 JSON | Atendido | `src/exportacao.py:exportar_configuracao`, `exportar_mapa`, `exportar_grafo`; `tests/test_exportacao.py` |
| RF50 organização dos arquivos | Atendido | `src/exportacao.py:_diretorio_exclusivo`; `tests/test_exportacao.py` |

## RNF01–RNF15

| Requisito | Situação | Evidência ou ressalva |
| --- | --- | --- |
| RNF01 Python 3 | Atendido | Código e suíte executados com Python 3.14.7 na `.venv` |
| RNF02 Matplotlib | Atendido | `src/visualizacao.py`, `requirements.txt` |
| RNF03 reprodutibilidade | Atendido | `random.Random` local em `src/mapa.py` e `src/prm.py`; `tests/test_integracao.py` |
| RNF04 arestas sem colisão | Atendido | `src/prm.py:validar_prm`; `tests/test_prm.py` |
| RNF05 reciprocidade | Atendido | `src/grafo.py:adicionar_aresta`, `validar_integridade`; `tests/test_grafo.py` |
| RNF06 grafo preservado | Atendido | Buscas usam estado local; `tests/test_buscas.py` |
| RNF07 modularidade | Atendido | Núcleo em `src/`, visualização e CLI separados |
| RNF08 nomes descritivos | Atendido | Inspeção dos módulos; identificadores de domínio em português |
| RNF09 unittest | Atendido | 270 testes aprovados |
| RNF10 entradas validadas | Atendido | `src/configuracao.py`, `main.py`; `tests/test_configuracao.py`, `tests/test_cli.py` |
| RNF11 medição isolada | Atendido | `src/metricas.py` usa `perf_counter_ns`; `tests/test_metricas.py` |
| RNF12 mensagens CLI | Atendido | `main.py` usa mensagens de erro e saída; `tests/test_cli.py` |
| RNF13 instalação e execução | Atendido, com ressalva | `README.md` contém comandos; a fórmula LaTeX da distância tem uma barra invertida extra |
| RNF14 núcleo autoral | Atendido | `src/grafo.py`, `src/prm.py`, `src/buscas.py`; sem NetworkX, igraph ou OMPL |
| RNF15 condições equivalentes | Preparado | `src/experimentos.py` reutiliza mapa/seed/K/S/G e grafo por comparação; protocolo oficial pendente |

## RN01–RN13

| Requisito | Situação | Evidência principal |
| --- | --- | --- |
| RN01 vértices dentro do ambiente | Atendido | `src/prm.py:validar_prm`; `tests/test_prm.py` |
| RN02 vértices fora de obstáculos | Atendido | `src/prm.py:gerar_amostras`, `validar_prm`; `tests/test_prm.py` |
| RN03 arestas sem obstáculos | Atendido | `src/prm.py:construir_arestas`, `validar_prm`; `tests/test_prm.py` |
| RN04 sem laços/duplicações | Atendido | `src/grafo.py:adicionar_aresta`; `tests/test_grafo.py` |
| RN05 pesos euclidianos | Atendido | `src/grafo.py:validar_integridade`; `tests/test_grafo.py` |
| RN06 S e G presentes | Atendido | `src/prm.py:construir_prm`; `tests/test_prm.py` |
| RN07 descartar mapas inválidos | Atendido, conforme grade | `src/mapa.py:gerar_mapa`; `tests/test_mapa.py` |
| RN08 preservar desconexos | Atendido | `src/prm.py:construir_prm`; `tests/test_prm.py`, `tests/test_buscas.py` |
| RN09 mesmo grafo | Atendido | `src/metricas.py:medir_todas_buscas`; `tests/test_integracao.py` |
| RN10 exploração independente | Atendido | `src/buscas.py`; `tests/test_buscas.py` |
| RN11 trocar algoritmo sem reconstruir | Atendido | `main.py:Sessao`; `tests/test_cli.py` |
| RN12 trocar N/K invalida PRM | Atendido | `main.py:Sessao.atualizar_configuracao`; `tests/test_integracao.py` |
| RN13 ausência de caminho válida | Atendido | `src/buscas.py`, `src/experimentos.py`; `tests/test_experimentos.py` |

## Confronto com o PDF do professor

- Seções 3–11: ambiente 100 × 100, obstáculos retangulares, seed, validação física, amostragem, K vizinhos, colisão, pesos euclidianos e lista de adjacência estão implementados. A validação por grade é permitida na seção 6; sua resposta negativa é aproximada.
- Seções 12–15: BFS e DFS no mesmo grafo, ordem e quantidade de visitas, predecessores, distância, comparação e visualização estão implementados. Dijkstra é **opcional no PDF** (seção 25) e **obrigatório no escopo interno** de `PROJETO.md` (RF19); está implementado e não substitui BFS/DFS.
- Seções 16–18: os campos e mecanismos de consolidação e gráficos existem. Faltam executar a bateria oficial, obter dados e responder às dez questões de análise. O bloqueio vem de `AGENTS.md` e `ROADMAP.md`; nenhum resultado reduzido deve ser tratado como científico.
- Seção 22: código, README e exportação de PNG existem. O relatório acadêmico com introdução, metodologia, resultados, discussão e conclusões, assim como as imagens finais de mapa, PRM, BFS e DFS, ainda são entregáveis futuros. O README lista integrantes e dependências, mas a seed 101 é provisória; falta registrar a seed atribuída ao grupo.
- Seção 23: a defesa é atividade posterior dos integrantes; o código oferece opções para alterar S, G, N, K e seed.

## Dependências, documentação e limitações

- `requirements.txt` fixa apenas `matplotlib==3.11.2`. O código de visualização importa `numpy` diretamente para arrays vazios da animação; NumPy está presente na `.venv` como dependência de Matplotlib, mas não declarado diretamente. Convém declarar ou remover esse import em uma etapa autorizada de correção/documentação.
- O README anuncia Python 3.12 como pré-requisito; a validação desta auditoria ocorreu com Python 3.14.7. Isso não demonstra compatibilidade testada com 3.12.
- A fórmula da distância em `README.md` usa `\\sqrt` em vez de `\sqrt`, prejudicando a renderização matemática.
- A grade física de resolução padrão 1 e quatro vizinhos pode rejeitar um mapa que tenha corredor contínuo estreito. O mapa gerado é validado independentemente do PRM. Um mapa fisicamente válido ainda pode produzir PRM desconexo.
- O PRM seleciona K candidatos antes das colisões, sem substituir os rejeitados; isso pode reduzir conectividade. N e K não garantem caminho, nem Dijkstra garante ótimo contínuo.
- Tempos curtos sofrem ruído de sistema. Repetições no mesmo mapa não são amostras independentes de mapas; a política estatística final e a seed oficial ainda dependem do protocolo.
- A suíte e os PNGs foram verificados sem janelas gráficas interativas. Abertura de janelas depende de backend/display e não foi validada nesta auditoria.

## Pendências e protocolo proposto

1. Confirmar a seed atribuída ao grupo e registrá-la no README antes dos resultados oficiais.
2. Definir K, S, G, mapa, valores de N, número de repetições e condições de execução; manter os parâmetros fixos entre comparações, variando N conforme o PDF.
3. Revisar a dependência direta de NumPy e a fórmula do README; verificar em ambiente instalado a partir de `requirements.txt`.
4. Após autorização expressa, habilitar a execução oficial protegida, repetir a suíte e então coletar N = 50, 100, 200 e 500 sobre o mesmo mapa. Registrar configuração, versões, tempos separados, falhas e ausência de caminho.
5. Produzir tabela, gráficos, imagens finais e relatório acadêmico; responder às dez questões da seção 18 do PDF. Experimentos complementares exigem aprovação própria.

**Conclusão:** a implementação normal e os mecanismos reduzidos de desenvolvimento passaram na validação local. RF40–RF43 e RNF15 estão preparados, mas a comprovação experimental e os entregáveis científicos permanecem pendentes por bloqueio explícito. A auditoria da Etapa 13 está concluída; a fase de experimentos oficiais continua bloqueada.

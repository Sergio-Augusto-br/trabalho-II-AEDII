# Guia de estudo: PRM no Trabalho Prático II de AED II

Este guia explica o **Probabilistic Roadmap (PRM) simplificado** exigido pelo [enunciado do professor](../Trabalho_Prático_II___AED_II.pdf), mostra sua implementação neste projeto e reúne o que é importante saber para demonstrá-lo e defendê-lo. O projeto usa um robô representado por um ponto em um mapa bidimensional de 100 × 100 unidades.

## A explicação em 30 segundos

> O PRM transforma o espaço livre do mapa em um grafo. Ele sorteia `N` pontos livres, acrescenta a origem `S` e o destino `G`, escolhe os `K` vizinhos mais próximos de cada vértice e só cria uma aresta quando o segmento entre os pontos não toca obstáculos. O grafo é não direcionado, tem pesos iguais às distâncias euclidianas e fica armazenado em uma lista de adjacência feita no projeto. **O PRM representa possibilidades de movimento; ele próprio não seleciona uma rota.**

![PRM construído para N=100 e K=5](figuras/entregaveis/prm.png)

*Figura: PRM da coleta registrada, com seed 101, `N=100` e `K=5`. As linhas são arestas disponíveis; nenhuma delas está destacada como caminho escolhido.*

## 1. Conceitos que você precisa distinguir

| Termo | Neste trabalho |
| --- | --- |
| Mapa | Ambiente 100 × 100 com regiões livres, obstáculos retangulares, `S` e `G`. |
| Amostra | Ponto sorteado no espaço livre. Há `N` amostras. |
| Vértice | Uma amostra, `S` ou `G`. Logo, **`V = N + 2`**. |
| Candidato a vizinho | Um dos `K` pontos geometricamente mais próximos de um vértice. Ainda não é uma aresta. |
| Aresta | Conexão reta entre dois vértices que passou no teste de colisão. |
| Peso | Comprimento euclidiano da aresta. |
| Lista de adjacência | Para cada ID de vértice, guarda seus vizinhos e os pesos das conexões. |
| Conectividade física | Existência de passagem no mapa, avaliada separadamente do PRM por uma grade auxiliar. |
| Conectividade do PRM | Existência de uma sequência de arestas do grafo ligando `S` a `G`. |

Um caminho físico pode existir e não aparecer no PRM: faltaram amostras ou conexões para representar a passagem. A validação física do projeto usa uma grade de resolução 1 e quatro vizinhos; ela é uma aproximação independente do PRM, não uma prova matemática completa sobre todo o espaço contínuo.

## 2. O que o enunciado exige e onde isso aparece

| Exigência do PDF | Implementação no projeto |
| --- | --- |
| Ambiente 100 × 100, com `S`, `G` e obstáculos; posições sugeridas `S=(5,5)` e `G=(95,95)` | [`configuracao.py`](../src/configuracao.py), [`mapa.py`](../src/mapa.py) |
| Mapa aleatório reproduzível por seed; dez obstáculos e dimensões 8 a 20 são parâmetros recomendados | [`configuracao.py`](../src/configuracao.py), [`mapa.py`](../src/mapa.py) |
| Verificar que o mapa admite uma passagem física antes de usá-lo | `existe_caminho_fisico` em [`mapa.py`](../src/mapa.py) |
| Sortear `N` pontos em regiões livres e acrescentar `S` e `G`; começar com `N=100` | `gerar_amostras` e `construir_prm` em [`prm.py`](../src/prm.py) |
| Identificar os `K` vizinhos mais próximos; começar com `K=5` | `identificar_vizinhos_mais_proximos` em [`prm.py`](../src/prm.py) |
| Criar arestas somente quando o segmento não colide com obstáculos | `construir_arestas` em [`prm.py`](../src/prm.py) e `segmento_livre` em [`geometria.py`](../src/geometria.py) |
| Grafo não direcionado, pesos euclidianos e lista de adjacência própria | [`grafo.py`](../src/grafo.py) |
| Visualizar mapa, obstáculos, vértices, arestas, `S` e `G` | `visualizar_prm` em [`visualizacao.py`](../src/visualizacao.py) |
| Comparar a estrutura do PRM com `N=50, 100, 200, 500` | [Protocolo aprovado](PROTOCOLO_EXPERIMENTAL.md) e [resultados registrados](ANALISE_RESULTADOS.md) |

As seções centrais do PDF para estudar PRM são **3 a 11** (ambiente, amostras, vizinhos, colisão, pesos e representação), **15 e 16** (visualização e experimentos) e as questões sobre `N`, `K` e conectividade da **seção 18**.

### Parâmetros do grupo

| Parâmetro | Valor usado na coleta registrada | Papel |
| --- | ---: | --- |
| Seed | 101 | Reproduzir mapa e amostragem. |
| Dimensão | 100 × 100 | Limites das coordenadas. |
| Obstáculos | 10 retângulos, dimensões de 8 a 20 | Bloquear trechos do espaço. |
| Origem e destino | `S=(5,5)`, `G=(95,95)` | Extremos obrigatórios do grafo. |
| `N` | 50, 100, 200 e 500 | Quantidade de amostras; `N=100` é o caso inicial do PDF. |
| `K` | 5 | Quantidade de candidatos próximos por vértice. |

Os valores de seed e obstáculos acima são os adotados no [protocolo experimental do grupo](PROTOCOLO_EXPERIMENTAL.md). O PDF apresenta a seed 101 como exemplo e recomenda dez obstáculos; o registro do grupo confirma que esses valores foram os usados nesta coleta.

## 3. Como o PRM é construído neste código

1. **Validar o mapa.** `construir_prm` confere a estrutura do mapa e sua compatibilidade com a configuração. A geração do mapa já fez, separadamente, a verificação física por grade.
2. **Sortear `N` amostras.** `gerar_amostras` sorteia coordenadas uniformes no ambiente, aceita somente pontos livres e distintos entre si, de `S` e de `G`. Há um limite padrão de `1000 × N` tentativas; se ele se esgota, a função informa erro em vez de retornar amostras incompletas.
3. **Criar os vértices.** O grafo recebe `S`, depois `V1` até `VN`, e por último `G`. Assim, `N=100` produz 102 vértices.
4. **Escolher candidatos.** Para cada vértice, o código calcula a distância a todos os demais, ordena por distância e usa a ordem de inserção para desempatar. Escolhe os primeiros `K` **antes** de testar colisão.
5. **Testar e inserir arestas.** Cada par candidato é processado uma vez. `segmento_livre` rejeita segmento que cruza, toca ou tangencia um obstáculo. Um candidato rejeitado **não** é substituído pelo próximo ponto da lista. Se um dos extremos escolheu o outro, o par já pode ser tentado.
6. **Auditar o resultado.** `validar_prm` confere quantidade e IDs dos vértices, coordenadas livres, pesos, reciprocidade e ausência de colisão em todas as arestas. O grafo é devolvido mesmo que `S` e `G` não estejam conectados.

O teste de colisão usa interseção geométrica entre segmento e retângulo em [`geometria.py`](../src/geometria.py). O PDF permite verificar pontos intermediários ao longo do segmento; o projeto usa a verificação geométrica do segmento inteiro.

### Por que o grau de um vértice pode ser maior que `K`?

`K` limita quantos vizinhos **cada vértice escolhe como candidatos**. Outro vértice ainda pode escolhê-lo. Como a aresta é não direcionada, ela aumenta o grau dos dois extremos. Portanto, `K=5` não significa grau máximo igual a 5.

### O que a seed garante?

O mapa e o PRM usam instâncias locais distintas de `random.Random`. O gerador do PRM recebe a string estável `AEDII-PRM-v1:<seed>`, sem `N` ou `K`. Para o mesmo mapa e a mesma seed, alterar `K` preserva as amostras; aumentar `N` mantém como prefixo as amostras já aceitas. **As arestas podem mudar**, pois novos pontos podem entrar na lista dos `K` mais próximos.

### Custo aproximado da construção

Se `V=N+2`, a implementação calcula e ordena as distâncias de todos os demais pontos para cada vértice. Essa seleção custa aproximadamente `O(V² log V)`; testar até `V × K` candidatos também exige verificar os obstáculos. Por isso, aumentar `N` e `K` pode elevar o tempo de construção. Essa descrição é sobre a implementação, não uma previsão exata do tempo de cada execução.

## 4. Como o grafo fica armazenado

[`Grafo`](../src/grafo.py) mantém um dicionário de vértices e um dicionário de adjacências. Um exemplo didático é:

```text
S  -> V1: 10,0   V2: 14,0
V1 -> S: 10,0    G: 20,0
V2 -> S: 14,0
G  -> V1: 20,0
```

Na lista de adjacência, uma aresta `S—V1` aparece nos dois sentidos, mas `quantidade_arestas()` a conta **uma só vez**. O código impede IDs e coordenadas duplicados, laços e arestas repetidas. Os pesos são calculados por distância euclidiana:

```text
distância(A, B) = √[(xB − xA)² + (yB − yA)²]
grau médio = 2E / V
```

O exemplo acima é apenas ilustrativo; os dados reais estão em [`grafo.json` de N=100, K=5](dados/oficial_seed_101/N_100_K_5/grafo.json).

## 5. Como ler a figura do PRM

A [figura do PRM](figuras/entregaveis/prm.png) mostra os obstáculos, as amostras, `S`, `G` e as arestas livres. Ela não destaca um caminho porque **construir o PRM e selecionar uma rota são operações diferentes**. Uma linha desenhada corresponde a uma aresta real do grafo. A ausência de linha entre dois pontos significa que o par não foi escolhido como candidato ou não passou no teste de colisão.

## 6. Como abrir somente o PRM

Na raiz do projeto, após ativar a `.venv`:

```bash
source .venv/bin/activate

# Abre duas janelas: mapa e PRM. Observe a janela intitulada "PRM simplificado".
python main.py --seed 101 --n 100 --k 5 --obstacles 10 --visualize
```

Para abrir **apenas a imagem do PRM já registrada**, sem iniciar o simulador, use:

```bash
xdg-open docs/figuras/entregaveis/prm.png
```

`src/visualizacao.py` é um módulo chamado por `main.py`; executá-lo diretamente não abre a demonstração. As janelas exigem um backend gráfico do Matplotlib. O comando acima é uma execução normal do simulador, sem iniciar bateria experimental.

## 7. O que os resultados registrados mostram

Fonte: [CSV preservado da bateria oficial](dados/oficial_seed_101/resultados_consolidados.csv) e [análise do grupo](ANALISE_RESULTADOS.md). Foi usado **um mapa**, seed 101 e `K=5` fixo. A tabela abaixo contém uma construção do PRM por valor de `N`:

| `N` | Vértices `V` | Arestas `E` | Grau médio `2E/V` | Conexão de `S` a `G` |
| ---: | ---: | ---: | ---: | --- |
| 50 | 52 | 138 | 5,3077 | Sim |
| 100 | 102 | 277 | 5,4314 | Sim |
| 200 | 202 | 574 | 5,6832 | Sim |
| 500 | 502 | 1453 | 5,7888 | Sim |

Nesta coleta, mais amostras vieram acompanhadas de mais arestas, mas isso não é uma lei universal. Também **não houve caso de mapa fisicamente conectado com PRM desconectado**. Isso continua sendo possível em geral, porque a conectividade física do mapa não garante a conectividade do grafo amostrado.

O aumento de `N` pode alterar os vizinhos escolhidos quando `K` fica fixo; por isso, as conexões de um PRM com menos amostras não precisam permanecer no PRM maior. Veja o [gráfico de arestas por N](figuras/experimentais/GEX-01.png) e o [gráfico de grau médio](figuras/experimentais/GEX-02.png).

**Limite da interpretação:** há uma seed, um mapa e um PRM construído por valor de `N`. `K` não foi variado na bateria aprovada. Logo, os efeitos de `K` abaixo são explicações da estrutura do algoritmo, não resultados medidos pelo grupo.

## 8. Perguntas que podem aparecer na defesa

1. **Por que existem `N+2` vértices?** Porque `S` e `G` são acrescentados às `N` amostras.
2. **O PRM encontra o caminho?** Ele constrói as conexões possíveis no grafo; a seleção de uma rota é uma etapa posterior.
3. **Por que uma aresta pode faltar?** Porque os vértices não estão entre os `K` candidatos um do outro, ou porque o segmento toca um obstáculo.
4. **Por que `K=5` não limita o grau a 5?** Porque um vértice pode ser escolhido pelos outros e a aresta vale para ambos.
5. **O que acontece com `K` muito pequeno?** O grafo pode ter componentes separadas, mesmo com passagem física no mapa.
6. **O que acontece com `K` muito grande?** Há mais candidatos, testes de colisão e possivelmente arestas, com maior custo de construção e visualização mais carregada; obstáculos ainda rejeitam conexões.
7. **O que aumenta quando `N` aumenta?** `V=N+2` cresce necessariamente. `E`, conectividade e tempo dependem da geometria e das arestas aceitas; não se deve prometer melhora em toda execução.
8. **E se o mapa tiver caminho, mas o PRM não?** O espaço livre pode ter passagem que as amostras e conexões selecionadas não representaram. O grafo desconectado é mantido como resultado válido.
9. **Por que há menos arestas que pares de pontos?** Só os `K` vizinhos próximos são candidatos; pares rejeitados por colisão não viram arestas.
10. **O PRM precisa ficar conectado?** Não. O projeto preserva componentes desconectadas e vértices isolados para que a ausência de conexão seja observável.

## 9. Ordem sugerida para explicar ao professor

**Mapa → validação física → amostras livres → `S` e `G` → `K` vizinhos → colisão → lista de adjacência e pesos → figura do PRM.**

Para conferir detalhes no código, comece por [`construir_prm`](../src/prm.py), depois leia [`Grafo.adicionar_aresta`](../src/grafo.py), [`segmento_livre`](../src/geometria.py) e [`Sessao.garantir_prm`](../main.py). Os números da tabela podem ser conferidos no [CSV preservado](dados/oficial_seed_101/resultados_consolidados.csv).

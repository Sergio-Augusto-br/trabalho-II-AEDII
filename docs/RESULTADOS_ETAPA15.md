# Registro da bateria obrigatória — Etapa 15

Protocolo: `docs/PROTOCOLO_EXPERIMENTAL.md`. A bateria foi executada uma única vez sob autorização do usuário, com seed 101, mapa único, K=5, S=(5,5), G=(95,95), N=50/100/200/500, uma construção de PRM por N e cinco medições de cada busca no mesmo grafo. O executor exige a frase `AUTORIZO EXPERIMENTOS OFICIAIS` na API e rejeita parâmetros divergentes do protocolo.

Diretório local: `resultados/experimentos_oficiais/baterias/oficial_seed_101_001/` (ignorado pelo Git conforme `.gitignore`). Saídas: `protocolo.json`, `mapa.json`, quatro `grafo.json`, 20 arquivos de busca JSON, 20 CSVs individuais, `resultados_consolidados.csv`, oito gráficos PNG e `estado.json`. O estado registrado foi `concluida`, sem falhas operacionais. O CSV consolidado tem 60 linhas: quatro valores de N × três algoritmos × cinco medições.

| N | Vértices | Arestas | Grau médio | Conexão S–G |
| ---: | ---: | ---: | ---: | --- |
| 50 | 52 | 138 | 5,3077 | Sim |
| 100 | 102 | 277 | 5,4314 | Sim |
| 200 | 202 | 574 | 5,6832 | Sim |
| 500 | 502 | 1453 | 5,7888 | Sim |

Essas contagens foram lidas do CSV oficial e são idênticas entre as cinco repetições de cada N. A análise detalhada dos caminhos e tempos pertence à Etapa 17; os números acima servem para conferir a integridade da coleta.

SHA-256 dos arquivos principais, para identificar exatamente esta coleta:

```text
protocolo.json                1997a24400a332dea1839bd933a5681912ab90f04bcd642677f722ca339bbbd6
mapa.json                     96dd3a072294c5f8a757da19ddb2c614a28131a5ee12c98eabb
resultados_consolidados.csv   223b17a6666d7fb2a875d3c0f292fca75f94f28a0ed71af4421a7679945dd79d
estado.json                   9a53c7478634fad9efa0d63d92e166d69ec7e9c9d0ed2c519421326ad66ee357
```

Limitação: houve apenas um mapa e um grafo por N; as cinco repetições permitem observar variação temporal, mas não estimar variabilidade entre mapas. Os gráficos gerados são gráficos de observações brutas, não inferências estatísticas.

"""Exporta objetos já calculados; não constrói PRM nem executa buscas."""

from __future__ import annotations

import csv
import json
import os
import tempfile
from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass
from datetime import datetime, timezone
from math import isclose, isfinite
from pathlib import Path
from typing import Any

from .configuracao import Configuracao
from .grafo import Grafo
from .mapa import Mapa, validar_mapa
from .metricas import (
    MedicaoPRM, MetricasBusca, calcular_metricas_busca,
    calcular_metricas_grafo, tempo_ns_para_ms,
)
from .prm import validar_prm

VERSAO_ESQUEMA = 1
DIRETORIO_PADRAO = Path("resultados")
ALGORITMOS = ("bfs", "dfs", "dijkstra")
FORMATOS = frozenset({"png", "csv", "json"})
CSV_COLUNAS = (
    "versao_esquema", "seed", "largura", "altura", "origem_x", "origem_y",
    "destino_x", "destino_y", "quantidade_obstaculos",
    "dimensao_minima_obstaculos", "dimensao_maxima_obstaculos", "n", "k",
    "algoritmo", "vertices_grafo", "arestas_grafo", "grau_medio", "sucesso",
    "vertices_visitados", "vertices_caminho", "arestas_caminho",
    "distancia_total", "tempo_construcao_ns", "tempo_busca_ns",
    "tempo_construcao_ms", "tempo_busca_ms",
)


@dataclass(frozen=True)
class ResultadoExportacao:
    """Diretório exclusivo e caminhos dos arquivos concluídos, por nome."""

    diretorio: Path
    arquivos: dict[str, Path]


class ErroExportacao(RuntimeError):
    """Falha parcial com diretório e arquivos individuais já concluídos."""

    def __init__(self, diretorio: Path, arquivos: dict[str, Path], causa: Exception):
        self.diretorio = diretorio
        self.arquivos = dict(arquivos)
        nomes = ", ".join(arquivos) if arquivos else "nenhum"
        super().__init__(
            f"Exportação incompleta em {diretorio}: {causa}. "
            f"Arquivos concluídos: {nomes}."
        )


def _salvar_exclusivo(caminho: str | Path, gravar: Callable[[Path], None]) -> Path:
    """Grava em arquivo temporário e publica por hard link sem sobrescrever."""
    destino = Path(caminho)
    destino.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(
        prefix=f".{destino.name}.", suffix=".tmp",
        dir=destino.parent, delete=False,
    ) as temporario:
        caminho_temporario = Path(temporario.name)
    try:
        gravar(caminho_temporario)
        os.link(caminho_temporario, destino)
    finally:
        caminho_temporario.unlink(missing_ok=True)
    return destino


def publicar_arquivo_exclusivo(
    caminho: str | Path, gravar: Callable[[Path], None]
) -> Path:
    """Publica arquivo já preparado sem substituir um caminho existente."""
    return _salvar_exclusivo(caminho, gravar)


def _salvar_json(caminho: str | Path, dados: dict[str, Any]) -> Path:
    def gravar(temporario: Path) -> None:
        with temporario.open("w", encoding="utf-8") as arquivo:
            json.dump(dados, arquivo, ensure_ascii=False, indent=2,
                      allow_nan=False)
            arquivo.write("\n")

    return _salvar_exclusivo(caminho, gravar)


def _ponto(ponto: object) -> dict[str, object]:
    return {"x": ponto.x, "y": ponto.y}


def _validar_resultados(resultados: Mapping[str, MetricasBusca]) -> None:
    if not isinstance(resultados, Mapping):
        raise TypeError("resultados deve ser um mapeamento de MetricasBusca.")
    for nome, metrica in resultados.items():
        if nome not in ALGORITMOS:
            raise ValueError(f"Algoritmo desconhecido: {nome}.")
        if not isinstance(metrica, MetricasBusca):
            raise TypeError(f"O resultado de {nome} deve ser MetricasBusca.")
        calcular_metricas_busca(metrica.resultado, metrica.tempo_execucao_ns)
        if metrica.algoritmo.lower() != nome:
            raise ValueError(f"A chave {nome} diverge do algoritmo registrado.")


def exportar_configuracao(
    configuracao: Configuracao, caminho: str | Path, *,
    algoritmos_executados: Iterable[str] | None = None,
) -> Path:
    """Serializa todos os parâmetros e metadados operacionais em JSON UTF-8."""
    if not isinstance(configuracao, Configuracao):
        raise TypeError("configuracao deve ser Configuracao.")
    dados = {
        "versao_esquema": VERSAO_ESQUEMA,
        "exportado_em_utc": datetime.now(timezone.utc).isoformat(),
        "largura": configuracao.largura,
        "altura": configuracao.altura,
        "seed": configuracao.seed,
        "quantidade_obstaculos": configuracao.quantidade_obstaculos,
        "dimensao_minima_obstaculos": configuracao.dimensao_minima_obstaculos,
        "dimensao_maxima_obstaculos": configuracao.dimensao_maxima_obstaculos,
        "origem": _ponto(configuracao.origem),
        "destino": _ponto(configuracao.destino),
        "n": configuracao.n,
        "k": configuracao.k,
    }
    if algoritmos_executados is not None:
        nomes = tuple(algoritmos_executados)
        if any(nome not in ALGORITMOS for nome in nomes):
            raise ValueError("algoritmos_executados contém nome inválido.")
        dados["algoritmos_executados"] = list(nomes)
    return _salvar_json(caminho, dados)


def exportar_mapa(mapa: Mapa, caminho: str | Path) -> Path:
    """Serializa dimensões, extremos e retângulos reais sem arredondar."""
    if not isinstance(mapa, Mapa):
        raise TypeError("mapa deve ser Mapa.")
    dados = {
        "versao_esquema": VERSAO_ESQUEMA,
        "largura": mapa.largura, "altura": mapa.altura, "seed": mapa.seed,
        "origem": _ponto(mapa.origem), "destino": _ponto(mapa.destino),
        "quantidade_obstaculos": len(mapa.obstaculos),
        "obstaculos": [
            {"x": item.x, "y": item.y,
             "largura": item.largura, "altura": item.altura}
            for item in mapa.obstaculos
        ],
    }
    return _salvar_json(caminho, dados)


def exportar_grafo(grafo: Grafo, caminho: str | Path) -> Path:
    """Serializa vértices e cada aresta única com o peso armazenado."""
    if not isinstance(grafo, Grafo):
        raise TypeError("grafo deve ser Grafo.")
    grafo.validar_integridade()
    metricas = calcular_metricas_grafo(grafo)
    dados = {
        "versao_esquema": VERSAO_ESQUEMA,
        "tipo": "nao_direcionado_ponderado",
        "quantidade_vertices": metricas.quantidade_vertices,
        "quantidade_arestas": metricas.quantidade_arestas,
        "grau_medio": metricas.grau_medio,
        "vertices": [
            {"identificador": item.identificador, "x": item.ponto.x,
             "y": item.ponto.y}
            for item in grafo.listar_vertices()
        ],
        "arestas": [
            {"origem": item.origem, "destino": item.destino,
             "peso": item.peso}
            for item in grafo.listar_arestas()
        ],
    }
    return _salvar_json(caminho, dados)


def exportar_buscas(
    resultados: Mapping[str, MetricasBusca], caminho: str | Path
) -> Path:
    """Serializa somente buscas recebidas, inclusive falhas com distância null."""
    _validar_resultados(resultados)
    buscas = []
    for nome in ALGORITMOS:
        if nome not in resultados:
            continue
        metrica = resultados[nome]
        resultado = metrica.resultado
        buscas.append({
            "algoritmo": resultado.algoritmo,
            "origem": resultado.origem,
            "destino": resultado.destino,
            "sucesso": resultado.sucesso,
            "ordem_visitados": list(resultado.ordem_visitados),
            "quantidade_visitados": resultado.quantidade_visitados,
            "caminho": list(resultado.caminho),
            "quantidade_vertices_caminho": resultado.quantidade_vertices_caminho,
            "quantidade_arestas_caminho": resultado.quantidade_arestas_caminho,
            "distancia_total": resultado.distancia_total,
            "tempo_execucao_ns": metrica.tempo_execucao_ns,
            "tempo_execucao_ms": tempo_ns_para_ms(metrica.tempo_execucao_ns),
        })
    return _salvar_json(caminho, {
        "versao_esquema": VERSAO_ESQUEMA,
        "algoritmos_executados": [item["algoritmo"] for item in buscas],
        "buscas": buscas,
    })


def exportar_metricas_csv(
    configuracao: Configuracao, medicao_prm: MedicaoPRM,
    resultados: Mapping[str, MetricasBusca], caminho: str | Path,
) -> Path:
    """Escreve cabeçalho fixo e uma linha UTF-8 por algoritmo executado."""
    if not isinstance(configuracao, Configuracao):
        raise TypeError("configuracao deve ser Configuracao.")
    if not isinstance(medicao_prm, MedicaoPRM):
        raise TypeError("medicao_prm deve ser MedicaoPRM.")
    medicao_prm.grafo.validar_integridade()
    if medicao_prm.metricas_grafo != calcular_metricas_grafo(medicao_prm.grafo):
        raise ValueError("As métricas do PRM divergem do grafo.")
    if medicao_prm.grafo.quantidade_vertices() != configuracao.n + 2:
        raise ValueError("O número de vértices diverge de N + 2.")
    if (
        medicao_prm.grafo.obter_vertice("S").ponto != configuracao.origem
        or medicao_prm.grafo.obter_vertice("G").ponto != configuracao.destino
    ):
        raise ValueError("S ou G divergem da configuração.")
    tempo_ns_para_ms(medicao_prm.tempo_construcao_ns)
    _validar_resultados(resultados)
    if not resultados:
        raise ValueError("Execute ao menos uma busca antes de exportar CSV.")
    grafo = medicao_prm.metricas_grafo
    base = {
        "versao_esquema": VERSAO_ESQUEMA,
        "seed": configuracao.seed,
        "largura": configuracao.largura,
        "altura": configuracao.altura,
        "origem_x": configuracao.origem.x,
        "origem_y": configuracao.origem.y,
        "destino_x": configuracao.destino.x,
        "destino_y": configuracao.destino.y,
        "quantidade_obstaculos": configuracao.quantidade_obstaculos,
        "dimensao_minima_obstaculos": configuracao.dimensao_minima_obstaculos,
        "dimensao_maxima_obstaculos": configuracao.dimensao_maxima_obstaculos,
        "n": configuracao.n, "k": configuracao.k,
        "vertices_grafo": grafo.quantidade_vertices,
        "arestas_grafo": grafo.quantidade_arestas,
        "grau_medio": grafo.grau_medio,
        "tempo_construcao_ns": medicao_prm.tempo_construcao_ns,
        "tempo_construcao_ms": tempo_ns_para_ms(
            medicao_prm.tempo_construcao_ns
        ),
    }

    def gravar(temporario: Path) -> None:
        with temporario.open("w", encoding="utf-8", newline="") as arquivo:
            escritor = csv.DictWriter(arquivo, fieldnames=CSV_COLUNAS)
            escritor.writeheader()
            for nome in ALGORITMOS:
                if nome not in resultados:
                    continue
                metrica = resultados[nome]
                linha = dict(base)
                linha.update({
                    "algoritmo": metrica.algoritmo,
                    "sucesso": "true" if metrica.sucesso else "false",
                    "vertices_visitados": metrica.quantidade_visitados,
                    "vertices_caminho": metrica.quantidade_vertices_caminho,
                    "arestas_caminho": metrica.quantidade_arestas_caminho,
                    "distancia_total": (
                        metrica.distancia_total
                        if metrica.distancia_total is not None else ""
                    ),
                    "tempo_busca_ns": metrica.tempo_execucao_ns,
                    "tempo_busca_ms": tempo_ns_para_ms(
                        metrica.tempo_execucao_ns
                    ),
                })
                escritor.writerow(linha)

    return _salvar_exclusivo(caminho, gravar)


def _validar_dpi(dpi: int | float) -> None:
    if (isinstance(dpi, bool) or not isinstance(dpi, (int, float))
            or not isfinite(dpi) or dpi <= 0):
        raise ValueError("dpi deve ser um número finito e positivo.")


def exportar_figuras(
    mapa: Mapa, grafo: Grafo, resultados: Mapping[str, MetricasBusca],
    diretorio: str | Path, dpi: int | float = 300, *,
    configuracao: Configuracao | None = None,
) -> dict[str, Path]:
    """Salva figuras da visualização existente, sem abrir janelas ou buscar."""
    _validar_dpi(dpi)
    _validar_resultados(resultados)
    from matplotlib import pyplot as plt
    from .visualizacao import (
        visualizar_busca, visualizar_comparacao, visualizar_mapa, visualizar_prm,
    )

    pasta = Path(diretorio)
    pasta.mkdir(parents=True, exist_ok=True)
    arquivos: dict[str, Path] = {}

    def salvar(nome: str, construtor: Callable[[], Any]) -> None:
        figura = construtor()
        try:
            def gravar(temporario: Path) -> None:
                figura.savefig(
                    temporario, format="png", dpi=dpi,
                    facecolor="white", bbox_inches="tight",
                )

            arquivos[nome] = _salvar_exclusivo(pasta / nome, gravar)
        finally:
            plt.close(figura)

    salvar("mapa.png", lambda: visualizar_mapa(mapa))
    salvar("prm.png", lambda: visualizar_prm(
        mapa, grafo, configuracao=configuracao
    ))
    for nome in ALGORITMOS:
        if nome not in resultados:
            continue
        metrica = resultados[nome]
        salvar(f"{nome}.png", lambda metrica=metrica: visualizar_busca(
            mapa, grafo, metrica.resultado, metrica
        ))
    if all(nome in resultados for nome in ALGORITMOS):
        salvar("comparacao.png", lambda: visualizar_comparacao(
            mapa, grafo, resultados, configuracao=configuracao
        ))
    return arquivos


def _formatos_escolhidos(formatos: str | Iterable[str]) -> frozenset[str]:
    if isinstance(formatos, str):
        escolhidos = (formatos,)
    else:
        try:
            escolhidos = tuple(formatos)
        except TypeError as erro:
            raise TypeError("formatos deve ser uma coleção de nomes.") from erro
    if not escolhidos or any(nome not in FORMATOS | {"all"} for nome in escolhidos):
        raise ValueError("formatos deve conter png, csv, json ou all.")
    if "all" in escolhidos:
        return FORMATOS
    return frozenset(escolhidos)


def _diretorio_exclusivo(base: Path, configuracao: Configuracao) -> Path:
    if "experimentos_oficiais" in base.resolve().parts:
        raise ValueError("A pasta experimentos_oficiais está reservada.")
    pasta = (base / "desenvolvimento" / f"seed_{configuracao.seed}"
             / f"N_{configuracao.n}_K_{configuracao.k}")
    pasta.mkdir(parents=True, exist_ok=True)
    for indice in range(1, 10000):
        destino = pasta / f"execucao_{indice:03d}"
        try:
            destino.mkdir()
        except FileExistsError:
            continue
        return destino
    raise RuntimeError("Limite de diretórios de execução atingido.")


def _validar_execucao(
    configuracao: Configuracao, mapa: Mapa, medicao_prm: MedicaoPRM,
    resultados: Mapping[str, MetricasBusca],
) -> None:
    if not isinstance(configuracao, Configuracao):
        raise TypeError("configuracao deve ser Configuracao.")
    if not isinstance(mapa, Mapa):
        raise TypeError("mapa deve ser Mapa.")
    if not isinstance(medicao_prm, MedicaoPRM):
        raise TypeError("medicao_prm deve ser MedicaoPRM.")
    validar_mapa(mapa, configuracao)
    validar_prm(medicao_prm.grafo, mapa, configuracao)
    if medicao_prm.metricas_grafo != calcular_metricas_grafo(medicao_prm.grafo):
        raise ValueError("As métricas do PRM divergem do grafo.")
    tempo_ns_para_ms(medicao_prm.tempo_construcao_ns)
    _validar_resultados(resultados)
    grafo = medicao_prm.grafo
    for metrica in resultados.values():
        resultado = metrica.resultado
        if resultado.origem != "S" or resultado.destino != "G":
            raise ValueError("A busca deve corresponder a S e G do PRM.")
        if any(not grafo.possui_vertice(item)
               for item in (*resultado.ordem_visitados, *resultado.caminho)):
            raise ValueError("A busca menciona vértice ausente no PRM.")
        distancia = 0.0
        for origem, destino in zip(resultado.caminho, resultado.caminho[1:]):
            if not grafo.possui_aresta(origem, destino):
                raise ValueError("O caminho contém uma aresta ausente no PRM.")
            distancia += grafo.obter_peso(origem, destino)
        if resultado.sucesso and not isclose(
            distancia, resultado.distancia_total, rel_tol=1e-12, abs_tol=1e-12
        ):
            raise ValueError("A distância da busca diverge dos pesos do PRM.")


def exportar_execucao(
    configuracao: Configuracao, mapa: Mapa, medicao_prm: MedicaoPRM,
    resultados: Mapping[str, MetricasBusca],
    diretorio_base: str | Path = DIRETORIO_PADRAO,
    formatos: str | Iterable[str] = "all",
) -> ResultadoExportacao:
    """Exporta em pasta exclusiva; em falha informa os arquivos concluídos."""
    escolhidos = _formatos_escolhidos(formatos)
    _validar_execucao(configuracao, mapa, medicao_prm, resultados)
    if "csv" in escolhidos and not resultados:
        raise ValueError("Execute ao menos uma busca antes de exportar CSV.")
    pasta = _diretorio_exclusivo(Path(diretorio_base), configuracao)
    arquivos: dict[str, Path] = {}
    try:
        nome = "configuracao.json"
        arquivos[nome] = exportar_configuracao(
            configuracao, pasta / nome,
            algoritmos_executados=(nome for nome in ALGORITMOS if nome in resultados),
        )
        if "json" in escolhidos:
            for nome, funcao, dado in (
                ("mapa.json", exportar_mapa, mapa),
                ("grafo.json", exportar_grafo, medicao_prm.grafo),
                ("buscas.json", exportar_buscas, resultados),
            ):
                arquivos[nome] = funcao(dado, pasta / nome)
        if "csv" in escolhidos:
            nome = "metricas.csv"
            arquivos[nome] = exportar_metricas_csv(
                configuracao, medicao_prm, resultados, pasta / nome
            )
        if "png" in escolhidos:
            arquivos.update(exportar_figuras(
                mapa, medicao_prm.grafo, resultados, pasta,
                configuracao=configuracao,
            ))
    except Exception as erro:
        for caminho in pasta.iterdir():
            if caminho.is_file():
                arquivos.setdefault(caminho.name, caminho)
        raise ErroExportacao(pasta, arquivos, erro) from erro
    return ResultadoExportacao(pasta, arquivos)

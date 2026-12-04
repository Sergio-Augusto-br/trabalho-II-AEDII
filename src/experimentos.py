"""Baterias reduzidas; experimentos oficiais só podem ser planejados."""

from __future__ import annotations

import csv
import json
import platform
import sys
from dataclasses import dataclass, field, replace
from importlib.metadata import version
from math import isfinite
from pathlib import Path
from statistics import mean, median, stdev
from typing import Iterable

from .configuracao import Configuracao
from .exportacao import (
    DIRETORIO_PADRAO, exportar_buscas, exportar_configuracao, exportar_grafo,
    exportar_mapa, exportar_metricas_csv, publicar_arquivo_exclusivo,
)
from .mapa import Mapa, gerar_mapa, validar_mapa
from .metricas import (
    MedicaoPRM, MetricasBusca, medir_busca, medir_construcao_prm, tempo_ns_para_ms,
)

VALORES_N_OFICIAIS = (50, 100, 200, 500)
AUTORIZACAO_OFICIAL = "AUTORIZO EXPERIMENTOS OFICIAIS"
ALGORITMOS = ("bfs", "dfs", "dijkstra")
FORMATOS = frozenset(("json", "csv", "png"))
MAX_N_DESENVOLVIMENTO = 12
MAX_CONFIGURACOES_DESENVOLVIMENTO = 3
MAX_REPETICOES_DESENVOLVIMENTO = 3

COLUNAS_CONSOLIDADAS = (
    "bateria", "execucao", "repeticao_construcao", "repeticao_busca",
    "seed", "largura", "altura", "n", "k", "quantidade_obstaculos",
    "origem_x", "origem_y", "destino_x", "destino_y", "algoritmo",
    "vertices_grafo", "arestas_grafo", "grau_medio", "conecta_s_g", "sucesso",
    "vertices_visitados", "vertices_caminho", "arestas_caminho",
    "distancia_total", "tempo_construcao_ns", "tempo_construcao_ms",
    "tempo_busca_ns", "tempo_busca_ms",
)


@dataclass(frozen=True, slots=True)
class ConfiguracaoExperimento:
    """Uma bateria tem uma seed e um mapa; outras seeds exigem outras baterias."""

    base: Configuracao = field(default_factory=Configuracao)
    valores_n: tuple[int, ...] = VALORES_N_OFICIAIS
    k: int = 5
    algoritmos: tuple[str, ...] = ALGORITMOS
    repeticoes_construcao: int = 1
    repeticoes_busca: int = 1
    diretorio_base: Path = DIRETORIO_PADRAO
    formatos: frozenset[str] = FORMATOS
    identificador: str = "bateria"

    def __post_init__(self) -> None:
        if not isinstance(self.base, Configuracao):
            raise TypeError("base deve ser Configuracao.")
        valores = tuple(self.valores_n)
        if not valores or any(type(n) is not int or n < 1 for n in valores):
            raise ValueError("valores_n deve conter inteiros positivos.")
        if len(set(valores)) != len(valores):
            raise ValueError("valores_n não pode conter repetições.")
        if type(self.k) is not int or self.k < 1:
            raise ValueError("K deve ser inteiro positivo.")
        for n in valores:
            replace(self.base, n=n, k=self.k)
        algoritmos = tuple(self.algoritmos)
        if (not algoritmos or len(set(algoritmos)) != len(algoritmos)
                or any(a not in ALGORITMOS for a in algoritmos)):
            raise ValueError("Selecione algoritmos únicos dentre bfs, dfs, dijkstra.")
        for nome in ("repeticoes_construcao", "repeticoes_busca"):
            valor = getattr(self, nome)
            if type(valor) is not int or valor < 1:
                raise ValueError(f"{nome} deve ser inteiro positivo.")
        formatos = frozenset(self.formatos)
        if not formatos or not formatos <= FORMATOS:
            raise ValueError("formatos deve conter json, csv ou png.")
        caracteres = (
            "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-"
        )
        if (not isinstance(self.identificador, str) or not self.identificador
                or any(c not in caracteres for c in self.identificador)):
            raise ValueError("identificador deve conter letras, números, _ ou -.")
        diretorio = Path(self.diretorio_base)
        if "experimentos_oficiais" in diretorio.resolve().parts:
            raise ValueError("A pasta experimentos_oficiais está reservada.")
        object.__setattr__(self, "valores_n", valores)
        object.__setattr__(self, "algoritmos", algoritmos)
        object.__setattr__(self, "formatos", formatos)
        object.__setattr__(self, "diretorio_base", diretorio)


@dataclass(frozen=True, slots=True)
class PlanoExperimento:
    """Contagens previstas, sem executar nem escrever arquivos."""

    mapas: int
    grafos: int
    buscas: int
    valores_n: tuple[int, ...]
    repeticoes_construcao: int
    repeticoes_busca: int
    algoritmos: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class FalhaOperacional:
    """Falha de infraestrutura; ausência de caminho não é uma falha operacional."""

    etapa: str
    mensagem: str
    n: int | None = None
    repeticao_construcao: int | None = None
    repeticao_busca: int | None = None
    algoritmo: str | None = None


@dataclass(slots=True)
class ResultadoExecucaoExperimental:
    """Uma construção de PRM e todas as buscas repetidas no seu grafo."""

    bateria: str
    identificador: str
    configuracao: Configuracao
    repeticao_construcao: int
    medicao_prm: MedicaoPRM
    buscas: dict[int, dict[str, MetricasBusca]] = field(default_factory=dict)
    conecta_s_g: bool | None = None
    arquivos: dict[str, Path] = field(default_factory=dict)


@dataclass(slots=True)
class ResultadoBateria:
    """Estado completo ou parcial, com medições e arquivos para auditoria."""

    configuracao: ConfiguracaoExperimento
    mapa: Mapa | None = None
    execucoes: list[ResultadoExecucaoExperimental] = field(default_factory=list)
    falhas: list[FalhaOperacional] = field(default_factory=list)
    estado: str = "planejada"
    diretorio: Path | None = None
    arquivos: dict[str, Path] = field(default_factory=dict)
    tipo: str = "desenvolvimento"


@dataclass(frozen=True, slots=True)
class Estatisticas:
    """Resumo com desvio-padrão amostral, indefinido para menos de 2 valores."""

    quantidade: int
    media: float | None
    mediana: float | None
    minimo: float | None
    maximo: float | None
    desvio_padrao_amostral: float | None


def validar_configuracao_experimento(
    configuracao: ConfiguracaoExperimento, *, desenvolvimento: bool = False
) -> None:
    """Revalida na entrada executável, inclusive contra mutação forçada."""
    if not isinstance(configuracao, ConfiguracaoExperimento):
        raise TypeError("É necessária uma ConfiguracaoExperimento.")
    configuracao.__post_init__()
    if desenvolvimento and (
        len(configuracao.valores_n) > MAX_CONFIGURACOES_DESENVOLVIMENTO
        or any(n > MAX_N_DESENVOLVIMENTO for n in configuracao.valores_n)
        or configuracao.repeticoes_construcao > MAX_REPETICOES_DESENVOLVIMENTO
        or configuracao.repeticoes_busca > MAX_REPETICOES_DESENVOLVIMENTO
    ):
        raise ValueError(
            "Modo desenvolvimento: até 3 valores N <= 12 e até 3 repetições "
            "de cada tipo. Experimentos oficiais bloqueados."
        )


def planejar_experimentos(configuracao: ConfiguracaoExperimento) -> PlanoExperimento:
    """Conta mapas, grafos e buscas sem construir qualquer objeto do domínio."""
    validar_configuracao_experimento(configuracao)
    grafos = len(configuracao.valores_n) * configuracao.repeticoes_construcao
    return PlanoExperimento(
        1, grafos, grafos * configuracao.repeticoes_busca
        * len(configuracao.algoritmos), configuracao.valores_n,
        configuracao.repeticoes_construcao, configuracao.repeticoes_busca,
        configuracao.algoritmos,
    )


def consolidar_resultados(bateria: ResultadoBateria) -> list[dict[str, object]]:
    """Produz uma linha por busca concluída, sem arredondar tempos ou distância."""
    linhas: list[dict[str, object]] = []
    for execucao in bateria.execucoes:
        c = execucao.configuracao
        g = execucao.medicao_prm.metricas_grafo
        for repeticao, buscas in sorted(execucao.buscas.items()):
            for algoritmo in bateria.configuracao.algoritmos:
                if algoritmo not in buscas:
                    continue
                m = buscas[algoritmo]
                linhas.append({
                    "bateria": execucao.bateria,
                    "execucao": execucao.identificador,
                    "repeticao_construcao": execucao.repeticao_construcao,
                    "repeticao_busca": repeticao,
                    "seed": c.seed, "largura": c.largura, "altura": c.altura,
                    "n": c.n, "k": c.k,
                    "quantidade_obstaculos": c.quantidade_obstaculos,
                    "origem_x": c.origem.x, "origem_y": c.origem.y,
                    "destino_x": c.destino.x, "destino_y": c.destino.y,
                    "algoritmo": m.algoritmo,
                    "vertices_grafo": g.quantidade_vertices,
                    "arestas_grafo": g.quantidade_arestas,
                    "grau_medio": g.grau_medio,
                    "conecta_s_g": execucao.conecta_s_g,
                    "sucesso": m.sucesso,
                    "vertices_visitados": m.quantidade_visitados,
                    "vertices_caminho": m.quantidade_vertices_caminho,
                    "arestas_caminho": m.quantidade_arestas_caminho,
                    "distancia_total": m.distancia_total,
                    "tempo_construcao_ns": execucao.medicao_prm.tempo_construcao_ns,
                    "tempo_construcao_ms": tempo_ns_para_ms(
                        execucao.medicao_prm.tempo_construcao_ns),
                    "tempo_busca_ns": m.tempo_execucao_ns,
                    "tempo_busca_ms": tempo_ns_para_ms(m.tempo_execucao_ns),
                })
    return linhas


def resumir_observacoes(valores: Iterable[float | int | None]) -> Estatisticas:
    """Exclui indisponíveis e calcula desvio-padrão amostral apenas com n >= 2."""
    amostras = [float(v) for v in valores if v is not None]
    if any(not isfinite(v) for v in amostras):
        raise ValueError("Observações devem ser finitas.")
    if not amostras:
        return Estatisticas(0, None, None, None, None, None)
    return Estatisticas(
        len(amostras), mean(amostras), median(amostras), min(amostras),
        max(amostras), stdev(amostras) if len(amostras) >= 2 else None,
    )


def estatisticas_construcao(bateria: ResultadoBateria, n: int) -> Estatisticas:
    """Conta cada construção uma vez, apesar das linhas de buscas repetidas."""
    return resumir_observacoes(
        e.medicao_prm.tempo_construcao_ns for e in bateria.execucoes
        if e.configuracao.n == n
    )


def exportar_resultados_consolidados(
    bateria: ResultadoBateria, caminho: str | Path
) -> Path:
    """Publica CSV sem sobrescrever arquivos preexistentes."""
    linhas = consolidar_resultados(bateria)

    def gravar(temporario: Path) -> None:
        with temporario.open("w", encoding="utf-8", newline="") as arquivo:
            escritor = csv.DictWriter(arquivo, fieldnames=COLUNAS_CONSOLIDADAS)
            escritor.writeheader()
            escritor.writerows(linhas)

    return publicar_arquivo_exclusivo(caminho, gravar)


def gerar_graficos_experimentais(bateria: ResultadoBateria) -> dict[str, object]:
    """Cria GEX-01 a GEX-08 somente de resultados existentes, sem medições."""
    from matplotlib import pyplot as plt
    from .visualizacao import CORES

    linhas = consolidar_resultados(bateria)
    graficos: dict[str, object] = {}
    especificacoes = (
        ("GEX-01", "Arestas por N", "Arestas", "arestas_grafo", False),
        ("GEX-02", "Grau médio por N", "Grau médio", "grau_medio", False),
        ("GEX-03", "Vértices visitados por N", "Vértices visitados",
         "vertices_visitados", True),
        ("GEX-04", "Tamanho do caminho por N", "Arestas do caminho",
         "arestas_caminho", True),
        ("GEX-05", "Distância total por N", "Distância (unidades do mapa)",
         "distancia_total", True),
        ("GEX-06", "Tempo de construção por N", "Tempo (ms)",
         "tempo_construcao_ms", False),
        ("GEX-07", "Tempo das buscas por N", "Tempo (ms)", "tempo_busca_ms", True),
        ("GEX-08", "Sucesso por configuração", "Algoritmo", "sucesso", True),
    )
    for codigo, titulo, unidade, campo, por_algoritmo in especificacoes:
        figura, eixo = plt.subplots(figsize=(7.5, 4.5), layout="constrained")
        if por_algoritmo:
            for indice, algoritmo in enumerate(bateria.configuracao.algoritmos):
                serie = [
                    linha for linha in linhas
                    if str(linha["algoritmo"]).lower() == algoritmo
                    and (campo not in ("arestas_caminho", "distancia_total")
                         or linha["sucesso"])
                    and linha[campo] is not None
                ]
                if serie:
                    if codigo == "GEX-08":
                        # A linha identifica o algoritmo; o formato indica o
                        # resultado. Pontos de algoritmos diferentes não somem
                        # uns sob os outros quando todos têm o mesmo sucesso.
                        for sucesso, marcador in ((True, "o"), (False, "x")):
                            dados = [linha for linha in serie
                                     if linha["sucesso"] is sucesso]
                            if dados:
                                eixo.scatter(
                                    [linha["n"] for linha in dados],
                                    [indice] * len(dados),
                                    color=CORES[serie[0]["algoritmo"]],
                                    marker=marcador, s=65,
                                    label=(serie[0]["algoritmo"] if sucesso
                                           or not any(l["sucesso"] for l in serie)
                                           else "_nolegend_"),
                                )
                    else:
                        quantidade = len(bateria.configuracao.algoritmos)
                        deslocamento = (indice - (quantidade - 1) / 2) * 0.12
                        eixo.scatter(
                            [linha["n"] + deslocamento for linha in serie],
                            [linha[campo] for linha in serie],
                            color=CORES[serie[0]["algoritmo"]],
                            label=serie[0]["algoritmo"], s=45, alpha=0.8,
                        )
        else:
            pontos = []
            for execucao in bateria.execucoes:
                g = execucao.medicao_prm.metricas_grafo
                valor = {
                    "arestas_grafo": g.quantidade_arestas,
                    "grau_medio": g.grau_medio,
                    "tempo_construcao_ms": tempo_ns_para_ms(
                        execucao.medicao_prm.tempo_construcao_ns),
                }[campo]
                pontos.append((execucao.configuracao.n, valor))
            if pontos:
                eixo.scatter(
                    [x for x, _ in pontos], [y for _, y in pontos],
                    color="#334155", label="PRM", s=45,
                )
        eixo.set_title(f"{codigo} — {titulo} ({bateria.tipo})")
        eixo.set_xlabel("N (amostras)")
        eixo.set_ylabel(unidade)
        eixo.set_xticks(bateria.configuracao.valores_n)
        if codigo == "GEX-08":
            eixo.set_yticks(
                range(len(bateria.configuracao.algoritmos)),
                [a.upper() if a != "dijkstra" else "Dijkstra"
                 for a in bateria.configuracao.algoritmos],
            )
            eixo.set_ylim(-0.5, len(bateria.configuracao.algoritmos) - 0.5)
            eixo.text(0.98, 0.97, "● caminho encontrado   × sem caminho",
                      transform=eixo.transAxes, ha="right", va="top", fontsize=9)
        eixo.grid(True, color="#CBD5E1", alpha=0.45)
        if eixo.collections:
            if codigo == "GEX-08":
                eixo.legend(loc="center left", bbox_to_anchor=(1.02, 0.5))
            else:
                eixo.legend(loc="best")
        graficos[codigo] = figura
    return graficos


def _salvar_json(caminho: Path, dados: dict[str, object]) -> Path:
    def gravar(temporario: Path) -> None:
        with temporario.open("w", encoding="utf-8") as arquivo:
            json.dump(dados, arquivo, ensure_ascii=False, indent=2, allow_nan=False)
            arquivo.write("\n")
    return publicar_arquivo_exclusivo(caminho, gravar)


def _salvar_png(caminho: Path, figura: object) -> Path:
    return publicar_arquivo_exclusivo(
        caminho, lambda temporario: figura.savefig(
            temporario, format="png", dpi=300, facecolor="white",
            bbox_inches="tight",
        ),
    )


def _diretorio_bateria(
    configuracao: ConfiguracaoExperimento, tipo: str = "desenvolvimento"
) -> Path:
    raiz = configuracao.diretorio_base / tipo / "baterias"
    raiz.mkdir(parents=True, exist_ok=True)
    for indice in range(1, 10000):
        pasta = raiz / f"{configuracao.identificador}_{indice:03d}"
        try:
            pasta.mkdir()
            return pasta
        except FileExistsError:
            continue
    raise RuntimeError("Limite de identificadores de bateria atingido.")


def _falha(
    bateria: ResultadoBateria, etapa: str, erro: BaseException, *,
    n: int | None = None, construcao: int | None = None,
    busca: int | None = None, algoritmo: str | None = None,
) -> None:
    bateria.falhas.append(FalhaOperacional(
        etapa, f"{type(erro).__name__}: {erro}", n, construcao, busca, algoritmo
    ))


def _exportar_execucao(
    bateria: ResultadoBateria, execucao: ResultadoExecucaoExperimental
) -> None:
    """Exporta o que já foi medido, mantendo arquivos individuais auditáveis."""
    c = execucao.configuracao
    formatos = bateria.configuracao.formatos
    pasta = (bateria.diretorio / f"N_{c.n}_K_{c.k}"
             / f"construcao_{execucao.repeticao_construcao:03d}")
    arquivos = execucao.arquivos
    arquivos["configuracao.json"] = exportar_configuracao(
        c, pasta / "configuracao.json",
        algoritmos_executados=bateria.configuracao.algoritmos,
    )
    if "json" in formatos:
        arquivos["grafo.json"] = exportar_grafo(
            execucao.medicao_prm.grafo, pasta / "grafo.json"
        )
    for repeticao, resultados in execucao.buscas.items():
        if not resultados:
            continue
        if "json" in formatos:
            nome = f"buscas_{repeticao:03d}.json"
            arquivos[nome] = exportar_buscas(resultados, pasta / nome)
        if "csv" in formatos:
            nome = f"metricas_{repeticao:03d}.csv"
            arquivos[nome] = exportar_metricas_csv(
                c, execucao.medicao_prm, resultados, pasta / nome
            )


def _exportar_bateria(bateria: ResultadoBateria) -> None:
    pasta = bateria.diretorio
    try:
        bateria.arquivos["resultados_consolidados.csv"] = (
            exportar_resultados_consolidados(
                bateria, pasta / "resultados_consolidados.csv"
            )
        )
    except Exception as erro:
        _falha(bateria, "exportacao_consolidada", erro)
    if "png" not in bateria.configuracao.formatos or not bateria.execucoes:
        return
    from matplotlib import pyplot as plt
    try:
        figuras = gerar_graficos_experimentais(bateria)
    except Exception as erro:
        _falha(bateria, "geracao_graficos", erro)
        return
    for nome, figura in figuras.items():
        try:
            bateria.arquivos[nome] = _salvar_png(
                pasta / "graficos" / f"{nome}.png", figura
            )
        except Exception as erro:
            _falha(bateria, "exportacao_grafico", erro)
        finally:
            plt.close(figura)


def executar_bateria_desenvolvimento(
    configuracao: ConfiguracaoExperimento,
) -> ResultadoBateria:
    """Executa N <= 12; continua após falhas operacionais e preserva o parcial."""
    validar_configuracao_experimento(configuracao, desenvolvimento=True)
    return _executar_bateria(configuracao, "desenvolvimento")


def executar_bateria_oficial(
    configuracao: ConfiguracaoExperimento, *, autorizacao: str
) -> ResultadoBateria:
    """Executa somente o protocolo aprovado mediante autorização explícita."""
    if autorizacao != AUTORIZACAO_OFICIAL:
        raise PermissionError("A execução oficial exige autorização explícita.")
    validar_configuracao_experimento(configuracao)
    base = configuracao.base
    if (
        configuracao.valores_n != VALORES_N_OFICIAIS
        or base.seed != 101 or base.largura != 100 or base.altura != 100
        or base.quantidade_obstaculos != 10
        or base.dimensao_minima_obstaculos != 8
        or base.dimensao_maxima_obstaculos != 20
        or (base.origem.x, base.origem.y) != (5, 5)
        or (base.destino.x, base.destino.y) != (95, 95)
        or configuracao.k != 5 or configuracao.algoritmos != ALGORITMOS
        or configuracao.repeticoes_construcao != 1
        or configuracao.repeticoes_busca != 5
    ):
        raise ValueError("A configuração difere do protocolo oficial aprovado.")
    return _executar_bateria(configuracao, "experimentos_oficiais")


def _executar_bateria(
    configuracao: ConfiguracaoExperimento, tipo: str
) -> ResultadoBateria:
    """Núcleo compartilhado pelos dois modos, após suas respectivas guardas."""
    plano = planejar_experimentos(configuracao)
    bateria = ResultadoBateria(configuracao, tipo=tipo)
    bateria.diretorio = _diretorio_bateria(configuracao, tipo)
    pasta = bateria.diretorio
    base = configuracao.base
    protocolo = {
        "tipo": tipo,
        "identificador": configuracao.identificador,
        "valores_n": list(configuracao.valores_n), "k": configuracao.k,
        "algoritmos": list(configuracao.algoritmos),
        "repeticoes_construcao": configuracao.repeticoes_construcao,
        "repeticoes_busca": configuracao.repeticoes_busca,
        "formatos": sorted(configuracao.formatos),
        "mapas_previstos": plano.mapas, "grafos_previstos": plano.grafos,
        "buscas_previstas": plano.buscas,
        "configuracao_base": {
            "largura": base.largura, "altura": base.altura, "seed": base.seed,
            "quantidade_obstaculos": base.quantidade_obstaculos,
            "dimensao_minima_obstaculos": base.dimensao_minima_obstaculos,
            "dimensao_maxima_obstaculos": base.dimensao_maxima_obstaculos,
            "origem": {"x": base.origem.x, "y": base.origem.y},
            "destino": {"x": base.destino.x, "y": base.destino.y},
            "n": base.n, "k": base.k,
        },
        "ambiente_execucao": {
            "python": sys.version.split()[0],
            "sistema": platform.platform(),
            "matplotlib": version("matplotlib"),
            "numpy": version("numpy"),
        },
        "nota": ("Dados reduzidos de desenvolvimento, sem validade acadêmica "
                 "oficial." if tipo == "desenvolvimento" else
                 "Bateria oficial aprovada no protocolo da Etapa 14."),
    }
    try:
        bateria.arquivos["protocolo.json"] = _salvar_json(
            pasta / "protocolo.json", protocolo
        )
    except KeyboardInterrupt as erro:
        _falha(bateria, "interrupcao", erro)
        bateria.estado = "interrompida"
    except Exception as erro:
        _falha(bateria, "exportacao_protocolo", erro)
    if bateria.estado != "interrompida":
        try:
            c_mapa = replace(base, n=configuracao.valores_n[0],
                             k=configuracao.k)
            bateria.mapa = gerar_mapa(c_mapa)
            validar_mapa(bateria.mapa, c_mapa)
        except KeyboardInterrupt as erro:
            _falha(bateria, "interrupcao", erro)
            bateria.estado = "interrompida"
        except Exception as erro:
            _falha(bateria, "mapa_invalido", erro)
            bateria.mapa = None
            bateria.estado = "parcial"
    if bateria.mapa is not None:
        try:
            bateria.arquivos["mapa.json"] = exportar_mapa(
                bateria.mapa, pasta / "mapa.json"
            )
            if "png" in configuracao.formatos:
                from matplotlib import pyplot as plt
                from .visualizacao import visualizar_mapa
                figura = visualizar_mapa(bateria.mapa)
                try:
                    bateria.arquivos["mapa.png"] = _salvar_png(
                        pasta / "mapa.png", figura
                    )
                finally:
                    plt.close(figura)
        except Exception as erro:
            _falha(bateria, "exportacao_mapa", erro)
        except KeyboardInterrupt as erro:
            _falha(bateria, "interrupcao", erro)
            bateria.estado = "interrompida"
        for n in configuracao.valores_n:
            if bateria.estado == "interrompida":
                break
            c = replace(base, n=n, k=configuracao.k)
            try:
                validar_mapa(bateria.mapa, c)
            except Exception as erro:
                _falha(bateria, "mapa_incompativel", erro, n=n)
                continue
            for numero_construcao in range(1, configuracao.repeticoes_construcao + 1):
                try:
                    medicao = medir_construcao_prm(bateria.mapa, c)
                except KeyboardInterrupt as erro:
                    _falha(bateria, "interrupcao", erro, n=n,
                           construcao=numero_construcao)
                    bateria.estado = "interrompida"
                    break
                except Exception as erro:
                    _falha(bateria, "construcao_prm", erro, n=n,
                           construcao=numero_construcao)
                    continue
                execucao = ResultadoExecucaoExperimental(
                    configuracao.identificador,
                    f"N_{n}_K_{configuracao.k}_C_{numero_construcao:03d}",
                    c, numero_construcao, medicao,
                )
                bateria.execucoes.append(execucao)
                for numero_busca in range(1, configuracao.repeticoes_busca + 1):
                    execucao.buscas[numero_busca] = {}
                    for algoritmo in configuracao.algoritmos:
                        try:
                            execucao.buscas[numero_busca][algoritmo] = medir_busca(
                                medicao.grafo, "S", "G", algoritmo
                            )
                        except KeyboardInterrupt as erro:
                            _falha(bateria, "interrupcao", erro, n=n,
                                   construcao=numero_construcao,
                                   busca=numero_busca, algoritmo=algoritmo)
                            bateria.estado = "interrompida"
                            break
                        except Exception as erro:
                            _falha(bateria, "busca", erro, n=n,
                                   construcao=numero_construcao,
                                   busca=numero_busca, algoritmo=algoritmo)
                    if bateria.estado == "interrompida":
                        break
                sucessos = {
                    metrica.sucesso
                    for resultados in execucao.buscas.values()
                    for metrica in resultados.values()
                }
                if len(sucessos) == 1:
                    execucao.conecta_s_g = sucessos.pop()
                elif len(sucessos) > 1:
                    _falha(bateria, "inconsistencia_buscas",
                           ValueError("Buscas discordam sobre conexão S-G."),
                           n=n, construcao=numero_construcao)
                try:
                    _exportar_execucao(bateria, execucao)
                except KeyboardInterrupt as erro:
                    _falha(bateria, "interrupcao", erro, n=n,
                           construcao=numero_construcao)
                    bateria.estado = "interrompida"
                except Exception as erro:
                    _falha(bateria, "exportacao_execucao", erro, n=n,
                           construcao=numero_construcao)
                if bateria.estado == "interrompida":
                    break
    try:
        _exportar_bateria(bateria)
    except KeyboardInterrupt as erro:
        _falha(bateria, "interrupcao", erro)
        bateria.estado = "interrompida"
    if bateria.estado != "interrompida":
        bateria.estado = "parcial" if bateria.falhas else "concluida"
    try:
        bateria.arquivos["estado.json"] = _salvar_json(
            pasta / "estado.json", {
                "estado": bateria.estado,
                "execucoes_construcao": len(bateria.execucoes),
                "buscas_concluidas": len(consolidar_resultados(bateria)),
                "prms_sem_conexao_s_g": sum(
                    e.conecta_s_g is False for e in bateria.execucoes
                ),
                "falhas": [
                    {"etapa": f.etapa, "mensagem": f.mensagem, "n": f.n,
                     "repeticao_construcao": f.repeticao_construcao,
                     "repeticao_busca": f.repeticao_busca,
                     "algoritmo": f.algoritmo}
                    for f in bateria.falhas
                ],
            },
        )
    except Exception as erro:
        _falha(bateria, "exportacao_estado", erro)
        bateria.estado = "parcial"
    return bateria

"""Publicação de ofertas com deduplicação e roteamento por nicho."""
from __future__ import annotations

import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from collections.abc import Callable, Iterable

from criterios import avaliar_qualidade
from fila import preparar_fila
from historico import filtrar_nao_publicadas, registrar_publicacao
from ofertas import formatar_mensagem
from roteamento import carregar_canais, classificar_produto
from telegram_envio import enviar_mensagem


def publicar_registros(registros: Iterable[dict],
    caminho_historico: str | Path = "historico_publicacoes.json",
    token: str | None = None, canal: str | None = None,
    pausa_segundos: float = 1.0, enviar: Callable = enviar_mensagem,
) -> tuple[int, list[str]]:
    novos = filtrar_nao_publicadas(registros, caminho_historico)
    fila = preparar_fila(novos)
    enviados = 0
    erros: list[str] = []
    for oferta in fila:
        try:
            enviar(formatar_mensagem(oferta), token=token, canal=canal)
            registrar_publicacao(oferta.url_publicacao, caminho_historico)
            enviados += 1
        except Exception as exc:
            erros.append(f"{oferta.produto}: {type(exc).__name__}: {exc}")
        if pausa_segundos and (enviados + len(erros)) < len(fila):
            time.sleep(pausa_segundos)
    return enviados, erros


def publicar_multicanal(registros: Iterable[dict],
    caminho_historico: str | Path = "historico_publicacoes.json",
    caminho_config: str | Path = "config/nichos.json",
    token: str | None = None, pausa_segundos: float = 1.0,
    enviar: Callable = enviar_mensagem,
) -> tuple[int, list[str]]:
    """Publica ofertas elegíveis com link de produto comum ou afiliado."""
    canais = carregar_canais(caminho_config)
    novos = filtrar_nao_publicadas(registros, caminho_historico)
    fila = preparar_fila(novos, limite=max(1, len(novos)))
    por_link = {
        str(item.get("link_afiliado") or item.get("link_produto")
            or item.get("url_produto") or item.get("link")): item
        for item in novos if isinstance(item, dict)
    }
    enviados = 0
    erros: list[str] = []
    processados = 0

    for oferta in fila:
        elegivel, motivos = avaliar_qualidade(oferta)
        if not elegivel:
            erros.append(f"{oferta.produto}: retido; " + "; ".join(motivos))
            continue
        origem = por_link.get(oferta.url_publicacao, {})
        canal = classificar_produto(oferta.produto, canais, str(origem.get("descricao", "")))
        if canal is None:
            erros.append(f"{oferta.produto}: nicho ambíguo ou não identificado; retido para revisão")
            continue
        try:
            enviar(formatar_mensagem(oferta), token=token, canal=canal["telegram_channel"])
            registrar_publicacao(oferta.url_publicacao, caminho_historico)
            enviados += 1
        except Exception as exc:
            erros.append(f"{oferta.produto} -> {canal['name']}: {type(exc).__name__}: {exc}")
        processados += 1
        if pausa_segundos and processados < len(fila):
            time.sleep(pausa_segundos)
    return enviados, erros



def gerar_relatorio_publicacao(total_recebidas: int, total_afiliadas: int,
    total_links_comuns: int, enviados: int, erros: list[str],
    data_execucao: datetime | None = None,
) -> str:
    """Gera um resumo auditável da execução, sem afirmar validações não realizadas."""
    momento = data_execucao or datetime.now(timezone.utc)
    if momento.tzinfo is None:
        momento = momento.replace(tzinfo=timezone.utc)
    momento = momento.astimezone(timezone.utc)
    linhas = [
        "# Relatório de publicação — Radar de Ofertas",
        "",
        f"- Execução (UTC): {momento.isoformat()}",
        f"- Ofertas recebidas: {total_recebidas}",
        f"- Registros com link afiliado: {total_afiliadas}",
        f"- Registros com link comum: {total_links_comuns}",
        f"- Publicações confirmadas pelo Telegram: {enviados}",
        f"- Itens retidos ou com falha reportada: {len(erros)}",
        "",
        "## Detalhes de retenções e falhas",
    ]
    linhas.extend([f"- {erro}" for erro in erros] or ["- Nenhuma retenção ou falha reportada."])
    linhas.extend([
        "",
        "> Links comuns não geram comissão. Descontos informados não foram verificados "
        "independentemente por este relatório.",
    ])
    return "\n".join(linhas) + "\n"


def main() -> int:
    arquivo = Path(os.environ.get("OFERTAS_JSON", "ofertas_para_publicar.json"))
    historico = Path(os.environ.get("HISTORICO_JSON", "historico_publicacoes.json"))
    config = Path(os.environ.get("NICHOS_JSON", "config/nichos.json"))
    if not arquivo.is_file():
        print(f"Arquivo de ofertas não encontrado: {arquivo}")
        return 2
    try:
        dados = json.loads(arquivo.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"Não foi possível ler o arquivo de ofertas: {exc}")
        return 2
    if not isinstance(dados, list):
        print("O arquivo de ofertas deve conter uma lista JSON.")
        return 2
    enviados, erros = publicar_multicanal(dados, historico, config)
    afiliadas = sum(1 for item in dados if isinstance(item, dict) and item.get("link_afiliado"))
    comuns = sum(1 for item in dados if isinstance(item, dict) and not item.get("link_afiliado")
                 and (item.get("link_produto") or item.get("url_produto") or item.get("link")))
    relatorio = gerar_relatorio_publicacao(len(dados), afiliadas, comuns, enviados, erros)
    caminho_relatorio = Path(os.environ.get("RELATORIO_PUBLICACAO", "relatorio_publicacao.md"))
    caminho_relatorio.write_text(relatorio, encoding="utf-8")
    print(relatorio)
    print(f"Relatório salvo em: {caminho_relatorio}")
    return 1 if erros else 0


if __name__ == "__main__":
    sys.exit(main())

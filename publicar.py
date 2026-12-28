"""Publicação de ofertas com deduplicação e histórico persistente."""
from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path
from collections.abc import Callable, Iterable

from fila import preparar_fila
from historico import filtrar_nao_publicadas, registrar_publicacao
from ofertas import formatar_mensagem
from telegram_envio import enviar_mensagem


def publicar_registros(
    registros: Iterable[dict],
    caminho_historico: str | Path = "historico_publicacoes.json",
    token: str | None = None,
    canal: str | None = None,
    pausa_segundos: float = 1.0,
    enviar: Callable = enviar_mensagem,
) -> tuple[int, list[str]]:
    """Envia apenas ofertas novas; salva cada URL após confirmação do Telegram.

    Erros individuais são coletados para que o workflow consiga persistir as
    publicações que tiveram sucesso, mesmo se outra oferta falhar.
    """
    novos = filtrar_nao_publicadas(registros, caminho_historico)
    fila = preparar_fila(novos)
    enviados = 0
    erros: list[str] = []

    for oferta in fila:
        try:
            enviar(formatar_mensagem(oferta), token=token, canal=canal)
            registrar_publicacao(oferta.link_afiliado, caminho_historico)
            enviados += 1
        except Exception as exc:  # cada item falha isoladamente; demais podem seguir
            erros.append(f"{oferta.produto}: {type(exc).__name__}: {exc}")
        if pausa_segundos and (enviados + len(erros)) < len(fila):
            time.sleep(pausa_segundos)

    return enviados, erros


def main() -> int:
    arquivo = Path(os.environ.get("OFERTAS_JSON", "ofertas_para_publicar.json"))
    historico = Path(os.environ.get("HISTORICO_JSON", "historico_publicacoes.json"))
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

    enviados, erros = publicar_registros(dados, historico)
    print(f"Ofertas publicadas: {enviados}")
    print(f"Falhas: {len(erros)}")
    for erro in erros:
        print(erro)
    return 1 if erros else 0


if __name__ == "__main__":
    sys.exit(main())

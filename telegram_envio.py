"""Envio de ofertas ao canal Telegram.

Este módulo só envia quando chamado explicitamente. Não coleta produtos,
não gera links afiliados e não deve ser conectado a dados de exemplo.
A camada de integração Shopee deverá fornecer links afiliados oficiais.
"""
from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.request
from collections.abc import Callable, Iterable

from fila import preparar_fila
from ofertas import Oferta, formatar_mensagem

TELEGRAM_API = "https://api.telegram.org"


def enviar_mensagem(
    texto: str,
    token: str | None = None,
    canal: str | None = None,
    opener: Callable = urllib.request.urlopen,
) -> dict:
    """Envia uma mensagem HTML e exige confirmação positiva do Telegram."""
    token = token or os.environ.get("TELEGRAM_BOT_TOKEN")
    canal = canal or os.environ.get("TELEGRAM_CHANNEL", "@radardeofertas2027")
    if not token:
        raise ValueError("A variável TELEGRAM_BOT_TOKEN não foi configurada")
    if not canal:
        raise ValueError("Canal do Telegram não configurado")
    if not texto or len(texto) > 4096:
        raise ValueError("A mensagem deve conter entre 1 e 4096 caracteres")

    url = f"{TELEGRAM_API}/bot{token}/sendMessage"
    payload = json.dumps({
        "chat_id": canal,
        "text": texto,
        "parse_mode": "HTML",
        "disable_web_page_preview": False,
    }).encode("utf-8")
    request = urllib.request.Request(
        url, data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with opener(request, timeout=20) as response:
            resultado = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detalhe = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"Telegram HTTP {exc.code}: {detalhe}") from exc

    if not resultado.get("ok"):
        raise RuntimeError("Telegram não confirmou o envio da mensagem")
    return resultado


def enviar_fila(
    registros: Iterable[dict],
    token: str | None = None,
    canal: str | None = None,
    pausa_segundos: float = 1.0,
    enviar: Callable = enviar_mensagem,
) -> int:
    """Publica a fila ordenada. A origem dos links deve ser validada pelo adaptador."""
    fila: list[Oferta] = preparar_fila(registros)
    enviados = 0
    for oferta in fila:
        enviar(formatar_mensagem(oferta), token=token, canal=canal)
        enviados += 1
        if enviados < len(fila) and pausa_segundos:
            time.sleep(pausa_segundos)
    return enviados

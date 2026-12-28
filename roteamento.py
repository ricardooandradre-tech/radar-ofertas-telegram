"""Classificação conservadora de produtos para os canais do Radar."""
from __future__ import annotations

import json
import re
import unicodedata
from pathlib import Path
from typing import Any


def _normalizar(texto: str) -> str:
    texto = unicodedata.normalize("NFKD", texto.casefold())
    texto = "".join(c for c in texto if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", " ", texto).strip()


def carregar_canais(caminho: str | Path = "config/nichos.json") -> list[dict[str, Any]]:
    dados = json.loads(Path(caminho).read_text(encoding="utf-8"))
    canais = dados.get("channels") if isinstance(dados, dict) else None
    if not isinstance(canais, list):
        raise ValueError("Configuração de nichos inválida: 'channels' ausente")
    return [
        c for c in canais
        if isinstance(c, dict) and c.get("enabled") and c.get("telegram_channel")
    ]


def classificar_produto(
    produto: str,
    canais: list[dict[str, Any]],
    descricao: str = "",
) -> dict[str, Any] | None:
    """Escolhe a regra mais específica; empates e ausência de regra ficam em revisão."""
    texto = f" {_normalizar(produto)} {_normalizar(descricao)} "
    correspondencias: list[tuple[int, dict[str, Any]]] = []
    for canal in canais:
        for palavra in canal.get("keywords", []):
            termo = _normalizar(str(palavra))
            if termo and f" {termo} " in texto:
                correspondencias.append((len(termo), canal))
    if not correspondencias:
        return None
    maior = max(tamanho for tamanho, _ in correspondencias)
    vencedores = {
        canal["id"]: canal
        for tamanho, canal in correspondencias if tamanho == maior
    }
    if len(vencedores) != 1:
        return None
    return next(iter(vencedores.values()))

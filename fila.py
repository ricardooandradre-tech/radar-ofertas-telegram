"""Fila de ofertas prontas para revisão/publicação.

Entrada JSON esperada: lista de registros com os campos definidos em Oferta.
A fila só aceita links HTTPS e remove duplicatas por URL. Não busca dados na
Shopee; será alimentada pelo adaptador oficial quando o acesso for aprovado.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Iterable

from ofertas import Oferta, normalizar_oferta, pontuar


def preparar_fila(registros: Iterable[dict], limite: int = 10) -> list[Oferta]:
    if limite < 1:
        raise ValueError("limite deve ser maior que zero")

    por_link: dict[str, Oferta] = {}
    for registro in registros:
        try:
            oferta = normalizar_oferta(registro)
        except (TypeError, ValueError):
            # Dados incompletos ou inválidos não entram na fila.
            continue
        por_link.setdefault(oferta.link_afiliado, oferta)

    return sorted(
        por_link.values(),
        key=lambda oferta: (pontuar(oferta), oferta.vendas_30d),
        reverse=True,
    )[:limite]


def carregar_json(caminho: str | Path) -> list[dict]:
    with open(caminho, "r", encoding="utf-8") as arquivo:
        dados = json.load(arquivo)
    if not isinstance(dados, list):
        raise ValueError("O arquivo deve conter uma lista JSON")
    return dados

"""Histórico local de publicações para evitar repetir a mesma oferta."""
from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Iterable


def _agora_utc(agora: datetime | None = None) -> datetime:
    valor = agora or datetime.now(timezone.utc)
    if valor.tzinfo is None:
        return valor.replace(tzinfo=timezone.utc)
    return valor.astimezone(timezone.utc)


def carregar_historico(caminho: str | Path, validade_dias: int = 30,
                       agora: datetime | None = None) -> dict[str, str]:
    if validade_dias < 1:
        raise ValueError("validade_dias deve ser maior que zero")
    arquivo = Path(caminho)
    if not arquivo.exists():
        return {}
    try:
        bruto = json.loads(arquivo.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError("Histórico de publicações inválido ou ilegível") from exc
    if not isinstance(bruto, dict):
        raise ValueError("Histórico deve ser um objeto JSON")

    limite = _agora_utc(agora) - timedelta(days=validade_dias)
    valido: dict[str, str] = {}
    for link, data_texto in bruto.items():
        if not isinstance(link, str) or not link.startswith("https://"):
            continue
        if not isinstance(data_texto, str):
            continue
        try:
            data = _agora_utc(datetime.fromisoformat(data_texto.replace("Z", "+00:00")))
        except ValueError:
            continue
        if data >= limite:
            valido[link] = data.isoformat()
    return valido


def _url_registro(registro: dict) -> str:
    return str(registro.get("link_afiliado") or registro.get("link_produto")
               or registro.get("url_produto") or registro.get("link") or "").strip()


def filtrar_nao_publicadas(registros: Iterable[dict], caminho: str | Path,
                           validade_dias: int = 30,
                           agora: datetime | None = None) -> list[dict]:
    historico = carregar_historico(caminho, validade_dias, agora)
    vistos: set[str] = set()
    novos: list[dict] = []
    for registro in registros:
        if not isinstance(registro, dict):
            continue
        link = _url_registro(registro)
        if not link.startswith("https://") or link in historico or link in vistos:
            continue
        vistos.add(link)
        novos.append(registro)
    return novos


def registrar_publicacao(link: str, caminho: str | Path, validade_dias: int = 30,
                         agora: datetime | None = None) -> None:
    if not isinstance(link, str) or not link.startswith("https://"):
        raise ValueError("É necessário um link HTTPS para registrar a publicação")
    momento = _agora_utc(agora)
    historico = carregar_historico(caminho, validade_dias, momento)
    historico[link] = momento.isoformat()
    arquivo = Path(caminho)
    arquivo.parent.mkdir(parents=True, exist_ok=True)
    temporario = arquivo.with_suffix(arquivo.suffix + ".tmp")
    temporario.write_text(json.dumps(historico, ensure_ascii=False, indent=2) + "\n",
                          encoding="utf-8")
    temporario.replace(arquivo)

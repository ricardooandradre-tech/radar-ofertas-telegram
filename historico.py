"""Histórico local de publicações para evitar repetir a mesma oferta.

O chamador deve registrar a URL somente depois de o Telegram confirmar o envio.
Em GitHub Actions, o arquivo JSON precisa ser restaurado e persistido entre
execuções (por commit ou armazenamento externo); o módulo não faz isso sozinho.
"""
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


def carregar_historico(
    caminho: str | Path,
    validade_dias: int = 30,
    agora: datetime | None = None,
) -> dict[str, str]:
    """Carrega URLs publicadas e descarta registros inválidos/expirados."""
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
            data = datetime.fromisoformat(data_texto.replace("Z", "+00:00"))
            data = _agora_utc(data)
        except ValueError:
            continue
        if data >= limite:
            valido[link] = data.isoformat()
    return valido


def filtrar_nao_publicadas(
    registros: Iterable[dict],
    caminho: str | Path,
    validade_dias: int = 30,
    agora: datetime | None = None,
) -> list[dict]:
    """Retorna somente registros cuja URL não consta no histórico vigente."""
    historico = carregar_historico(caminho, validade_dias, agora)
    vistos: set[str] = set()
    novos: list[dict] = []
    for registro in registros:
        if not isinstance(registro, dict):
            continue
        link = registro.get("link_afiliado")
        if not isinstance(link, str) or not link.startswith("https://"):
            continue
        if link in historico or link in vistos:
            continue
        vistos.add(link)
        novos.append(registro)
    return novos


def registrar_publicacao(
    link_afiliado: str,
    caminho: str | Path,
    validade_dias: int = 30,
    agora: datetime | None = None,
) -> None:
    """Registra uma oferta após confirmação positiva do envio."""
    if not isinstance(link_afiliado, str) or not link_afiliado.startswith("https://"):
        raise ValueError("É necessário um link HTTPS para registrar a publicação")
    momento = _agora_utc(agora)
    historico = carregar_historico(caminho, validade_dias, momento)
    historico[link_afiliado] = momento.isoformat()
    arquivo = Path(caminho)
    arquivo.parent.mkdir(parents=True, exist_ok=True)
    temporario = arquivo.with_suffix(arquivo.suffix + ".tmp")
    temporario.write_text(
        json.dumps(historico, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    temporario.replace(arquivo)

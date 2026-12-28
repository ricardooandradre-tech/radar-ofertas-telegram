"""Normalização, validação e classificação de ofertas.

Este módulo não coleta produtos nem cria links. A integração oficial da Shopee
deverá fornecer os dados e o link de afiliado antes da publicação.
"""
from __future__ import annotations

from dataclasses import dataclass
from html import escape
from typing import Any


@dataclass(frozen=True)
class Oferta:
    produto: str
    preco: float
    link_afiliado: str
    vendas_30d: int
    avaliacao: float
    comissao_percentual: float
    preco_anterior: float | None = None
    imagem: str | None = None


def _numero(valor: Any, nome: str) -> float:
    try:
        numero = float(valor)
    except (TypeError, ValueError):
        raise ValueError(f"Campo inválido: {nome}") from None
    if numero < 0:
        raise ValueError(f"Campo não pode ser negativo: {nome}")
    return numero


def normalizar_oferta(dados: dict[str, Any]) -> Oferta:
    """Converte um registro recebido da fonte autorizada em uma Oferta validada."""
    produto = str(dados.get("produto", "")).strip()
    link = str(dados.get("link_afiliado", "")).strip()
    if not produto:
        raise ValueError("Produto sem nome")
    if not (link.startswith("https://") and " " not in link):
        raise ValueError("É obrigatório um link HTTPS de afiliado válido")

    preco = _numero(dados.get("preco"), "preco")
    vendas = int(_numero(dados.get("vendas_30d", 0), "vendas_30d"))
    avaliacao = _numero(dados.get("avaliacao", 0), "avaliacao")
    comissao = _numero(dados.get("comissao_percentual", 0), "comissao_percentual")
    anterior_raw = dados.get("preco_anterior")
    anterior = None if anterior_raw in (None, "") else _numero(anterior_raw, "preco_anterior")

    if preco <= 0:
        raise ValueError("Preço atual deve ser maior que zero")
    if not 0 <= avaliacao <= 5:
        raise ValueError("Avaliação deve estar entre 0 e 5")
    if anterior is not None and anterior <= preco:
        anterior = None  # Não exibir desconto quando o preço anterior não for maior.

    imagem = str(dados.get("imagem", "")).strip() or None
    if imagem and not imagem.startswith("https://"):
        imagem = None

    return Oferta(
        produto=produto,
        preco=preco,
        link_afiliado=link,
        vendas_30d=vendas,
        avaliacao=avaliacao,
        comissao_percentual=comissao,
        preco_anterior=anterior,
        imagem=imagem,
    )


def percentual_desconto(oferta: Oferta) -> float | None:
    if oferta.preco_anterior is None:
        return None
    return round((1 - oferta.preco / oferta.preco_anterior) * 100, 1)


def pontuar(oferta: Oferta) -> float:
    """Pontuação heurística para ordenar; não representa garantia de qualidade."""
    # Limites reduzem o domínio de uma única métrica. Desconto só entra se houver
    # preço anterior informado pela fonte; histórico real será validado em etapa própria.
    vendas = min(oferta.vendas_30d / 1000, 1) * 40
    avaliacao = (oferta.avaliacao / 5) * 25
    comissao = min(oferta.comissao_percentual / 20, 1) * 15
    desconto_pct = percentual_desconto(oferta) or 0
    desconto = min(desconto_pct / 50, 1) * 20
    return round(vendas + avaliacao + comissao + desconto, 2)


def formatar_mensagem(oferta: Oferta) -> str:
    desconto = percentual_desconto(oferta)
    linhas = [
        f"<b>{escape(oferta.produto)}</b>",
        f"💰 <b>R$ {oferta.preco:,.2f}</b>".replace(",", "X").replace(".", ",").replace("X", "."),
    ]
    if desconto is not None:
        linhas.append(f"🏷️ Desconto informado: {desconto:.0f}%")
    if oferta.avaliacao:
        linhas.append(f"⭐ Avaliação: {oferta.avaliacao:.1f}/5")
    linhas.extend(["", f'<a href="{escape(oferta.link_afiliado, quote=True)}">Ver oferta na Shopee</a>'])
    return "\n".join(linhas)

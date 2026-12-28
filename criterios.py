"""Critérios mínimos de qualidade para ofertas.

Os limites são filtros operacionais iniciais, não garantias de venda ou de
veracidade do desconto. O preço anterior informado pela fonte precisa de
verificação independente antes de ser anunciado como desconto real.
"""
from __future__ import annotations

from ofertas import Oferta, percentual_desconto

VENDAS_MINIMAS_30D = 50
AVALIACAO_MINIMA = 4.5
DESCONTO_INFORMADO_MINIMO = 15.0
DESCONTO_INFORMADO_MAXIMO = 70.0


def avaliar_qualidade(oferta: Oferta) -> tuple[bool, list[str]]:
    """Retorna elegibilidade e motivos; não publica nem valida preço histórico."""
    motivos: list[str] = []
    if oferta.vendas_30d < VENDAS_MINIMAS_30D:
        motivos.append(f"menos de {VENDAS_MINIMAS_30D} vendas nos últimos 30 dias")
    if oferta.avaliacao < AVALIACAO_MINIMA:
        motivos.append(f"avaliação inferior a {AVALIACAO_MINIMA:.1f}/5")

    desconto = percentual_desconto(oferta)
    if desconto is None:
        motivos.append("sem preço anterior para estimar desconto")
    elif desconto < DESCONTO_INFORMADO_MINIMO:
        motivos.append(f"desconto informado inferior a {DESCONTO_INFORMADO_MINIMO:.0f}%")
    elif desconto > DESCONTO_INFORMADO_MAXIMO:
        motivos.append(f"desconto informado acima de {DESCONTO_INFORMADO_MAXIMO:.0f}%; requer revisão")

    return not motivos, motivos

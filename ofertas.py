"""Normalização, validação e classificação de ofertas."""
from __future__ import annotations

from dataclasses import dataclass
from html import escape
from typing import Any
from urllib.parse import urlsplit


DOMINIOS_SHOPEE = {"shope.ee", "s.shopee.com.br", "shopee.com.br", "www.shopee.com.br"}


@dataclass(frozen=True)
class Oferta:
    produto: str
    preco: float
    link_produto: str
    vendas_30d: int
    avaliacao: float
    comissao_percentual: float
    link_afiliado: str | None = None
    preco_anterior: float | None = None
    imagem: str | None = None

    @property
    def url_publicacao(self) -> str:
        """Prioriza link afiliado quando existir; senão usa o link comum."""
        return self.link_afiliado or self.link_produto


def _numero(valor: Any, nome: str) -> float:
    try:
        numero = float(valor)
    except (TypeError, ValueError):
        raise ValueError(f"Campo inválido: {nome}") from None
    if numero < 0:
        raise ValueError(f"Campo não pode ser negativo: {nome}")
    return numero


def _validar_url_shopee(link: str) -> None:
    try:
        partes = urlsplit(link)
        host = (partes.hostname or "").lower()
        porta = partes.port
    except ValueError:
        raise ValueError("Link do produto inválido") from None
    if (
        partes.scheme != "https"
        or host not in DOMINIOS_SHOPEE
        or partes.username is not None
        or partes.password is not None
        or porta not in (None, 443)
        or not partes.path
        or any(char.isspace() for char in link)
    ):
        raise ValueError("Link recusado: use uma URL HTTPS válida da Shopee")


def _validar_link_afiliado(link: str, origem: str) -> None:
    if origem != "api_oficial_shopee":
        raise ValueError("Link afiliado recusado: origem oficial da Shopee não confirmada")
    _validar_url_shopee(link)


def normalizar_oferta(dados: dict[str, Any]) -> Oferta:
    produto = str(dados.get("produto", "")).strip()
    if not produto:
        raise ValueError("Produto sem nome")

    afiliado_raw = str(dados.get("link_afiliado", "")).strip()
    produto_raw = str(
        dados.get("link_produto") or dados.get("url_produto") or dados.get("link") or ""
    ).strip()

    # Compatibilidade: registros antigos com link_afiliado continuam válidos.
    if afiliado_raw:
        _validar_link_afiliado(afiliado_raw, str(dados.get("origem_link", "")))
        link_afiliado = afiliado_raw
        link_produto = produto_raw or afiliado_raw
    else:
        if not produto_raw:
            raise ValueError("Oferta sem link do produto")
        _validar_url_shopee(produto_raw)
        link_produto = produto_raw
        link_afiliado = None

    preco = _numero(dados.get("preco"), "preco")
    vendas_raw = _numero(dados.get("vendas_30d", 0), "vendas_30d")
    if not vendas_raw.is_integer():
        raise ValueError("Campo vendas_30d deve ser inteiro")
    vendas = int(vendas_raw)
    avaliacao = _numero(dados.get("avaliacao", 0), "avaliacao")
    comissao = _numero(dados.get("comissao_percentual", 0), "comissao_percentual")
    anterior_raw = dados.get("preco_anterior")
    anterior = None if anterior_raw in (None, "") else _numero(anterior_raw, "preco_anterior")

    if preco <= 0:
        raise ValueError("Preço atual deve ser maior que zero")
    if not 0 <= avaliacao <= 5:
        raise ValueError("Avaliação deve estar entre 0 e 5")
    if anterior is not None and anterior <= preco:
        anterior = None

    imagem = str(dados.get("imagem", "")).strip() or None
    if imagem:
        try:
            imagem_url = urlsplit(imagem)
            if imagem_url.scheme != "https" or not imagem_url.hostname:
                imagem = None
        except ValueError:
            imagem = None

    return Oferta(
        produto=produto,
        preco=preco,
        link_produto=link_produto,
        vendas_30d=vendas,
        avaliacao=avaliacao,
        comissao_percentual=comissao,
        link_afiliado=link_afiliado,
        preco_anterior=anterior,
        imagem=imagem,
    )


def percentual_desconto(oferta: Oferta) -> float | None:
    if oferta.preco_anterior is None:
        return None
    return round((1 - oferta.preco / oferta.preco_anterior) * 100, 1)


def pontuar(oferta: Oferta) -> float:
    """Pontuação heurística para ordenar; não representa garantia de qualidade."""
    vendas = min(oferta.vendas_30d / 1000, 1) * 40
    avaliacao = (oferta.avaliacao / 5) * 25
    comissao = min(oferta.comissao_percentual / 20, 1) * 15
    desconto_pct = percentual_desconto(oferta) or 0
    desconto = min(desconto_pct / 50, 1) * 20
    return round(vendas + avaliacao + comissao + desconto, 2)


def formatar_mensagem(oferta: Oferta) -> str:
    desconto = percentual_desconto(oferta)
    preco = f"R$ {oferta.preco:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    linhas = [
        f"<b>{escape(oferta.produto)}</b>",
        f"💰 <b>{preco}</b>",
        f"📦 Vendas nos últimos 30 dias: {oferta.vendas_30d}",
    ]
    if desconto is not None:
        linhas.append(f"🏷️ Desconto informado: {desconto:.0f}% (não verificado independentemente)")
    if oferta.avaliacao:
        linhas.append(f"⭐ Avaliação: {oferta.avaliacao:.1f}/5")
    rotulo = "Ver oferta na Shopee" if oferta.link_afiliado else "Ver produto na Shopee"
    linhas.extend(["", f'<a href="{escape(oferta.url_publicacao, quote=True)}">{rotulo}</a>'])
    return "\n".join(linhas)

"""Analisa um lote de ofertas sem enviar mensagens ao Telegram."""
from __future__ import annotations

import json
import sys
from pathlib import Path

from criterios import avaliar_qualidade
from historico import filtrar_nao_publicadas
from ofertas import normalizar_oferta, pontuar
from roteamento import carregar_canais, classificar_produto


def simular(registros: list[dict],
    caminho_historico: str | Path = "historico_publicacoes.json",
    caminho_config: str | Path = "config/nichos.json",
) -> tuple[list[str], list[str]]:
    canais = carregar_canais(caminho_config)
    novos = filtrar_nao_publicadas(registros, caminho_historico)
    aprovadas: list[tuple[float, str]] = []
    retidas: list[str] = []
    for registro in novos:
        try:
            oferta = normalizar_oferta(registro)
        except (TypeError, ValueError) as exc:
            retidas.append(f"Registro inválido: {exc}")
            continue
        elegivel, motivos = avaliar_qualidade(oferta)
        if not elegivel:
            retidas.append(f"{oferta.produto}: " + "; ".join(motivos))
            continue
        canal = classificar_produto(oferta.produto, canais, str(registro.get("descricao", "")))
        if canal is None:
            retidas.append(f"{oferta.produto}: nicho não identificado ou ambíguo")
            continue
        tipo_link = "link afiliado" if oferta.link_afiliado else "link comum (sem comissão)"
        aprovadas.append((
            pontuar(oferta),
            f"{oferta.produto} -> {canal['name']} | R$ {oferta.preco:.2f} | "
            f"{oferta.vendas_30d} vendas/30d | avaliação {oferta.avaliacao:.1f}/5 | "
            f"{tipo_link} | desconto informado ainda não verificado independentemente",
        ))
    aprovadas.sort(key=lambda item: item[0], reverse=True)
    return [linha for _, linha in aprovadas], retidas


def main() -> int:
    arquivo = Path("ofertas_para_publicar.json")
    if not arquivo.is_file():
        print("SIMULAÇÃO: arquivo ofertas_para_publicar.json não encontrado.")
        print("Nenhuma mensagem foi enviada ao Telegram.")
        return 0
    try:
        registros = json.loads(arquivo.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"Não foi possível ler o arquivo de ofertas: {exc}")
        return 2
    if not isinstance(registros, list):
        print("O arquivo de ofertas deve conter uma lista JSON.")
        return 2
    aprovadas, retidas = simular(registros)
    print(f"SIMULAÇÃO concluída: {len(aprovadas)} elegíveis; {len(retidas)} retidas.")
    for linha in aprovadas:
        print(f"ELEGÍVEL: {linha}")
    for linha in retidas:
        print(f"RETIDA: {linha}")
    print("Modo de simulação: nenhuma mensagem foi enviada e o histórico não foi alterado.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

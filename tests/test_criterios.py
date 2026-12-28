import unittest

from criterios import avaliar_qualidade
from ofertas import normalizar_oferta


class CriteriosTests(unittest.TestCase):
    def setUp(self):
        self.dados = {
            "produto": "Fone Bluetooth",
            "preco": 79.90,
            "preco_anterior": 119.90,
            "link_afiliado": "https://shope.ee/link-afiliado",
            "origem_link": "api_oficial_shopee",
            "vendas_30d": 1200,
            "avaliacao": 4.8,
            "comissao_percentual": 8,
        }

    def test_aprova_oferta_com_metricas_minimas(self):
        elegivel, motivos = avaliar_qualidade(normalizar_oferta(self.dados))
        self.assertTrue(elegivel)
        self.assertEqual(motivos, [])

    def test_retem_poucas_vendas(self):
        dados = dict(self.dados, vendas_30d=10)
        elegivel, motivos = avaliar_qualidade(normalizar_oferta(dados))
        self.assertFalse(elegivel)
        self.assertTrue(any("vendas" in motivo for motivo in motivos))

    def test_retem_avaliacao_baixa(self):
        dados = dict(self.dados, avaliacao=4.2)
        elegivel, motivos = avaliar_qualidade(normalizar_oferta(dados))
        self.assertFalse(elegivel)
        self.assertTrue(any("avaliação" in motivo for motivo in motivos))

    def test_retem_sem_preco_anterior(self):
        dados = dict(self.dados)
        dados.pop("preco_anterior")
        elegivel, motivos = avaliar_qualidade(normalizar_oferta(dados))
        self.assertFalse(elegivel)
        self.assertTrue(any("preço anterior" in motivo for motivo in motivos))

    def test_retem_desconto_exagerado_para_revisao(self):
        dados = dict(self.dados, preco=10, preco_anterior=100)
        elegivel, motivos = avaliar_qualidade(normalizar_oferta(dados))
        self.assertFalse(elegivel)
        self.assertTrue(any("revisão" in motivo for motivo in motivos))


if __name__ == "__main__":
    unittest.main()

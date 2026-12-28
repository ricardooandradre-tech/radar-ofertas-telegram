import unittest

from ofertas import (
    formatar_mensagem,
    normalizar_oferta,
    percentual_desconto,
    pontuar,
)


class OfertaTests(unittest.TestCase):
    def setUp(self):
        self.dados = {
            "produto": "Fone Bluetooth",
            "preco": 79.90,
            "preco_anterior": 119.90,
            "link_afiliado": "https://shope.ee/link-afiliado",
            "vendas_30d": 1200,
            "avaliacao": 4.8,
            "comissao_percentual": 8,
        }

    def test_normaliza_e_calcula_desconto(self):
        oferta = normalizar_oferta(self.dados)
        self.assertAlmostEqual(percentual_desconto(oferta), 33.4, places=1)

    def test_exige_link_https(self):
        dados = dict(self.dados, link_afiliado="https://shopee.com.br/produto")
        # A validação de domínio afiliado será reforçada pelo adaptador oficial.
        self.assertTrue(normalizar_oferta(dados).link_afiliado.startswith("https://"))

    def test_rejeita_link_sem_https(self):
        with self.assertRaises(ValueError):
            normalizar_oferta(dict(self.dados, link_afiliado="http://exemplo.com"))

    def test_pontuacao_e_mensagem(self):
        oferta = normalizar_oferta(self.dados)
        self.assertGreater(pontuar(oferta), 0)
        self.assertIn("Ver oferta na Shopee", formatar_mensagem(oferta))


if __name__ == "__main__":
    unittest.main()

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
            "origem_link": "api_oficial_shopee",
            "vendas_30d": 1200,
            "avaliacao": 4.8,
            "comissao_percentual": 8,
        }

    def test_normaliza_e_calcula_desconto(self):
        oferta = normalizar_oferta(self.dados)
        self.assertAlmostEqual(percentual_desconto(oferta), 33.4, places=1)

    def test_aceita_dominio_shopee_com_origem_oficial(self):
        oferta = normalizar_oferta(self.dados)
        self.assertEqual(oferta.link_afiliado, self.dados["link_afiliado"])

    def test_rejeita_link_sem_origem_oficial(self):
        dados = dict(self.dados, origem_link="")
        with self.assertRaisesRegex(ValueError, "origem oficial"):
            normalizar_oferta(dados)

    def test_rejeita_dominio_que_nao_e_shopee(self):
        dados = dict(self.dados, link_afiliado="https://exemplo.com/oferta")
        with self.assertRaisesRegex(ValueError, "domínio ou formato"):
            normalizar_oferta(dados)

    def test_rejeita_dominio_falso_com_sufixo_shopee(self):
        dados = dict(self.dados, link_afiliado="https://shopee.com.br.exemplo.com/oferta")
        with self.assertRaises(ValueError):
            normalizar_oferta(dados)

    def test_rejeita_usuario_embutido_no_link(self):
        dados = dict(self.dados, link_afiliado="https://shopee.com.br@exemplo.com/oferta")
        with self.assertRaises(ValueError):
            normalizar_oferta(dados)

    def test_rejeita_link_sem_https(self):
        dados = dict(self.dados, link_afiliado="http://shopee.com.br/oferta")
        with self.assertRaises(ValueError):
            normalizar_oferta(dados)

    def test_pontuacao_e_mensagem(self):
        oferta = normalizar_oferta(self.dados)
        self.assertGreater(pontuar(oferta), 0)
        self.assertIn("Ver oferta na Shopee", formatar_mensagem(oferta))


if __name__ == "__main__":
    unittest.main()

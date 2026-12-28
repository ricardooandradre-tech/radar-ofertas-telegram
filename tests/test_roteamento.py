import json
import tempfile
import unittest
from pathlib import Path

from publicar import publicar_multicanal
from roteamento import carregar_canais, classificar_produto


class RoteamentoTests(unittest.TestCase):
    def setUp(self):
        self.canais = [
            {"id": "casa", "name": "Casa", "enabled": True,
             "telegram_channel": "@casa", "keywords": ["fechadura digital", "geladeira"]},
            {"id": "ferramentas", "name": "Ferramentas", "enabled": True,
             "telegram_channel": "@ferramentas", "keywords": ["furadeira", "jogo de chaves"]},
            {"id": "auto", "name": "Auto", "enabled": True,
             "telegram_channel": "@auto", "keywords": ["ferramentas automotivas"]},
        ]

    def test_classifica_termo_especifico(self):
        self.assertEqual(classificar_produto("Kit de ferramentas automotivas", self.canais)["id"], "auto")

    def test_nao_classifica_produto_sem_regra(self):
        self.assertIsNone(classificar_produto("Produto misterioso", self.canais))

    def test_normaliza_acentos_e_maiusculas(self):
        self.assertEqual(classificar_produto("FECHADURA DIGITAL eletrônica", self.canais)["id"], "casa")

    def test_carrega_somente_canais_habilitados_com_destino(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "nichos.json"
            path.write_text(json.dumps({"channels": self.canais + [
                {"id": "sem-destino", "enabled": True, "telegram_channel": None}
            ]}), encoding="utf-8")
            self.assertEqual(len(carregar_canais(path)), 3)

    def test_publica_com_link_comum_e_retem_sem_classificacao(self):
        registros = [
            {"produto": "Fechadura digital Wi-Fi", "preco": 100, "preco_anterior": 130,
             "link_produto": "https://www.shopee.com.br/product/123/456",
             "vendas_30d": 100, "avaliacao": 4.8, "comissao_percentual": 0},
            {"produto": "Produto sem categoria", "preco": 80, "preco_anterior": 100,
             "link_produto": "https://www.shopee.com.br/product/123/789",
             "vendas_30d": 200, "avaliacao": 4.7, "comissao_percentual": 0},
        ]
        with tempfile.TemporaryDirectory() as tmp:
            config = Path(tmp) / "nichos.json"
            historico = Path(tmp) / "historico.json"
            config.write_text(json.dumps({"channels": self.canais}), encoding="utf-8")
            chamadas = []
            def enviar(texto, token=None, canal=None):
                chamadas.append((canal, texto))
                return {"ok": True}
            total, erros = publicar_multicanal(registros, historico, config,
                                                pausa_segundos=0, enviar=enviar)
            self.assertEqual(total, 1)
            self.assertEqual(chamadas[0][0], "@casa")
            self.assertIn("Ver produto na Shopee", chamadas[0][1])
            self.assertEqual(len(erros), 1)
            gravado = json.loads(historico.read_text(encoding="utf-8"))
            self.assertEqual(list(gravado), ["https://www.shopee.com.br/product/123/456"])


if __name__ == "__main__":
    unittest.main()

import json
import tempfile
import unittest
from pathlib import Path

from simular import simular


class SimularTests(unittest.TestCase):
    def test_separa_elegiveis_de_retidas_sem_publicar(self):
        registros = [
            {
                "produto": "Fechadura digital",
                "preco": 100,
                "preco_anterior": 130,
                "link_afiliado": "https://shope.ee/fechadura",
                "origem_link": "api_oficial_shopee",
                "vendas_30d": 150,
                "avaliacao": 4.8,
                "comissao_percentual": 8,
            },
            {
                "produto": "Fechadura sem dados comerciais",
                "preco": 100,
                "link_afiliado": "https://shope.ee/retida",
                "origem_link": "api_oficial_shopee",
                "vendas_30d": 2,
                "avaliacao": 4.0,
                "comissao_percentual": 8,
            },
        ]
        with tempfile.TemporaryDirectory() as tmp:
            config = Path(tmp) / "nichos.json"
            historico = Path(tmp) / "historico.json"
            config.write_text(json.dumps({"channels": [{
                "id": "casa", "name": "Casa", "enabled": True,
                "telegram_channel": "@casa", "keywords": ["fechadura digital"]
            }]}), encoding="utf-8")

            aprovadas, retidas = simular(registros, historico, config)

            self.assertEqual(len(aprovadas), 1)
            self.assertIn("@casa", aprovadas[0])
            self.assertEqual(len(retidas), 1)
            self.assertIn("vendas", retidas[0])
            self.assertFalse(historico.exists())


if __name__ == "__main__":
    unittest.main()

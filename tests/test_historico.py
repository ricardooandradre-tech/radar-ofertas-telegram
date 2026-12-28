import json
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

from historico import carregar_historico, filtrar_nao_publicadas, registrar_publicacao


class HistoricoTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.arquivo = Path(self.temp.name) / "historico.json"
        self.agora = datetime(2026, 12, 28, 12, 0, tzinfo=timezone.utc)

    def tearDown(self):
        self.temp.cleanup()

    def test_registra_e_filtra_link_publicado(self):
        link = "https://shope.ee/produto-1"
        registrar_publicacao(link, self.arquivo, agora=self.agora)
        registros = [
            {"produto": "Repetido", "link_afiliado": link},
            {"produto": "Novo", "link_afiliado": "https://shope.ee/produto-2"},
        ]
        novos = filtrar_nao_publicadas(registros, self.arquivo, agora=self.agora)
        self.assertEqual([item["produto"] for item in novos], ["Novo"])

    def test_filtra_link_comum_de_produto(self):
        link = "https://www.shopee.com.br/product/123/456"
        registrar_publicacao(link, self.arquivo, agora=self.agora)
        registros = [{"produto": "Repetido", "link_produto": link}]
        self.assertEqual(filtrar_nao_publicadas(registros, self.arquivo, agora=self.agora), [])

    def test_remove_duplicatas_no_mesmo_lote(self):
        link = "https://shope.ee/produto-1"
        registros = [
            {"produto": "A", "link_afiliado": link},
            {"produto": "B", "link_afiliado": link},
        ]
        self.assertEqual(len(filtrar_nao_publicadas(registros, self.arquivo, agora=self.agora)), 1)

    def test_expira_historico_antigo(self):
        link = "https://shope.ee/produto-antigo"
        registrar_publicacao(link, self.arquivo, agora=self.agora - timedelta(days=31))
        self.assertEqual(filtrar_nao_publicadas(
            [{"link_afiliado": link}], self.arquivo, agora=self.agora),
            [{"link_afiliado": link}])

    def test_rejeita_historico_json_invalido(self):
        self.arquivo.write_text("[1, 2]", encoding="utf-8")
        with self.assertRaises(ValueError):
            carregar_historico(self.arquivo, agora=self.agora)

    def test_nao_registra_link_inseguro(self):
        with self.assertRaises(ValueError):
            registrar_publicacao("http://exemplo.com", self.arquivo)

    def test_arquivo_e_json_valido(self):
        registrar_publicacao("https://shope.ee/produto", self.arquivo, agora=self.agora)
        self.assertIn("https://shope.ee/produto", json.loads(self.arquivo.read_text()))


if __name__ == "__main__":
    unittest.main()

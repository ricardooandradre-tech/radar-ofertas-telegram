import json
import tempfile
import unittest
from pathlib import Path
from datetime import datetime, timezone

from publicar import gerar_relatorio_publicacao, publicar_registros


class PublicarTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.historico = Path(self.temp.name) / "historico.json"
        self.registros = [
            {
                "produto": "Produto A",
                "preco": 79.9,
                "preco_anterior": 99.9,
                "link_afiliado": "https://shope.ee/a",
                "origem_link": "api_oficial_shopee",
                "vendas_30d": 500,
                "avaliacao": 4.8,
                "comissao_percentual": 7,
            },
            {
                "produto": "Produto B",
                "preco": 49.9,
                "link_afiliado": "https://shope.ee/b",
                "origem_link": "api_oficial_shopee",
                "vendas_30d": 300,
                "avaliacao": 4.7,
                "comissao_percentual": 5,
            },
        ]

    def tearDown(self):
        self.temp.cleanup()

    def test_relatorio_registra_contagens_e_aviso_de_link_comum(self):
        momento = datetime(2026, 12, 28, tzinfo=timezone.utc)
        relatorio = gerar_relatorio_publicacao(
            4, 1, 3, 2, ["Produto X: retido para revisão"], momento
        )
        self.assertIn("Ofertas recebidas: 4", relatorio)
        self.assertIn("Registros com link afiliado: 1", relatorio)
        self.assertIn("Registros com link comum: 3", relatorio)
        self.assertIn("Publicações confirmadas pelo Telegram: 2", relatorio)
        self.assertIn("Produto X: retido para revisão", relatorio)
        self.assertIn("não geram comissão", relatorio)

    def test_registra_somente_apos_envio_confirmado(self):
        def enviar(texto, token=None, canal=None):
            return {"ok": True}

        total, erros = publicar_registros(
            self.registros, self.historico, pausa_segundos=0, enviar=enviar
        )
        self.assertEqual(total, 2)
        self.assertEqual(erros, [])
        dados = json.loads(self.historico.read_text(encoding="utf-8"))
        self.assertEqual(set(dados), {r["link_afiliado"] for r in self.registros})

    def test_nao_republica_url_ja_registrada(self):
        def enviar(texto, token=None, canal=None):
            return {"ok": True}

        publicar_registros(self.registros, self.historico, pausa_segundos=0, enviar=enviar)
        chamadas = []
        total, erros = publicar_registros(
            self.registros, self.historico, pausa_segundos=0,
            enviar=lambda texto, token=None, canal=None: chamadas.append(texto),
        )
        self.assertEqual(total, 0)
        self.assertEqual(erros, [])
        self.assertEqual(chamadas, [])

    def test_nao_registra_quando_envio_falha(self):
        def falhar(texto, token=None, canal=None):
            raise RuntimeError("falha simulada")

        total, erros = publicar_registros(
            self.registros[:1], self.historico, pausa_segundos=0, enviar=falhar
        )
        self.assertEqual(total, 0)
        self.assertEqual(len(erros), 1)
        self.assertFalse(self.historico.exists())

    def test_persiste_sucesso_mesmo_se_outro_item_falhar(self):
        chamadas = 0

        def enviar(texto, token=None, canal=None):
            nonlocal chamadas
            chamadas += 1
            if chamadas == 2:
                raise RuntimeError("falha simulada")
            return {"ok": True}

        total, erros = publicar_registros(
            self.registros, self.historico, pausa_segundos=0, enviar=enviar
        )
        self.assertEqual(total, 1)
        self.assertEqual(len(erros), 1)
        dados = json.loads(self.historico.read_text(encoding="utf-8"))
        self.assertEqual(len(dados), 1)


if __name__ == "__main__":
    unittest.main()

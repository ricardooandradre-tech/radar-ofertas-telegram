import unittest
from unittest.mock import Mock, patch

from telegram_envio import enviar_mensagem, enviar_fila


class RespostaFake:
    def __init__(self, dados):
        self.dados = dados

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def read(self):
        import json
        return json.dumps(self.dados).encode("utf-8")


class TelegramEnvioTests(unittest.TestCase):
    def test_exige_token(self):
        with patch.dict("os.environ", {}, clear=True):
            with self.assertRaises(ValueError):
                enviar_mensagem("teste", token=None)

    def test_confirma_resposta_do_telegram(self):
        opener = Mock(return_value=RespostaFake({"ok": True, "result": {"message_id": 1}}))
        resultado = enviar_mensagem("teste", token="token-falso-de-teste", opener=opener)
        self.assertTrue(resultado["ok"])
        opener.assert_called_once()

    def test_falha_se_telegram_nao_confirmar(self):
        opener = Mock(return_value=RespostaFake({"ok": False}))
        with self.assertRaises(RuntimeError):
            enviar_mensagem("teste", token="token-falso-de-teste", opener=opener)

    def test_envia_fila_ordenada_sem_chamar_api_real(self):
        registros = [
            {"produto": "A", "preco": 100, "link_afiliado": "https://shope.ee/a", "origem_link": "api_oficial_shopee",
             "vendas_30d": 10, "avaliacao": 4.5, "comissao_percentual": 5},
            {"produto": "B", "preco": 80, "link_afiliado": "https://shope.ee/b", "origem_link": "api_oficial_shopee",
             "vendas_30d": 2000, "avaliacao": 4.9, "comissao_percentual": 8},
        ]
        enviar = Mock()
        total = enviar_fila(registros, token="fake", canal="@canal_teste",
                            pausa_segundos=0, enviar=enviar)
        self.assertEqual(total, 2)
        self.assertEqual(enviar.call_count, 2)
        self.assertIn("B", enviar.call_args_list[0].args[0])


if __name__ == "__main__":
    unittest.main()

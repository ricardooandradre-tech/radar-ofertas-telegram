import unittest

from fila import preparar_fila


def registro(nome, link, vendas):
    return {
        "produto": nome,
        "preco": 100,
        "link_afiliado": link,
        "origem_link": "api_oficial_shopee",
        "vendas_30d": vendas,
        "avaliacao": 4.7,
        "comissao_percentual": 8,
    }


class FilaTests(unittest.TestCase):
    def test_remove_duplicatas_e_ordena_por_pontuacao(self):
        itens = [
            registro("Produto A", "https://shope.ee/a", 100),
            registro("Produto A duplicado", "https://shope.ee/a", 100),
            registro("Produto B", "https://shope.ee/b", 2000),
            registro("Link inválido", "http://shope.ee/c", 9999),
        ]
        fila = preparar_fila(itens)
        self.assertEqual(len(fila), 2)
        self.assertEqual(fila[0].produto, "Produto B")

    def test_limite(self):
        itens = [registro(str(i), f"https://shope.ee/{i}", i) for i in range(5)]
        self.assertEqual(len(preparar_fila(itens, limite=2)), 2)

    def test_rejeita_limite_invalido(self):
        with self.assertRaises(ValueError):
            preparar_fila([], limite=0)


if __name__ == "__main__":
    unittest.main()

import unittest
from decimal import Decimal

from src.database.migracao import converter, id_oracle


FORNECEDOR = {
    "id_fornecedor": 1, "nome": "Fornecedor Teste", "cnpj": "12345678000199",
    "telefone": None, "email": None, "logradouro": "Rua A", "numero": "10",
    "complemento": None, "bairro": "Centro", "cidade": "Cariacica",
    "estado": "ES", "cep": "29100000",
}
PRODUTO = {
    "id_produto": 7, "nome": "Produto Teste", "descricao": None,
    "preco": Decimal("12.50"), "quantidade": 4, "id_fornecedor": 1,
}


class TestMigracao(unittest.TestCase):
    def test_id_oracle_inteiro(self):
        self.assertEqual(id_oracle(12), 12)
        self.assertEqual(id_oracle(Decimal("12.0")), 12)

    def test_id_oracle_rejeita_fracionario(self):
        with self.assertRaises(ValueError):
            id_oracle(Decimal("12.5"))

    def test_converte_fornecedor_e_produto_relacionados(self):
        fornecedores, produtos = converter([FORNECEDOR], [PRODUTO])
        self.assertEqual(fornecedores[0]["_id"], 1)
        self.assertEqual(produtos[0]["_id"], 7)
        self.assertEqual(produtos[0]["id_fornecedor"], fornecedores[0]["_id"])
        self.assertEqual(produtos[0]["preco"].to_decimal(), Decimal("12.50"))

    def test_rejeita_produto_orfao(self):
        produto = dict(PRODUTO, id_fornecedor=999)
        with self.assertRaisesRegex(ValueError, "órfão"):
            converter([FORNECEDOR], [produto])

    def test_rejeita_cnpj_duplicado(self):
        outro = dict(FORNECEDOR, id_fornecedor=2)
        with self.assertRaisesRegex(ValueError, "CNPJ duplicado"):
            converter([FORNECEDOR, outro], [])


if __name__ == "__main__":
    unittest.main()

from .base import ControllerBase
from .erros import AssociacaoInvalida
from ..database.documentos import produto_documento, produto_objeto, fornecedor_objeto

class ControllerProduto(ControllerBase):
    COLECAO='PRODUTO'
    PK='id_produto'
    _documento=staticmethod(produto_documento)

    def _validar_associacao(self,doc):
        if self.db.FORNECEDOR.find_one({'_id':doc['id_fornecedor']}) is None:
            raise AssociacaoInvalida('Fornecedor não encontrado. Cadastre-o antes do produto.')

    def _objeto(self,doc):
        fornecedor=self.db.FORNECEDOR.find_one({'_id':doc['id_fornecedor']})
        if fornecedor is None:raise AssociacaoInvalida('Produto com referência órfã: '+str(doc['_id']))
        return produto_objeto(doc,fornecedor_objeto(fornecedor))

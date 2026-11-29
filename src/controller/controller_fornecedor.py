from .base import ControllerBase
from .erros import AssociacaoInvalida
from ..database.documentos import fornecedor_documento, fornecedor_objeto

class ControllerFornecedor(ControllerBase):
    COLECAO='FORNECEDOR'
    PK='id_fornecedor'
    _documento=staticmethod(fornecedor_documento)
    _objeto=staticmethod(fornecedor_objeto)

    def _antes_excluir(self,ident):
        if self.db.PRODUTO.find_one({'id_fornecedor':ident}) is not None:
            raise AssociacaoInvalida('Fornecedor possui produtos: remova ou reassocie os produtos antes.')

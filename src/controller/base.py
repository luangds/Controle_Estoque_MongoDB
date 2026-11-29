from pymongo.errors import DuplicateKeyError
from ..database.estrutura import proximo_id
from ..database.documentos import identificador
from .erros import RegistroNaoEncontrado, RegistroJaExiste

class ControllerBase:
    def __init__(self,db=None):self.db=db

    def _colecao(self):
        if self.db is None:raise RuntimeError('Uma conexão MongoDB deve ser fornecida à controladora.')
        return self.db[self.COLECAO]

    def existe(self,ident):
        return False if ident is None else self._colecao().find_one({'_id':identificador(ident)}) is not None

    def inserir(self,objeto):
        if getattr(objeto,'get_'+self.PK)() is not None:
            raise RegistroJaExiste('Novo documento deve ter ID None; use atualizar para documentos existentes.')
        doc=self._documento(objeto)
        self._validar_associacao(doc)
        doc['_id']=proximo_id(self.db,self.COLECAO)
        try:self._colecao().insert_one(doc)
        except DuplicateKeyError as erro:raise RegistroJaExiste('ID ou CNPJ já cadastrado.') from erro
        getattr(objeto,'set_'+self.PK)(doc['_id'])
        return doc['_id']

    def atualizar(self,objeto):
        ident=identificador(getattr(objeto,'get_'+self.PK)())
        if not self.existe(ident):raise RegistroNaoEncontrado('Documento não encontrado.')
        doc=self._documento(objeto);self._validar_associacao(doc)
        try:resultado=self._colecao().update_one({'_id':ident},{'$set':doc})
        except DuplicateKeyError as erro:raise RegistroJaExiste('CNPJ já cadastrado.') from erro
        if resultado.matched_count!=1:raise RegistroNaoEncontrado('Documento não encontrado.')

    def excluir(self,ident):
        ident=identificador(ident)
        if not self.existe(ident):raise RegistroNaoEncontrado('Documento não encontrado.')
        self._antes_excluir(ident)
        if self._colecao().delete_one({'_id':ident}).deleted_count!=1:
            raise RegistroNaoEncontrado('Documento não encontrado.')

    def buscar_por_id(self,ident):
        doc=self._colecao().find_one({'_id':identificador(ident)})
        return self._objeto(doc) if doc is not None else None

    def listar(self):return [self._objeto(doc) for doc in self._colecao().find().sort('_id',1)]
    def _validar_associacao(self,doc):pass
    def _antes_excluir(self,ident):pass

from decimal import Decimal
from pymongo.errors import DuplicateKeyError
from .documentos import (CAMPOS_FORNECEDOR, fornecedor_documento, produto_documento,
                         fornecedor_objeto, identificador)
from .estrutura import preparar, sincronizar_contadores
from ..model import Produto


def id_oracle(valor):
    if isinstance(valor,bool):raise ValueError('ID Oracle inválido.')
    d=Decimal(str(valor))
    if not d.is_finite() or d!=d.to_integral_value():raise ValueError('ID fracionário ou não finito.')
    return identificador(int(d))


def converter(fornecedores,produtos):
    fs=[];ps=[];mapa={};cnpjs=set()
    for linha in fornecedores:
        ident=id_oracle(linha['id_fornecedor'])
        if ident in mapa:raise ValueError('Fornecedor duplicado na origem.')
        doc={campo:linha.get(campo) for campo in CAMPOS_FORNECEDOR};doc['_id']=ident
        objeto=fornecedor_objeto(doc)
        doc={'_id':ident,**fornecedor_documento(objeto)}
        if doc['cnpj'] in cnpjs:raise ValueError('CNPJ duplicado na origem.')
        cnpjs.add(doc['cnpj']);mapa[ident]=objeto;fs.append(doc)
    ids=set()
    for linha in produtos:
        ident=id_oracle(linha['id_produto']);fk=id_oracle(linha['id_fornecedor'])
        if ident in ids:raise ValueError('Produto duplicado na origem.')
        if fk not in mapa:raise ValueError('Produto órfão na origem: '+str(ident))
        q=Decimal(str(linha['quantidade']))
        if not q.is_finite() or q!=q.to_integral_value():raise ValueError('Quantidade não inteira na origem.')
        objeto=Produto(linha['nome'],Decimal(str(linha['preco'])),int(q),mapa[fk],
                       id_produto=ident,descricao=linha.get('descricao'))
        ps.append({'_id':ident,**produto_documento(objeto)});ids.add(ident)
    return fs,ps


def importar(db,fornecedores,produtos):
    # Pré-valida e converte toda a origem antes de escrever documentos no destino.
    fs,ps=converter(fornecedores,produtos)
    preparar(db)
    for nome,docs in [('FORNECEDOR',fs),('PRODUTO',ps)]:
        for doc in docs:
            atual=db[nome].find_one({'_id':doc['_id']})
            if atual is not None and atual!=doc:
                raise ValueError('Conflito de conteúdo no destino: '+nome+' ID '+str(doc['_id']))
            if nome=='FORNECEDOR':
                outro=db.FORNECEDOR.find_one({'cnpj':doc['cnpj']})
                if outro is not None and outro['_id']!=doc['_id']:
                    raise ValueError('CNPJ já utilizado por outro ID no destino.')
    resultado={}
    try:
        for nome,docs in [('FORNECEDOR',fs),('PRODUTO',ps)]:
            novos=0
            for doc in docs:
                try:
                    db[nome].insert_one(doc);novos+=1
                except DuplicateKeyError:
                    if db[nome].find_one({'_id':doc['_id']})!=doc:raise
            resultado[nome]={'lidos':len(docs),'inseridos':novos,'iguais':len(docs)-novos}
    finally:
        # Repara os contadores inclusive após uma interrupção parcial recuperável.
        sincronizar_contadores(db)
    return resultado

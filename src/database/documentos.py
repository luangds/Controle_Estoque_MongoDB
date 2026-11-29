from decimal import Decimal
from bson.decimal128 import Decimal128
from ..model import Fornecedor, Produto

MAX_ID=9223372036854775806
CAMPOS_FORNECEDOR=('nome','cnpj','telefone','email','logradouro','numero',
                    'complemento','bairro','cidade','estado','cep')
TAMANHOS={'nome':100,'cnpj':18,'telefone':20,'email':100,'logradouro':100,
          'numero':10,'complemento':50,'bairro':60,'cidade':60,'estado':2,'cep':9,
          'descricao':200}
OPCIONAIS={'telefone','email','complemento','descricao'}

def identificador(valor):
    if isinstance(valor,bool) or not isinstance(valor,int) or not 1 <= valor <= MAX_ID:
        raise ValueError('ID deve ser inteiro positivo de até 9223372036854775806.')
    return valor

def texto(campo,valor):
    if valor is None and campo in OPCIONAIS:return None
    if not isinstance(valor,str) or not 1<=len(valor)<=TAMANHOS[campo] or not valor.strip():
        raise ValueError('Campo inválido: '+campo)
    return valor

def fornecedor_documento(objeto):
    return {campo:texto(campo,getattr(objeto,'get_'+campo)()) for campo in CAMPOS_FORNECEDOR}

def produto_documento(objeto):
    fornecedor=objeto.get_fornecedor()
    if not isinstance(fornecedor,Fornecedor):raise ValueError('Informe um objeto Fornecedor.')
    preco=objeto.get_preco()
    if not isinstance(preco,Decimal) or not preco.is_finite() or not Decimal('0')<=preco<=Decimal('99999999.99'):
        raise ValueError('Preço deve ser Decimal não negativo e caber em NUMBER(10,2).')
    if preco!=preco.quantize(Decimal('0.01')):raise ValueError('Preço deve ter até duas casas decimais.')
    quantidade=objeto.get_quantidade()
    if type(quantidade) is not int or not 0<=quantidade<=9999999999:
        raise ValueError('Quantidade deve ser um inteiro não negativo de até dez dígitos.')
    return {'nome':texto('nome',objeto.get_nome()),
            'descricao':texto('descricao',objeto.get_descricao()),
            'preco':Decimal128(preco),'quantidade':quantidade,
            'id_fornecedor':identificador(fornecedor.get_id_fornecedor())}

def fornecedor_objeto(doc):
    return Fornecedor(id_fornecedor=int(doc['_id']),
                      **{campo:doc.get(campo) for campo in CAMPOS_FORNECEDOR})

def produto_objeto(doc,fornecedor):
    return Produto(id_produto=int(doc['_id']),nome=doc['nome'],descricao=doc.get('descricao'),
                   preco=doc['preco'].to_decimal(),quantidade=int(doc['quantidade']),
                   fornecedor=fornecedor)

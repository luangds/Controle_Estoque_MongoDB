from pymongo import ReturnDocument
from bson.decimal128 import Decimal128
from .documentos import MAX_ID, TAMANHOS, OPCIONAIS, CAMPOS_FORNECEDOR

COLECOES=('FORNECEDOR','PRODUTO')

def esquema(nome):
    campos=CAMPOS_FORNECEDOR if nome=='FORNECEDOR' else ('nome','descricao')
    props={'_id':{'bsonType':['int','long'],'minimum':1,'maximum':MAX_ID}}
    for campo in campos:
        regra={'bsonType':['string','null'] if campo in OPCIONAIS else 'string',
               'maxLength':TAMANHOS[campo],'minLength':1}
        props[campo]=regra
    if nome=='PRODUTO':
        props.update({'id_fornecedor':{'bsonType':['int','long'],'minimum':1,'maximum':MAX_ID},
                      'preco':{'bsonType':'decimal','minimum':Decimal128('0'),
                               'maximum':Decimal128('99999999.99')},
                      'quantidade':{'bsonType':['int','long'],'minimum':0,'maximum':9999999999}})
    return {'$jsonSchema':{'bsonType':'object','required':list(props),
                           'additionalProperties':False,'properties':props}}

def sincronizar_contadores(db):
    for nome in COLECOES:
        ultimo=db[nome].find_one(sort=[('_id',-1)])
        maior=int(ultimo['_id']) if ultimo else 0
        db['_CONTADORES'].update_one({'_id':nome},{'$max':{'seq':maior}},upsert=True)

def preparar(db):
    existentes=db.list_collection_names()
    for nome in COLECOES:
        validator=esquema(nome)
        if nome not in existentes:
            db.create_collection(nome,validator=validator,validationLevel='strict',validationAction='error')
        else:
            db.command({'collMod':nome,'validator':validator,
                        'validationLevel':'strict','validationAction':'error'})
    db.FORNECEDOR.create_index('cnpj',unique=True,name='uq_fornecedor_cnpj')
    db.PRODUTO.create_index('id_fornecedor',name='ix_produto_fornecedor')
    sincronizar_contadores(db)

def proximo_id(db,nome):
    contador=db['_CONTADORES'].find_one_and_update(
        {'_id':nome,'seq':{'$lt':MAX_ID}},{'$inc':{'seq':1}},return_document=ReturnDocument.AFTER)
    if contador is None:raise RuntimeError('Execute criar_colecoes.py ou verifique o limite de IDs.')
    return int(contador['seq'])

from bson.decimal128 import Decimal128

class Relatorios:
    def __init__(self,db=None):self.db=db

    def contagens(self):
        return {nome:self.db[nome].count_documents({}) for nome in ('FORNECEDOR','PRODUTO')}

    def consultar(self,nome,limite=5):
        if nome=='resumo':
            pipeline=[{'$group':{'_id':'$id_fornecedor',
                'produtos_cadastrados':{'$sum':1},'unidades':{'$sum':'$quantidade'},
                'valor':{'$sum':{'$multiply':['$preco','$quantidade']}}}},
                {'$lookup':{'from':'FORNECEDOR','localField':'_id','foreignField':'_id','as':'fornecedor'}},
                {'$unwind':'$fornecedor'},{'$sort':{'fornecedor.nome':1,'_id':1}}]
            agrupados={d['_id']:d for d in self.db.PRODUTO.aggregate(pipeline)}
            linhas=[]
            for f in self.db.FORNECEDOR.find().sort([('nome',1),('_id',1)]):
                d=agrupados.get(f['_id'],{})
                valor=d.get('valor',Decimal128('0'))
                linhas.append((f['_id'],f['nome'],d.get('produtos_cadastrados',0),
                               d.get('unidades',0),valor.to_decimal() if isinstance(valor,Decimal128) else valor))
            return ['ID_FORNECEDOR','FORNECEDOR','PRODUTOS','UNIDADES','VALOR_ESTOQUE'],linhas
        if nome not in ('produtos','baixo'):raise ValueError('Relatório desconhecido.')
        pipeline=[]
        if nome=='baixo':
            if type(limite) is not int or limite<0:raise ValueError('Informe um limite inteiro não negativo.')
            pipeline.append({'$match':{'quantidade':{'$lte':limite}}})
        pipeline.extend([{'$lookup':{'from':'FORNECEDOR','localField':'id_fornecedor',
                                     'foreignField':'_id','as':'fornecedor'}},
                         {'$unwind':'$fornecedor'},{'$sort':{'nome':1,'_id':1}}])
        linhas=[(d['_id'],d['nome'],d['preco'].to_decimal(),d['quantidade'],
                  d['fornecedor']['_id'],d['fornecedor']['nome'],d['fornecedor']['cnpj'])
                 for d in self.db.PRODUTO.aggregate(pipeline)]
        return ['ID_PRODUTO','PRODUTO','PRECO','QUANTIDADE','ID_FORNECEDOR','FORNECEDOR','CNPJ'],linhas

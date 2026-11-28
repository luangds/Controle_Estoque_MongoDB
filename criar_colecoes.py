from src.database.conexao import banco
from src.database.estrutura import preparar

def main():
    with banco() as db:
        preparar(db)
        print('Coleções FORNECEDOR e PRODUTO, índices, validadores e contadores preparados.')

if __name__=='__main__':main()

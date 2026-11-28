"""Migra FORNECEDOR e PRODUTO do Oracle (C2) para MongoDB (C3).

Variáveis obrigatórias:
  ORACLE_USER, ORACLE_PASSWORD, ORACLE_DSN
Variáveis MongoDB:
  MONGO_URI (padrão mongodb://localhost:27017)
  MONGO_DB  (padrão controle_estoque_c3)

A migração não apaga nem altera dados do Oracle. Exige --confirmar para gravar
no MongoDB e é retomável conforme as regras de src.database.migracao.
"""
import argparse
import os
import sys

try:
    import oracledb
except ImportError:
    print("Dependência ausente. Execute: python -m pip install -r requirements.txt")
    raise SystemExit(1)

from src.database.conexao import banco
from src.database.migracao import importar


CONSULTAS = {
    "FORNECEDOR": """
        SELECT id_fornecedor, nome, cnpj, telefone, email, logradouro,
               numero, complemento, bairro, cidade, estado, cep
          FROM fornecedor
         ORDER BY id_fornecedor
    """,
    "PRODUTO": """
        SELECT id_produto, nome, descricao, preco, quantidade, id_fornecedor
          FROM produto
         ORDER BY id_produto
    """,
}


def ler_oracle():
    obrigatorias = ("ORACLE_USER", "ORACLE_PASSWORD", "ORACLE_DSN")
    ausentes = [nome for nome in obrigatorias if not os.environ.get(nome)]
    if ausentes:
        raise RuntimeError("Configure as variáveis: " + ", ".join(ausentes))

    conexao = oracledb.connect(
        user=os.environ["ORACLE_USER"],
        password=os.environ["ORACLE_PASSWORD"],
        dsn=os.environ["ORACLE_DSN"],
    )
    try:
        resultado = {}
        with conexao.cursor() as cursor:
            cursor.execute("SET TRANSACTION READ ONLY")
            for tabela, sql in CONSULTAS.items():
                cursor.execute(sql)
                colunas = [item[0].lower() for item in cursor.description]
                resultado[tabela] = [dict(zip(colunas, linha)) for linha in cursor]
        return resultado["FORNECEDOR"], resultado["PRODUTO"]
    finally:
        conexao.close()


def main():
    parser = argparse.ArgumentParser(
        description="Copia FORNECEDOR e PRODUTO do Oracle para MongoDB."
    )
    parser.add_argument(
        "--confirmar", action="store_true",
        help="confirma a gravação dos documentos no banco MongoDB configurado",
    )
    args = parser.parse_args()
    if not args.confirmar:
        parser.error("A migração grava no MongoDB. Revise MONGO_DB e execute com --confirmar.")

    try:
        fornecedores, produtos = ler_oracle()
        print("Origem Oracle lida:")
        print(f"  FORNECEDOR: {len(fornecedores)} registro(s)")
        print(f"  PRODUTO:    {len(produtos)} registro(s)")
        with banco() as db:
            resultado = importar(db, fornecedores, produtos)
        print("Migração concluída:")
        for colecao, dados in resultado.items():
            print(
                f"  {colecao}: {dados['lidos']} lido(s), "
                f"{dados['inseridos']} inserido(s), {dados['iguais']} já existente(s)"
            )
        return 0
    except Exception as erro:
        print(f"Falha na migração: {erro}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

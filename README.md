# Controle de Estoque — C3 MongoDB

Projeto acadêmico da disciplina Banco de Dados. Aplicação de console em Python
com duas coleções relacionadas: `FORNECEDOR` e `PRODUTO`.

## Requisitos

- Python 3.10 ou superior.
- MongoDB Community Server acessível pela máquina (local ou remoto).
- Para migrar dados da C2: acesso ao Oracle e variáveis de ambiente de conexão.
- O projeto utiliza PyMongo para executar comandos nativos do MongoDB. Não usa
  ORM nem construtor de consultas.

## Instalação no Linux

Na pasta raiz do projeto:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Configure o banco MongoDB. Os valores padrão são `mongodb://localhost:27017`
e `controle_estoque_c3`. Para alterar:

```bash
export MONGO_URI='mongodb://localhost:27017'
export MONGO_DB='controle_estoque_c3'
```

Prepare as coleções, validadores, índices e contadores:

```bash
python criar_colecoes.py
```

Inicie o sistema:

```bash
python principal.py
```

Também é possível iniciar com `python -m src.principal`.

## Migração dos dados da C2 (Oracle para MongoDB)

A migração é aplicável caso o grupo esteja reutilizando a base Oracle da C2.
Ela lê as tabelas `FORNECEDOR` e `PRODUTO`, preserva os IDs como `_id` numéricos
no MongoDB e mantém `PRODUTO.id_fornecedor` como referência a `FORNECEDOR._id`.
O script não altera o banco Oracle.

Instale as dependências (o driver Oracle já está em `requirements.txt`) e
configure as variáveis de ambiente sem colocar senhas no código:

```bash
export ORACLE_USER='seu_usuario'
export ORACLE_PASSWORD='sua_senha'
export ORACLE_DSN='localhost:1521/FREE'
export MONGO_URI='mongodb://localhost:27017'
export MONGO_DB='controle_estoque_c3_copia_c2'
```

Confira cuidadosamente `MONGO_DB`: a migração grava nesse banco. Para executar:

```bash
python migrar_oracle_mongo.py --confirmar
```

A migração importa fornecedores antes dos produtos, valida os relacionamentos,
não sobrescreve documentos conflitantes e pode ser reexecutada para completar
uma execução interrompida. Recomenda-se usar um banco MongoDB vazio na primeira
migração. O nome das tabelas e colunas Oracle deve corresponder ao esquema da C2.
Se o esquema Oracle do grupo tiver nomes diferentes, ajuste as consultas em
`migrar_oracle_mongo.py` antes da execução.

## Utilização

Ao iniciar, a Splash Screen mostra o nome do sistema, integrantes, professor,
disciplina, semestre e quantidade de documentos em cada coleção.

Menu principal:
1. Relatórios
2. Inserir documentos
3. Remover documentos
4. Atualizar documentos
0. Sair

Cadastre fornecedores antes dos produtos. Para atualizar, pressione Enter para
manter o valor atual; nos campos opcionais, digite `-` para limpar. Um fornecedor
que possua produtos associados não pode ser removido. Remova ou reassocie os
produtos antes de excluir o fornecedor.

## Relatórios

- **Estoque agrupado por fornecedor:** pipeline de agregação com `$group`, `$sum`,
  `$multiply` e `$lookup`; inclui fornecedores sem produtos com totais zerados.
- **Produtos e fornecedores:** junção entre as coleções com `$lookup`.
- **Produtos com estoque baixo:** filtro `$match` por quantidade e junção com
  fornecedor.

As consultas estão em `src/reports/relatorios.py`.

## Estrutura principal

- `src/model`: classes `Fornecedor` e `Produto`.
- `src/database`: conexão, validadores, conversão de documentos e migração.
- `src/controller`: operações CRUD e validação das associações.
- `src/reports`: consultas dos relatórios.
- `src/utils`: entradas, menus, configuração e Splash Screen.
- `diagrams`: diagrama relacional exigido no edital, em PDF e Mermaid.






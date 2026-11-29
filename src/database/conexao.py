import os
from contextlib import contextmanager
from pymongo import MongoClient

@contextmanager
def banco():
    uri=os.environ.get('MONGO_URI','mongodb://localhost:27017')
    nome=os.environ.get('MONGO_DB','controle_estoque_c3')
    cliente=MongoClient(uri,serverSelectionTimeoutMS=5000)
    try:
        cliente.admin.command('ping')
        yield cliente[nome]
    finally:
        cliente.close()

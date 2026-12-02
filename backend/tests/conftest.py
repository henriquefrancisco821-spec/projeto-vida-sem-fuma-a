"""Preparação dos testes: um banco TEMPORÁRIO, só para os testes.
Assim o pytest nunca mexe no vida_sem_fumaca.db de vocês.

Por padrão é um SQLite novo a cada execução. Para rodar os mesmos testes num PostgreSQL
(Sprint 5), defina TESTES_DATABASE_URL apontando para um banco VAZIO, só de testes:
    TESTES_DATABASE_URL=postgresql://usuario:senha@localhost:5432/vsf_teste pytest
Atenção: os testes APAGAM todas as tabelas desse banco. Nunca use o banco do servidor.
"""
import os
import tempfile

# Precisa vir ANTES de importar o app: o database.py lê estas variáveis ao ser importado
if os.getenv("TESTES_DATABASE_URL"):
    os.environ["DATABASE_URL"] = os.environ["TESTES_DATABASE_URL"]
else:
    _pasta = tempfile.mkdtemp(prefix="vsf-testes-")
    os.environ["DATABASE_URL"] = f"sqlite:///{_pasta}/teste.db"
os.environ.setdefault("SECRET_KEY", "chave-usada-somente-nos-testes-automaticos-0123456789")

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app import models  # noqa: E402,F401
from app.database import Base, SessionLocal, engine  # noqa: E402
from app.main import app  # noqa: E402
from dados_iniciais import gravar_conteudos, gravar_marcos, gravar_unidades  # noqa: E402


@pytest.fixture(scope="session", autouse=True)
def banco_de_teste():
    Base.metadata.drop_all(bind=engine)  # começa sempre do zero (no SQLite o arquivo já é novo)
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    gravar_marcos(db)
    gravar_unidades(db)
    gravar_conteudos(db)
    db.commit()
    db.close()
    yield


@pytest.fixture
def cliente():
    return TestClient(app)

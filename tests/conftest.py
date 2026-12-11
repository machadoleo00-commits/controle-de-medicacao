import os
import tempfile

import pytest

# Antes de importar o app: define a chave secreta de teste e um banco
# descartável, para que importar o app nunca toque no tratamento.db real.
os.environ["SECRET_KEY"] = "chave-de-teste"

import database

database.NOME_BANCO = os.path.join(tempfile.mkdtemp(), "importacao.db")

from app import app as flask_app  # noqa: E402


@pytest.fixture
def banco(tmp_path, monkeypatch):
    """Cria um banco novo e vazio para cada teste, numa pasta temporária."""
    monkeypatch.setattr(database, "NOME_BANCO", str(tmp_path / "teste.db"))
    database.criar_tabelas()


@pytest.fixture
def novo_cliente(banco, monkeypatch):
    """Devolve uma função que cria um 'navegador de mentira' com cookies próprios."""
    monkeypatch.setitem(flask_app.config, "TESTING", True)
    # sem isso, todo POST do teste seria recusado por falta de token CSRF
    monkeypatch.setitem(flask_app.config, "WTF_CSRF_ENABLED", False)

    def criar():
        return flask_app.test_client()

    return criar


@pytest.fixture
def client(novo_cliente):
    """Um único navegador de mentira, para os testes que só precisam de um."""
    return novo_cliente()
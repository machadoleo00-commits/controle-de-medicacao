import pytest
from werkzeug.security import check_password_hash

import database
from ajudantes import cadastrar, entrar
from app import app as flask_app


# ---------- cadastro ----------

def test_cadastro_valido_cria_usuario_e_vai_para_o_login(client):
    resposta = cadastrar(client)
    assert resposta.status_code == 302
    assert resposta.headers["Location"].endswith("/login")
    assert database.listar_usuario_por_email("ana@email.com") is not None


def test_senha_e_guardada_como_hash(client):
    cadastrar(client, senha="senha1234")
    usuario = database.listar_usuario_por_email("ana@email.com")
    assert usuario[3] != "senha1234"
    assert check_password_hash(usuario[3], "senha1234")


def test_email_repetido_e_recusado(client):
    cadastrar(client)
    resposta = cadastrar(client)
    assert resposta.status_code == 200
    assert "Email já cadastrado." in resposta.get_data(as_text=True)


def test_email_repetido_com_letras_maiusculas_tambem_e_recusado(client):
    cadastrar(client, email="ana@email.com")
    resposta = cadastrar(client, email="ANA@EMAIL.COM")
    assert "Email já cadastrado." in resposta.get_data(as_text=True)


def test_senha_curta_e_recusada(client):
    resposta = cadastrar(client, senha="curta")
    assert "pelo menos 8 caracteres" in resposta.get_data(as_text=True)
    assert database.listar_usuario_por_email("ana@email.com") is None


def test_senhas_diferentes_sao_recusadas(client):
    resposta = cadastrar(client, senha="senha1234", confirmar_senha="outra12345")
    assert "As senhas não coincidem." in resposta.get_data(as_text=True)
    assert database.listar_usuario_por_email("ana@email.com") is None


def test_email_sem_formato_valido_e_recusado(client):
    resposta = cadastrar(client, email="ana@email")
    assert "Digite um e-mail válido." in resposta.get_data(as_text=True)
    assert database.listar_usuario_por_email("ana@email") is None


# ---------- login e logout ----------

def test_login_correto_guarda_o_usuario_na_sessao(client):
    cadastrar(client)
    resposta = entrar(client)
    assert resposta.status_code == 302
    assert resposta.headers["Location"].endswith("/medicamentos")
    with client.session_transaction() as sessao:
        assert "usuario_id" in sessao


def test_login_com_senha_errada_e_recusado(client):
    cadastrar(client)
    resposta = entrar(client, senha="senha-errada")
    assert resposta.status_code == 200
    assert "Email ou senha incorretos." in resposta.get_data(as_text=True)
    with client.session_transaction() as sessao:
        assert "usuario_id" not in sessao


def test_login_com_email_inexistente_da_a_mesma_mensagem(client):
    resposta = entrar(client, email="ninguem@email.com")
    assert "Email ou senha incorretos." in resposta.get_data(as_text=True)


def test_logout_encerra_a_sessao(client):
    cadastrar(client)
    entrar(client)
    client.post("/logout")
    with client.session_transaction() as sessao:
        assert "usuario_id" not in sessao


# ---------- rotas protegidas ----------

@pytest.mark.parametrize("metodo, caminho", [
    ("GET", "/medicamentos"),
    ("GET", "/add"),
    ("GET", "/editar/1"),
    ("POST", "/excluir/1"),
    ("POST", "/tomei/1"),
])
def test_rotas_protegidas_mandam_para_o_login(client, metodo, caminho):
    resposta = client.open(caminho, method=metodo)
    assert resposta.status_code == 302
    assert resposta.headers["Location"].endswith("/login")


# ---------- CSRF ----------

def test_post_sem_token_csrf_e_recusado(client, monkeypatch):
    monkeypatch.setitem(flask_app.config, "WTF_CSRF_ENABLED", True)
    resposta = cadastrar(client)
    assert resposta.status_code in (302, 400)
    assert database.listar_usuario_por_email("ana@email.com") is None
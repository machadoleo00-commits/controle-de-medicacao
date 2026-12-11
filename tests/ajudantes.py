"""Funções de apoio usadas pelos testes (não são testes)."""


def cadastrar(client, nome="Ana", email="ana@email.com", senha="senha1234",
              confirmar_senha=None):
    if confirmar_senha is None:
        confirmar_senha = senha
    return client.post("/cadastro", data={
        "nome": nome,
        "email": email,
        "senha": senha,
        "confirmar_senha": confirmar_senha,
    })


def entrar(client, email="ana@email.com", senha="senha1234"):
    return client.post("/login", data={"email": email, "senha": senha})


def cadastrar_e_entrar(client, nome, email, senha="senha1234"):
    cadastrar(client, nome=nome, email=email, senha=senha)
    entrar(client, email=email, senha=senha)
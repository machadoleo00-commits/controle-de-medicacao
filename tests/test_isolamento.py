import pytest

import database
from ajudantes import cadastrar_e_entrar


@pytest.fixture
def cenario(novo_cliente):
    """A tem um tratamento. B está logado, mas não é dono dele."""
    cliente_a = novo_cliente()
    cliente_b = novo_cliente()

    cadastrar_e_entrar(cliente_a, "Ana", "ana@email.com")
    cadastrar_e_entrar(cliente_b, "Bruno", "bruno@email.com")

    cliente_a.post("/add", data={"medicamento": "Dipirona", "posologia": "3", "tempo": "5"})

    id_ana = database.listar_usuario_por_email("ana@email.com")[0]
    tratamento_id = database.listar_medicamentos(id_ana)[0][0]
    return cliente_a, cliente_b, id_ana, tratamento_id


def test_cada_usuario_ve_apenas_os_proprios_tratamentos(cenario):
    cliente_a, cliente_b, id_ana, tratamento_id = cenario
    assert "Dipirona" in cliente_a.get("/medicamentos").get_data(as_text=True)
    assert "Dipirona" not in cliente_b.get("/medicamentos").get_data(as_text=True)


def test_outro_usuario_nao_abre_a_edicao(cenario):
    cliente_a, cliente_b, id_ana, tratamento_id = cenario
    assert cliente_b.get(f"/editar/{tratamento_id}").status_code == 404


def test_outro_usuario_nao_consegue_editar(cenario):
    cliente_a, cliente_b, id_ana, tratamento_id = cenario
    resposta = cliente_b.post(f"/editar/{tratamento_id}", data={
        "medicamento": "Invadido", "posologia": "1", "tempo": "1",
    })
    assert resposta.status_code == 404
    tratamento = database.listar_medicamento_por_id(tratamento_id, id_ana)
    assert tratamento[1] == "Dipirona"


def test_outro_usuario_nao_consegue_excluir(cenario):
    cliente_a, cliente_b, id_ana, tratamento_id = cenario
    assert cliente_b.post(f"/excluir/{tratamento_id}").status_code == 404
    assert database.listar_medicamento_por_id(tratamento_id, id_ana) is not None


def test_outro_usuario_nao_consegue_confirmar_dose(cenario):
    cliente_a, cliente_b, id_ana, tratamento_id = cenario
    assert cliente_b.post(f"/tomei/{tratamento_id}").status_code == 404
    conexao = database.conectar()
    total = conexao.execute("SELECT COUNT(*) FROM doses_tomadas").fetchone()[0]
    conexao.close()
    assert total == 0


# ---------- controles: o dono consegue (prova que os testes acima são justos) ----------

def test_dono_consegue_editar(cenario):
    cliente_a, cliente_b, id_ana, tratamento_id = cenario
    resposta = cliente_a.post(f"/editar/{tratamento_id}", data={
        "medicamento": "Paracetamol", "posologia": "2", "tempo": "4",
    })
    assert resposta.status_code == 302
    tratamento = database.listar_medicamento_por_id(tratamento_id, id_ana)
    assert tratamento[1] == "Paracetamol"


def test_dono_consegue_excluir(cenario):
    cliente_a, cliente_b, id_ana, tratamento_id = cenario
    assert cliente_a.post(f"/excluir/{tratamento_id}").status_code == 302
    assert database.listar_medicamento_por_id(tratamento_id, id_ana) is None
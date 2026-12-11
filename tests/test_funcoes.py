import datetime

import database
from funcoes import (
    estado_dose,
    formatar_duracao,
    formatar_horario_dose,
    intervalo_medicamento,
    proxima_dose,
    ultima_dose_passada,
)


def criar_tratamento(posologia, tempo, inicio):
    """Insere um usuário e um tratamento com o início escolhido pelo teste."""
    usuario_id = database.adicionar_usuario("Teste", "teste@email.com", "hash")
    conexao = database.conectar()
    cursor = conexao.cursor()
    cursor.execute(
        "INSERT INTO tratamento (medicamento, posologia, tempo, inicio, usuario_id) "
        "VALUES (?, ?, ?, ?, ?)",
        ("Dipirona", posologia, tempo, inicio.strftime("%Y-%m-%d %H:%M"), usuario_id),
    )
    conexao.commit()
    tratamento_id = cursor.lastrowid
    conexao.close()
    return tratamento_id


# ---------- funções que só formatam (não usam banco nem relógio) ----------

def test_formatar_horario_dose_devolve_data_e_hora():
    horario = datetime.datetime(2026, 12, 9, 14, 30)
    assert formatar_horario_dose(horario) == "2026-12-09 14:30"


def test_formatar_horario_dose_aceita_none():
    assert formatar_horario_dose(None) is None


def test_formatar_duracao_traduz_dias():
    assert formatar_duracao("3 days, 19:15:12") == "3 dias, 19:15:12"


# ---------- cálculo das doses (usam o banco temporário) ----------

def test_intervalo_com_tres_doses_por_dia_e_oito_horas(banco):
    inicio = datetime.datetime.now()
    tratamento_id = criar_tratamento(posologia=3, tempo=5, inicio=inicio)
    assert intervalo_medicamento(tratamento_id) == 8


def test_ultima_dose_passada_e_none_antes_da_primeira_dose(banco):
    inicio = datetime.datetime.now() - datetime.timedelta(hours=1)
    tratamento_id = criar_tratamento(posologia=3, tempo=5, inicio=inicio)
    assert ultima_dose_passada(tratamento_id) is None


def test_proxima_dose_e_none_quando_o_tratamento_acabou(banco):
    inicio = datetime.datetime.now() - datetime.timedelta(days=10)
    tratamento_id = criar_tratamento(posologia=3, tempo=5, inicio=inicio)
    assert proxima_dose(tratamento_id) is None


# ---------- os cinco estados da dose ----------

def test_estado_aguardando(banco):
    inicio = datetime.datetime.now() - datetime.timedelta(hours=1)
    tratamento_id = criar_tratamento(posologia=3, tempo=5, inicio=inicio)
    assert estado_dose(tratamento_id) == "Aguardando"


def test_estado_hora_de_tomar(banco):
    # a primeira dose (início + 8h) aconteceu há cerca de 5 minutos
    inicio = datetime.datetime.now() - datetime.timedelta(hours=8, minutes=5)
    tratamento_id = criar_tratamento(posologia=3, tempo=5, inicio=inicio)
    assert estado_dose(tratamento_id) == "Hora_de_tomar"


def test_estado_atrasado(banco):
    # a primeira dose aconteceu há cerca de 30 minutos e ninguém confirmou
    inicio = datetime.datetime.now() - datetime.timedelta(hours=8, minutes=30)
    tratamento_id = criar_tratamento(posologia=3, tempo=5, inicio=inicio)
    assert estado_dose(tratamento_id) == "Atrasado"


def test_estado_confirmado(banco):
    inicio = datetime.datetime.now() - datetime.timedelta(hours=8, minutes=5)
    tratamento_id = criar_tratamento(posologia=3, tempo=5, inicio=inicio)
    horario = formatar_horario_dose(ultima_dose_passada(tratamento_id))
    database.registrar_dose(tratamento_id, horario)
    assert estado_dose(tratamento_id) == "Confirmado"


def test_estado_finalizado(banco):
    inicio = datetime.datetime.now() - datetime.timedelta(days=10)
    tratamento_id = criar_tratamento(posologia=3, tempo=5, inicio=inicio)
    assert estado_dose(tratamento_id) == "Finalizado"
import sqlite3
import datetime
import os
NOME_BANCO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tratamento.db")

def conectar():
    conexao = sqlite3.connect(NOME_BANCO)
    conexao.execute("PRAGMA foreign_keys = ON")
    return conexao

def criar_tabelas():
    conexao = conectar()
    cursor = conexao.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY,
            nome TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            senha_hash TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tratamento (
            id INTEGER PRIMARY KEY,
            medicamento TEXT,
            posologia INTEGER,
            tempo INTEGER,
            inicio TEXT,
            usuario_id INTEGER NOT NULL,
            FOREIGN KEY (usuario_id) REFERENCES usuarios(id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS doses_tomadas (
            id INTEGER PRIMARY KEY,
            tratamento_id INTEGER,
            horario_previsto TEXT,
            confirmado_em TEXT,
            FOREIGN KEY (tratamento_id) REFERENCES tratamento(id) ON DELETE CASCADE
        )
    """)
    conexao.commit()
    conexao.close()


def adicionar_usuario(nome, email, senha_hash):
    conexao = conectar()
    cursor = conexao.cursor()
    try:
        cursor.execute("INSERT INTO usuarios (nome, email, senha_hash) VALUES (?, ?, ?)", (nome, email, senha_hash))
        conexao.commit()
        retorno = cursor.lastrowid
    except sqlite3.IntegrityError:
        retorno = None
    finally:
        conexao.close()
    return retorno

def listar_usuario_por_email(email):
    conexao = conectar()
    cursor = conexao.cursor()
    cursor.execute("SELECT * FROM usuarios WHERE email = ?", (email,))
    usuario = cursor.fetchone()
    conexao.close()
    return usuario


def adicionar_medicamento(medicamento, posologia, tempo, usuario_id):
    conexao = conectar()
    cursor = conexao.cursor()
    cursor.execute("INSERT INTO tratamento (medicamento, posologia, tempo, inicio, usuario_id) VALUES (?, ?, ?, ?, ?)", (medicamento, posologia, tempo, datetime.datetime.now().strftime("%Y-%m-%d %H:%M"), usuario_id))
    conexao.commit()
    retorno = cursor.lastrowid
    conexao.close()
    return retorno

def listar_medicamentos(usuario_id):
    conexao = conectar()
    cursor = conexao.cursor()
    cursor.execute("SELECT * FROM tratamento WHERE usuario_id = ?", (usuario_id,))
    medicamentos = cursor.fetchall()
    conexao.close()
    return medicamentos

def listar_medicamento_por_id(id, usuario_id):
    conexao = conectar()
    cursor = conexao.cursor()
    cursor.execute("SELECT * FROM tratamento WHERE id = ? AND usuario_id = ?", (id, usuario_id))
    medicamento = cursor.fetchone()
    conexao.close()
    return medicamento

def atualizar_medicamento(id, medicamento, posologia, tempo, usuario_id):
    conexao = conectar()
    cursor = conexao.cursor()
    cursor.execute("UPDATE tratamento SET medicamento = ?, posologia = ?, tempo = ? WHERE id = ? AND usuario_id = ?", (medicamento, posologia, tempo, id, usuario_id))
    alterou = cursor.rowcount > 0
    conexao.commit()
    conexao.close()
    return alterou

def deletar_medicamento(id, usuario_id):
    conexao = conectar()
    cursor = conexao.cursor()
    cursor.execute("DELETE FROM tratamento WHERE id = ? AND usuario_id = ?", (id, usuario_id))
    apagou = cursor.rowcount > 0
    conexao.commit()
    conexao.close()
    return apagou

def listar_posologia_medicamento(id):
    conexao = conectar()
    cursor = conexao.cursor()
    cursor.execute("SELECT posologia FROM tratamento WHERE id = ?", (id,))
    posologia = cursor.fetchone()
    conexao.close()
    return posologia

def listar_tempo_medicamento(id):
    conexao = conectar()
    cursor = conexao.cursor()
    cursor.execute("SELECT tempo FROM tratamento WHERE id = ?", (id,))
    tempo = cursor.fetchone()
    conexao.close()
    return tempo

def listar_inicio_medicamento(id):
    conexao = conectar()
    cursor = conexao.cursor()
    cursor.execute("SELECT inicio FROM tratamento WHERE id = ?", (id,))
    inicio = cursor.fetchone()
    conexao.close()
    return inicio

def registrar_dose(tratamento_id, horario_previsto):
    conexao = conectar()
    cursor = conexao.cursor()
    cursor.execute("INSERT INTO doses_tomadas (tratamento_id, horario_previsto, confirmado_em) VALUES (?, ?, ?)", (tratamento_id, horario_previsto, datetime.datetime.now().strftime("%Y-%m-%d %H:%M")))
    conexao.commit()
    conexao.close()

def dose_confirmada(tratamento_id, horario_previsto):
    conexao = conectar()
    cursor = conexao.cursor()
    cursor.execute("SELECT confirmado_em FROM doses_tomadas WHERE tratamento_id = ? AND horario_previsto = ?", (tratamento_id, horario_previsto))
    confirmado_em = cursor.fetchone()
    conexao.close()
    return confirmado_em is not None

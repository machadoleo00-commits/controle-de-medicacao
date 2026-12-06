import sqlite3
import datetime

def conectar():
    conexao = sqlite3.connect("tratamento.db")
    conexao.execute("PRAGMA foreign_keys = ON")
    return conexao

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

def listar_medicamentos():
    conexao = conectar()
    cursor = conexao.cursor()
    cursor.execute("SELECT * FROM tratamento")
    medicamentos = cursor.fetchall()
    conexao.close()
    return medicamentos

def listar_medicamento_por_id(id):
    conexao = conectar()
    cursor = conexao.cursor()
    cursor.execute("SELECT * FROM tratamento WHERE id = ?", (id,))
    medicamento = cursor.fetchone()
    conexao.close()
    return medicamento

def atualizar_medicamento(id, medicamento, posologia, tempo):
    conexao = conectar()
    cursor = conexao.cursor()
    cursor.execute("UPDATE tratamento SET medicamento = ?, posologia = ?, tempo = ? WHERE id = ?", (medicamento, posologia, tempo, id))
    conexao.commit()
    conexao.close()

def deletar_medicamento(id):
    conexao = conectar()
    cursor = conexao.cursor()
    cursor.execute("DELETE FROM tratamento WHERE id = ?", (id,))
    conexao.commit()
    conexao.close()

def listar_posologia_medicamento(medicamento):
    conexao = conectar()
    cursor = conexao.cursor()
    cursor.execute("SELECT posologia FROM tratamento WHERE medicamento = ?", (medicamento,))
    posologia = cursor.fetchone()
    conexao.close()
    return posologia

def listar_tempo_medicamento(medicamento):
    conexao = conectar()
    cursor = conexao.cursor()
    cursor.execute("SELECT tempo FROM tratamento WHERE medicamento = ?", (medicamento,))
    tempo = cursor.fetchone()
    conexao.close()
    return tempo

def listar_inicio_medicamento(medicamento):
    conexao = conectar()
    cursor = conexao.cursor()
    cursor.execute("SELECT inicio FROM tratamento WHERE medicamento = ?", (medicamento,))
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

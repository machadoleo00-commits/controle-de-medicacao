from flask import Flask, flash, request, render_template, redirect, session, url_for, abort
import database
from funcoes import *
from werkzeug.security import check_password_hash, generate_password_hash
import os
from dotenv import load_dotenv

load_dotenv()
app = Flask(__name__)
app.secret_key = os.environ["SECRET_KEY"]

@app.route('/', methods=['GET'])
def index():
    medicamentos = resumo_tratamento()
    return render_template('index.html', medicamentos=medicamentos)


@app.route('/cadastro', methods=['GET', 'POST'])
def cadastro():
    if request.method == 'POST':
        email = request.form['email'].strip().lower()
        senha= request.form['senha']
        confirmar_senha = request.form['confirmar_senha']
        nome = request.form['nome'].strip()
        if not nome or not email or not senha:
            flash("Todos os campos são obrigatórios.")
            return render_template('cadastro.html', nome=nome, email=email)
        if len(senha) < 8:
            flash("A senha deve ter pelo menos 8 caracteres.")
            return render_template('cadastro.html', nome=nome, email=email)
        if senha != confirmar_senha:
            flash("As senhas não coincidem.")
            return render_template('cadastro.html', nome=nome, email=email)
        partes = email.split("@")
        if len(partes) != 2 or not partes[0] or "." not in partes[1] or " " in email:
            flash("Digite um e-mail válido.")
            return render_template('cadastro.html', nome=nome, email=email)
        senha_hash = generate_password_hash(senha)
        usuario_id = database.adicionar_usuario(nome, email, senha_hash)
        if usuario_id is None:
            flash("Email já cadastrado.")
            return render_template('cadastro.html', nome=nome, email=email)
        return redirect(url_for('index'))
    return render_template('cadastro.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email'].strip().lower()
        senha = request.form['senha']
        usuario = database.listar_usuario_por_email(email)
        if not usuario:
            flash("Email ou senha incorretos.")
            return render_template('login.html', email=email)
        if not check_password_hash(usuario[3], senha):
            flash("Email ou senha incorretos.")
            return render_template('login.html', email=email)
        session['usuario_id'] = usuario[0]
        return redirect(url_for('index'))
    return render_template('login.html')

@app.route('/logout', methods=['POST'])
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/add', methods=['GET', 'POST'])
def add():
    if request.method == 'POST':
        medicamento = request.form['medicamento']
        posologia = int(request.form['posologia'])
        tempo = int(request.form['tempo'])
        database.adicionar_medicamento(medicamento, posologia, tempo, 1)
        return redirect(url_for('index'))
    return render_template('add.html')

@app.route('/excluir/<int:id>', methods =['POST'])
def excluir(id):
    database.deletar_medicamento(id)
    return redirect(url_for('index'))

@app.route('/editar/<int:id>', methods=['GET', 'POST'])
def editar(id):
    medicamento = database.listar_medicamento_por_id(id)
    if not medicamento:
        abort(404)
    if request.method == 'POST':
        nome = request.form['medicamento']
        posologia = int(request.form['posologia'])
        tempo = int(request.form['tempo'])
        database.atualizar_medicamento(id, nome, posologia, tempo)
        return redirect(url_for('index'))
    return render_template('editar.html', medicamento=medicamento)

@app.route('/tomei/<int:id>', methods=['POST'])
def tomei(id):
    medicamento = database.listar_medicamento_por_id(id)
    if not medicamento:
        abort(404)
    proximo_horario_dose = ultima_dose_passada(medicamento[1])
    horario = formatar_horario_dose(proximo_horario_dose)
    if proximo_horario_dose and not database.dose_confirmada(id, horario):
        database.registrar_dose(id, horario)
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)
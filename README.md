# 💊 Controle de Medicação

![Tela inicial do app](docs/tabela.png)

🚀 **No ar:** https://machadoleo.pythonanywhere.com/ — crie uma conta de teste e experimente.

Aplicação web para cadastrar medicamentos de um tratamento e acompanhar, em uma tabela, **quanto tempo falta para a próxima dose** e **quanto tempo falta para o fim do tratamento**. O app também avisa na hora de tomar cada dose, com **notificação do navegador**, e permite **confirmar** a dose tomada com um botão.

Projeto feito em Python com Flask e SQLite, como parte dos meus estudos de desenvolvimento de software. Tem foco em aprender conceitos de back-end e de integração com o front-end: rotas, formulários, persistência em banco de dados, templates, autenticação, autorização, cálculo com datas e JavaScript.

> **Em evolução:** o app foi transformado em um sistema **multiusuário** e já está **publicado** (deploy no PythonAnywhere). O banco de dados, o cadastro, o login, a proteção das rotas, o isolamento dos dados por usuário, a proteção contra CSRF e uma suíte de testes automatizados já estão prontos. A próxima etapa é Docker. Veja o [roteiro](#-próximos-passos).

---

## 📋 Sumário

- [Funcionalidades](#-funcionalidades)
- [Tecnologias](#-tecnologias)
- [Como funciona o cálculo das doses](#-como-funciona-o-cálculo-das-doses)
- [Como funciona o alarme](#-como-funciona-o-alarme)
- [Estrutura do projeto](#-estrutura-do-projeto)
- [Como executar](#-como-executar)
- [Banco de dados](#-banco-de-dados)
- [Rotas](#-rotas)
- [Limitações conhecidas](#%EF%B8%8F-limitações-conhecidas)
- [Próximos passos](#-próximos-passos)
- [Autor](#-autor)

---

## ✅ Funcionalidades

- **Cadastro** de medicamento com nome, doses por dia (posologia) e duração do tratamento em dias.
- Registro automático da **data e hora de início** do tratamento no momento do cadastro.
- **Listagem** dos medicamentos do usuário em uma tabela com:
  - nome do medicamento e doses por dia;
  - tempo restante até a próxima dose;
  - tempo restante até o fim do tratamento;
  - **estado** da dose atual;
  - botões de ação: editar, excluir e marcar como tomada.
- **Estado de cada dose**, calculado a cada carregamento da página:
  - `Aguardando`: ainda não chegou a hora da próxima dose;
  - `Hora_de_tomar`: do horário da dose até 10 minutos depois;
  - `Atrasado`: passaram mais de 10 minutos e a dose não foi confirmada;
  - `Confirmado`: a dose atual já foi marcada como tomada;
  - `Finalizado`: o tratamento terminou.
- **Confirmação de dose** pelo botão "Marcar como tomada", que aparece só nos estados `Hora_de_tomar` e `Atrasado`. Confirmar a mesma dose duas vezes não cria registro duplicado.
- **Atualização automática** da página de medicamentos a cada 60 segundos.
- **Alertas no navegador**: um botão "Ativar alertas" pede permissão ao usuário, e as notificações do sistema avisam quando uma dose está em `Hora_de_tomar` ou `Atrasado`. O som é o padrão do sistema operacional.
- **Edição** de um medicamento, com o formulário já preenchido. A data de início é preservada.
- **Exclusão** de um medicamento por requisição `POST`, evitando que um simples acesso a um link apague dados. As doses confirmadas do medicamento são apagadas junto (`ON DELETE CASCADE`).
- Durações exibidas em português, sem microssegundos (por exemplo, `3 dias, 19:15:12`).
- Validação básica no formulário: campos obrigatórios e valores numéricos mínimos.
- **Cadastro de usuário** (`/cadastro`):
  - validações no servidor: campos obrigatórios, senha com no mínimo 8 caracteres, confirmação de senha igual à senha e e-mail com formato mínimo válido;
  - e-mail padronizado em minúsculas e sem espaços nas pontas, e único no banco (e-mail repetido é recusado com mensagem);
  - a senha é guardada **apenas como hash** (`werkzeug.security`), nunca em texto puro;
  - mensagens de erro exibidas com `flash`, e o formulário mantém o nome e o e-mail digitados (a senha nunca é devolvida à página).
- **Login e logout** (`/login` e `/logout`):
  - a senha digitada é conferida com `check_password_hash`;
  - e-mail inexistente e senha errada geram **a mesma mensagem**, para não revelar quais e-mails estão cadastrados;
  - o login guarda o `id` do usuário na **sessão do Flask** (cookie assinado com a chave secreta);
  - o logout limpa a sessão e só aceita `POST`, para que um simples link não deslogue ninguém;
  - quem já está logado e abre `/login` ou `/cadastro` é redirecionado para a lista.
- **Rotas protegidas**: um decorator `login_required` bloqueia a lista, o cadastro, a edição, a exclusão e a confirmação de doses para quem não está logado, redirecionando para o login com uma mensagem.
- **Isolamento dos dados por usuário**: toda consulta ao banco filtra pelo dono do tratamento (`usuario_id`). Um usuário nunca vê, edita, exclui ou confirma doses de tratamentos de outra pessoa. Quando o tratamento não é dele, a resposta é **404**, o mesmo de um id inexistente, para não revelar que o registro existe.
- **Página inicial pública** (`/`): apresenta o app e mostra os botões de login e cadastro para quem ainda não entrou; quem já está logado vê um botão para a lista de medicamentos e pode visitá-la a qualquer momento pelo link *Início* do menu.
- **Menu dinâmico**: sem login, aparecem *Início*, *Entrar* e *Cadastro*; com login, aparecem *Início*, *Medicamentos*, *Adicionar Medicamento* e *Sair*.
- **Chave secreta fora do código**: o `SECRET_KEY` é lido de um arquivo `.env` (não versionado), com um `.env.example` de modelo no repositório.
- **Proteção contra CSRF**: todo `POST` exige um token secreto, enviado por um campo escondido em cada formulário (login, cadastro, adicionar, editar, excluir, marcar como tomada e sair). Pedidos sem token válido são recusados, e a pessoa volta à página inicial com um aviso.
- **Cookie de sessão mais restrito**: marcado como `HttpOnly` (o JavaScript da página não consegue lê-lo) e `SameSite=Lax` (o navegador não o envia em formulários vindos de outros sites).
- **Testes automatizados** com pytest: cobrem o cálculo e os estados das doses, o cadastro, o login e o logout, as rotas protegidas, a recusa de `POST` sem token CSRF e o isolamento entre usuários (um usuário recebe 404 ao tentar ver, editar, excluir ou confirmar dose de outro). Cada teste roda num banco temporário, sem tocar no `tratamento.db`.
- **Interface estilizada**: menu, formulários e mensagens com CSS próprio.

## 🛠 Tecnologias

| Tecnologia | Uso |
|---|---|
| Python 3 | Linguagem principal |
| Flask | Servidor web, rotas, sessões e mensagens `flash` |
| Werkzeug | Geração e conferência do hash das senhas (já incluso no Flask) |
| Flask-WTF | Proteção contra CSRF (token em todos os formulários `POST`) |
| python-dotenv | Leitura das variáveis de ambiente a partir do arquivo `.env` |
| pytest | Testes automatizados (somente em desenvolvimento) |
| Jinja2 | Templates HTML com herança, laços e condicionais (já incluso no Flask) |
| SQLite (`sqlite3`) | Banco de dados local, já incluso no Python |
| JavaScript | Leitura do estado das doses e notificações (Notification API) |
| HTML e CSS | Interface, com CSS e JavaScript em arquivos estáticos |

## 🧮 Como funciona o cálculo das doses

O banco guarda a data de início do tratamento, e todos os tempos são calculados a partir dela, sempre a partir do `id` do tratamento:

- **Intervalo entre doses** = `24 horas ÷ doses por dia`. Com 3 doses por dia, o intervalo é de 8 horas.
- **Primeira dose** = início do tratamento + um intervalo.
- **Próxima dose** = primeira dose cujo horário ainda não passou, somando o intervalo dose a dose.
- **Última dose passada** = última dose cujo horário já passou, dentro do período do tratamento.
- **Fim do tratamento** = início + duração em dias.
- Se a próxima dose cairia depois do fim do tratamento, não há mais doses e a tabela mostra **Horário não definido**.
- Se o fim já passou, a tabela mostra **tratamento finalizado**.

## 🔔 Como funciona o alarme

Em vez de manter um processo em segundo plano, o app **recalcula o estado de cada medicamento a cada carregamento da página**, e a página se recarrega sozinha a cada 60 segundos:

1. Para cada medicamento, a função `estado_dose` pega a última dose cujo horário já passou.
2. Ela consulta a tabela `doses_tomadas` para saber se essa dose já foi confirmada.
3. Se não foi, compara o tempo passado com a tolerância de 10 minutos: dentro dela o estado é `Hora_de_tomar`, depois dela é `Atrasado`.
4. A tabela guarda o estado e o nome de cada linha em atributos `data-`, e o `static/alertas.js` os lê e dispara uma notificação para cada dose pendente.
5. Ao clicar em "Marcar como tomada", a rota `POST /tomei/<id>` confere se o tratamento é do usuário logado, recalcula no servidor qual é a dose pendente e a grava como confirmada. O servidor faz esse cálculo para não depender de um horário enviado pelo navegador.

Como a página se recarrega a cada minuto, a notificação **se repete a cada minuto** enquanto a dose estiver pendente.

## 📁 Estrutura do projeto

```
controle-de-medicacao/
├── app.py              # Aplicação Flask: rotas e decorator login_required
├── database.py         # Acesso ao banco SQLite (conexão, tabelas e consultas)
├── funcoes.py          # Regras de negócio: cálculo de doses, estados e formatação
├── static/
│   ├── styles.css      # Estilos da interface
│   └── alertas.js      # Permissão e notificações do navegador
├── templates/
│   ├── base.html       # Layout comum (menu dinâmico, mensagens flash, CSS e blocos)
│   ├── home.html       # Página inicial pública
│   ├── index.html      # Lista de medicamentos, estados e botões
│   ├── add.html        # Formulário de cadastro de medicamento
│   ├── editar.html     # Formulário de edição
│   ├── cadastro.html   # Formulário de cadastro de usuário
│   └── login.html      # Formulário de login
├── tests/
│   ├── conftest.py         # Banco temporário e cliente de teste
│   ├── ajudantes.py        # Funções de apoio (cadastrar, entrar)
│   ├── test_funcoes.py     # Cálculo e estados das doses
│   ├── test_auth.py        # Cadastro, login, rotas protegidas e CSRF
│   └── test_isolamento.py  # Um usuário não acessa dados de outro
├── docs/
│   └── tabela.png      # Captura de tela usada neste README
├── .env.example        # Modelo do arquivo de variáveis de ambiente
├── requirements.txt    # Dependências do projeto
├── requirements-dev.txt # Dependências de desenvolvimento (inclui o pytest)
├── .gitignore
└── README.md
```

Os arquivos `tratamento.db` (banco de dados) e `.env` (segredos) são criados localmente e **não são versionados**.

## 🚀 Como executar

### Pré-requisitos

- [Python 3.10 ou superior](https://www.python.org/downloads/)
- [Git](https://git-scm.com/)
- Um navegador moderno (Chrome, Edge ou Firefox) para as notificações

### Windows (PowerShell)

```powershell
# 1. Clonar o repositório
git clone https://github.com/machadoleo00-commits/controle-de-medicacao.git
cd controle-de-medicacao

# 2. (Opcional, recomendado) Criar e ativar um ambiente virtual
python -m venv .venv
.venv\Scripts\Activate.ps1

# 3. Instalar as dependências
pip install -r requirements.txt

# 4. Criar o arquivo .env a partir do modelo
Copy-Item .env.example .env

# 5. Gerar uma chave secreta e colar no .env, no lugar do valor de exemplo
python -c "import secrets; print(secrets.token_hex(32))"

# 6. Rodar a aplicação
python app.py
```

> Se o PowerShell bloquear a ativação do ambiente virtual, rode `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` e tente de novo. Esse passo é opcional: o app também roda sem ambiente virtual.

### Linux ou macOS

```bash
git clone https://github.com/machadoleo00-commits/controle-de-medicacao.git
cd controle-de-medicacao
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python3 -c "import secrets; print(secrets.token_hex(32))"   # cole o valor no .env
python app.py
```

### Configuração do `.env`

O arquivo `.env` fica na raiz do projeto (ao lado do `app.py`) e tem uma única linha:

```
SECRET_KEY=cole-aqui-a-chave-gerada
```

Sem espaços em volta do `=` e sem aspas. Se o arquivo não existir, o app para ao iniciar com `KeyError: 'SECRET_KEY'`, e isso é proposital: é melhor falhar do que rodar com uma chave vazia. Trocar a chave desconecta todos os usuários logados.

### Acessar

Com o servidor rodando, abra no navegador: **http://127.0.0.1:5000**

Para parar o servidor, use `Ctrl + C` no terminal.

> O app roda com `debug=True`, que recarrega o servidor ao salvar arquivos. Esse modo é apenas para desenvolvimento e não deve ser usado em produção.

### Primeiro uso

1. Na página inicial, clique em **Criar conta** e cadastre um usuário.
2. Entre em **Entrar** com o e-mail e a senha cadastrados.
3. Use **Adicionar Medicamento** e acompanhe os tratamentos em **Medicamentos**.

### Ativar os alertas

1. Na página de medicamentos, clique em **Ativar alertas** e escolha **Permitir** quando o navegador perguntar.
2. Mantenha a página aberta: os alertas só funcionam enquanto ela está aberta no navegador.
3. No Windows, confira se o modo **Não perturbar** (ou Assistente de foco) está desligado e se as notificações do navegador estão ativadas em **Configurações → Sistema → Notificações**, senão o sistema esconde os avisos.

### Rodar os testes

```bash
pip install -r requirements-dev.txt
python -m pytest -v
```

Rode sempre na raiz do projeto. Os testes usam um banco temporário e uma chave secreta de teste, então não dependem do `.env` nem alteram o `tratamento.db`.

## 🗄 Banco de dados

SQLite, arquivo `tratamento.db`, com três tabelas. A função `conectar()`, em `database.py`, ativa as chaves estrangeiras (`PRAGMA foreign_keys = ON`) em toda conexão, e todas as consultas do app a utilizam. As consultas que leem, alteram ou apagam tratamentos filtram sempre pelo `usuario_id` do dono.

**`usuarios`**: as pessoas que usam o app.

| Coluna | Tipo | Descrição |
|---|---|---|
| `id` | INTEGER (chave primária) | Identificador do usuário |
| `nome` | TEXT (obrigatório) | Nome do usuário |
| `email` | TEXT (único, obrigatório) | E-mail, guardado em minúsculas e usado para o login |
| `senha_hash` | TEXT (obrigatório) | Hash da senha (a senha em si nunca é guardada) |

**`tratamento`**: os medicamentos cadastrados.

| Coluna | Tipo | Descrição |
|---|---|---|
| `id` | INTEGER (chave primária) | Identificador do registro |
| `medicamento` | TEXT | Nome do medicamento |
| `posologia` | INTEGER | Número de doses por dia |
| `tempo` | INTEGER | Duração do tratamento, em dias |
| `inicio` | TEXT | Data e hora de início (`AAAA-MM-DD HH:MM`) |
| `usuario_id` | INTEGER (obrigatório) | `id` do dono do tratamento, na tabela `usuarios` (chave estrangeira) |

**`doses_tomadas`**: as doses confirmadas pelo botão.

| Coluna | Tipo | Descrição |
|---|---|---|
| `id` | INTEGER (chave primária) | Identificador do registro |
| `tratamento_id` | INTEGER | `id` do tratamento na tabela `tratamento` (chave estrangeira, com `ON DELETE CASCADE`) |
| `horario_previsto` | TEXT | Horário em que a dose deveria ser tomada (`AAAA-MM-DD HH:MM`) |
| `confirmado_em` | TEXT | Momento em que o botão foi apertado (`AAAA-MM-DD HH:MM`) |

Relações: um usuário tem vários tratamentos, e um tratamento tem várias doses confirmadas. Ao apagar um tratamento, as doses dele são apagadas junto.

As tabelas são criadas automaticamente quando o `database.py` é importado.

## 🌐 Rotas

| Método | Rota | Descrição |
|---|---|---|
| GET | `/` | Página inicial pública (mostra login e cadastro para quem não está logado e um botão para a lista para quem está) |
| GET | `/medicamentos` | Lista os medicamentos do usuário com tempos, estado e ações (requer login) |
| GET | `/cadastro` | Exibe o formulário de cadastro de usuário |
| POST | `/cadastro` | Valida os dados, grava o usuário com a senha em hash e redireciona para `/login` (em caso de erro, reexibe o formulário com a mensagem) |
| GET | `/login` | Exibe o formulário de login |
| POST | `/login` | Confere e-mail e senha, guarda o usuário na sessão e redireciona para `/medicamentos` (em caso de erro, reexibe o formulário com a mensagem) |
| POST | `/logout` | Encerra a sessão e redireciona para `/login` |
| GET | `/add` | Exibe o formulário de cadastro de medicamento (requer login) |
| POST | `/add` | Recebe o formulário, grava o tratamento para o usuário logado e redireciona para `/medicamentos` (requer login) |
| GET | `/editar/<id>` | Exibe o formulário de edição preenchido (404 se o `id` não existir ou não for do usuário; requer login) |
| POST | `/editar/<id>` | Atualiza o medicamento e redireciona para `/medicamentos` (404 se não for do usuário; requer login) |
| POST | `/excluir/<id>` | Exclui o medicamento e redireciona para `/medicamentos` (404 se não for do usuário; requer login) |
| POST | `/tomei/<id>` | Confirma a dose pendente do medicamento (404 se não for do usuário; requer login) |

Todas as rotas `POST` exigem o token CSRF enviado pelos formulários.

## ⚠️ Limitações conhecidas

- **Só a última dose passada é verificada.** Se uma dose for esquecida e a seguinte chegar, a esquecida deixa de aparecer como pendente.
- **Os alertas dependem da página aberta** no navegador. Com a página fechada, não há notificação.
- A notificação **se repete a cada minuto** enquanto a dose estiver pendente, porque a página se recarrega nesse intervalo.
- O som é o padrão do sistema operacional, e não um som do app.
- A primeira dose é considerada **um intervalo após o cadastro**, e não um horário escolhido pelo usuário.
- A exclusão é imediata, sem tela de confirmação.
- O cookie de sessão ainda não é marcado como `Secure`, porque o app roda em HTTP local. Isso entra no deploy com HTTPS (Etapa 8).
- Não há recuperação de senha nem confirmação do e-mail cadastrado.
- Os testes cobrem a lógica das doses, a autenticação e o isolamento entre usuários, mas não o JavaScript dos alertas no navegador.

## 🗺 Próximos passos

Evolução para multiusuário, em etapas:

- [x] **Etapa 1: Banco de dados.** Tabela `usuarios`, chaves estrangeiras e exclusão em cascata das doses
- [x] **Etapa 2: Cadastro de usuário.** Formulário com validações e senha guardada como hash
- [x] **Etapa 3: Login e logout.** Sessão do Flask, menu dinâmico e chave secreta em variável de ambiente
- [x] **Etapa 4: Rotas protegidas e isolamento.** Decorator `login_required`, consultas filtradas pelo dono e página inicial pública
- [x] **Etapa 5: Segurança básica.** Proteção CSRF em todos os formulários e cookie de sessão mais restrito
- [x] **Etapa 6: Testes automatizados** com pytest (estados da dose, cadastro, login, rotas protegidas, CSRF e isolamento entre usuários)
- [ ] **Etapa 7: Docker** (`Dockerfile` e `docker-compose.yml`)
- [x] **Etapa 8: Deploy** ✅ concluída em 15/12/2026 (PythonAnywhere): https://machadoleo.pythonanywhere.com/

Já concluído:

- [x] Cadastro e listagem de medicamentos
- [x] Cálculo da próxima dose e do fim do tratamento
- [x] Editar e excluir medicamentos
- [x] Estado das doses e botão "Marcar como tomada"
- [x] Atualização automática da página
- [x] Alertas com notificação do navegador
- [x] Apagar as confirmações ao excluir um medicamento
- [x] Cadastro de usuários com validações e senha em hash
- [x] Login, logout e sessão
- [x] Chave secreta fora do código, com `.env`
- [x] Estilo visual do menu, dos formulários e das mensagens
- [x] Rotas protegidas e dados separados por usuário
- [x] Cálculos de dose feitos pelo `id` do tratamento, e não pelo nome
- [x] Página inicial pública em `/` e lista em `/medicamentos`
- [x] Proteção contra CSRF nos formulários
- [x] Suíte de testes automatizados com pytest
- [x] Deploy publicado no PythonAnywhere

Melhorias futuras:

- [ ] Verificar também as doses anteriores não confirmadas
- [ ] Controlar a repetição do alerta (uma vez por dose ou em intervalos maiores)
- [ ] Histórico de doses tomadas
- [ ] Confirmação antes de excluir
- [ ] Escolher o horário da primeira dose no formulário
- [ ] Atualização automática e incremental de bulas a partir do uso dos pacientes

## 👤 Autor

**Leonardo Machado de Souza**

- GitHub: [machadoleo00-commits](https://github.com/machadoleo00-commits)
- LinkedIn: [leonardo-machado-de-souza](https://www.linkedin.com/in/leonardo-machado-de-souza-823953341/)

---

⚠️ **Aviso:** este é um projeto de estudo. Ele não substitui a orientação de um médico ou farmacêutico, e não deve ser a única forma de controlar o uso de medicamentos.

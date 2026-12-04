import os
import re
import sqlite3
import unicodedata
from flask import Flask, jsonify, request, render_template, session
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(
    __name__,
    static_folder="../interface",
    static_url_path="/interface"
)

# ATENÇÃO: Defina uma chave secreta segura para as sessões em produção
app.secret_key = os.environ.get("SECRET_KEY", "chave-secreta-escolar-super-segura")

MEDIA_MINIMA = 6.0
DB_PATH = os.path.join(os.path.dirname(__file__), "..", "banco_de_dados", "escola.db")


def conectar_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def inicializar_banco():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = conectar_db()
    cursor = conn.cursor()

    # Tabela de Professores (Autenticação e Recuperação)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS professores (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            usuario TEXT UNIQUE NOT NULL,
            senha TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS alunos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            idade INTEGER NOT NULL,
            turma TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS notas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            aluno_id INTEGER NOT NULL,
            descricao TEXT NOT NULL,
            valor REAL NOT NULL,
            FOREIGN KEY (aluno_id) REFERENCES alunos (id) ON DELETE CASCADE
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS frequencia (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            aluno_id INTEGER NOT NULL,
            data TEXT NOT NULL,
            situacao TEXT NOT NULL,
            FOREIGN KEY (aluno_id) REFERENCES alunos (id) ON DELETE CASCADE
        )
    """)

    conn.commit()
    conn.close()
    print("Banco de dados SQLite inicializado com sucesso!")


def normalizar(texto):
    if not texto:
        return ""
    texto = " ".join(str(texto).split())
    sem_acentos = "".join(
        c for c in unicodedata.normalize("NFKD", texto)
        if not unicodedata.combining(c)
    )
    return sem_acentos.casefold()


def validar_texto_alfanumerico(texto):
    """Garante que o texto contém letras reais e não apenas símbolos, pontos, vírgulas ou números."""
    if not texto:
        return False
    # Remove espaços e pontuações comuns para checar se sobram letras
    limpo = re.sub(r'[\s.,\-_/\\()]+', '', texto)
    if not limpo or limpo.isdigit():
        return False
    # Precisa ter pelo menos algum caractere alfabético
    return any(c.isalpha() for c in texto)


# --- ROTAS DE AUTENTICAÇÃO ---

@app.route("/api/auth/registrar", methods=["POST"])
def registrar_professor():
    dados = request.json or {}
    usuario = dados.get("usuario", "").strip()
    senha = dados.get("senha", "").strip()

    if not usuario or not senha:
        return jsonify({"erro": "Usuário e senha são obrigatórios."}), 400

    if len(senha) < 4:
        return jsonify({"erro": "A senha deve ter pelo menos 4 caracteres."}), 400

    conn = conectar_db()
    cursor = conn.cursor()
    try:
        senha_hash = generate_password_hash(senha)
        cursor.execute("INSERT INTO professores (usuario, senha) VALUES (?, ?)", (usuario, senha_hash))
        conn.commit()
    except sqlite3.IntegrityError:
        conn.close()
        return jsonify({"erro": "Este nome de usuário já está cadastrado."}), 400
    
    conn.close()
    return jsonify({"mensagem": "Professor cadastrado com sucesso!"})


@app.route("/api/auth/login", methods=["POST"])
def login_professor():
    dados = request.json or {}
    usuario = dados.get("usuario", "").strip()
    senha = dados.get("senha", "").strip()

    conn = conectar_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM professores WHERE usuario = ?", (usuario,))
    prof = cursor.fetchone()
    conn.close()

    if not prof or not check_password_hash(prof["senha"], senha):
        return jsonify({"erro": "Usuário ou senha incorretos."}), 401

    session["professor_id"] = prof["id"]
    session["usuario"] = prof["usuario"]
    return jsonify({"mensagem": "Login realizado com sucesso!"})


@app.route("/api/auth/logout", methods=["POST"])
def logout_professor():
    session.clear()
    return jsonify({"mensagem": "Logout realizado com sucesso!"})


@app.route("/api/auth/verificar", methods=["GET"])
def verificar_sessao():
    if "professor_id" in session:
        return jsonify({"autenticado": True, "usuario": session["usuario"]})
    return jsonify({"autenticado": False}), 401


# --- ROTAS PRINCIPAIS (Protegidas) ---

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/alunos", methods=["GET"])
def listar_alunos():
    if "professor_id" not in session:
        return jsonify({"erro": "Acesso não autorizado. Faça login."}), 401

    conn = conectar_db()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM alunos")
    alunos_rows = cursor.fetchall()

    resultado = []
    for row in alunos_rows:
        aluno_id = row["id"]

        cursor.execute("SELECT id, descricao, valor FROM notas WHERE aluno_id = ?", (aluno_id,))
        notas = [{"id": n["id"], "descricao": n["descricao"], "valor": n["valor"]} for n in cursor.fetchall()]

        cursor.execute("SELECT data, situacao FROM frequencia WHERE aluno_id = ?", (aluno_id,))
        frequencia = {f["data"]: f["situacao"] for f in cursor.fetchall()}

        resultado.append({
            "id": aluno_id,
            "nome": row["nome"],
            "idade": row["idade"],
            "turma": row["turma"],
            "notas": notas,
            "frequencia": frequencia
        })

    conn.close()
    return jsonify(resultado)


@app.route("/api/alunos", methods=["POST"])
def cadastrar_aluno():
    if "professor_id" not in session:
        return jsonify({"erro": "Acesso não autorizado."}), 401

    dados = request.json or {}
    nome = " ".join(str(dados.get("nome", "")).split())
    idade = dados.get("idade")
    turma = " ".join(str(dados.get("turma", "")).split())

    if not nome or not turma or idade is None:
        return jsonify({"erro": "Preencha todos os campos obrigatórios."}), 400

    # Validação rigorosa contra pontuações excessivas ou caracteres inválidos
    if not validar_texto_alfanumerico(nome) or not validar_texto_alfanumerico(turma):
        return jsonify({"erro": "Nome e Turma devem conter letras válidas e não apenas símbolos, pontos ou vírgulas."}), 400

    try:
        idade_int = int(idade)
    except (ValueError, TypeError):
        return jsonify({"erro": "Idade inválida."}), 400

    conn = conectar_db()
    cursor = conn.cursor()

    cursor.execute("SELECT id, nome, turma FROM alunos")
    for a in cursor.fetchall():
        if normalizar(a["nome"]) == normalizar(nome) and normalizar(a["turma"]) == normalizar(turma):
            conn.close()
            return jsonify({"erro": "Já existe um aluno com esse nome nessa turma."}), 400

    cursor.execute(
        "INSERT INTO alunos (nome, idade, turma) VALUES (?, ?, ?)",
        (nome, idade_int, turma)
    )
    conn.commit()
    novo_id = cursor.lastrowid
    conn.close()

    return jsonify({
        "mensagem": f'Aluno "{nome}" cadastrado com sucesso na turma {turma}!',
        "id": novo_id
    })


@app.route("/api/alunos/<int:aluno_id>", methods=["DELETE"])
def remover_aluno(aluno_id):
    if "professor_id" not in session:
        return jsonify({"erro": "Acesso não autorizado."}), 401

    conn = conectar_db()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM alunos WHERE id = ?", (aluno_id,))
    conn.commit()
    conn.close()
    return jsonify({"mensagem": "Aluno removido com sucesso!"})


@app.route("/api/alunos/<int:aluno_id>/notas", methods=["POST"])
def adicionar_nota(aluno_id):
    if "professor_id" not in session:
        return jsonify({"erro": "Acesso não autorizado."}), 401

    dados = request.json or {}
    descricao = " ".join(str(dados.get("descricao", "")).split())
    valor = dados.get("valor")

    if not descricao or valor is None:
        return jsonify({"erro": "Descrição e valor da nota são obrigatórios."}), 400

    # Validação para impedir que a descrição/disciplina seja apenas números
    if not validar_texto_alfanumerico(descricao):
        return jsonify({"erro": "A disciplina/descrição não pode conter apenas números ou símbolos."}), 400

    try:
        valor_float = float(str(valor).replace(",", "."))
    except ValueError:
        return jsonify({"erro": "Valor da nota inválido."}), 400

    conn = conectar_db()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO notas (aluno_id, descricao, valor) VALUES (?, ?, ?)",
        (aluno_id, descricao, valor_float)
    )
    conn.commit()
    conn.close()
    return jsonify({"mensagem": "Nota registrada com sucesso!"})


@app.route("/api/notas/<int:nota_id>", methods=["PUT"])
def editar_nota(nota_id):
    if "professor_id" not in session:
        return jsonify({"erro": "Acesso não autorizado."}), 401

    dados = request.json or {}
    valor = dados.get("valor")

    if valor is None:
        return jsonify({"erro": "Informe o novo valor da nota."}), 400

    try:
        valor_float = float(str(valor).replace(",", "."))
    except ValueError:
        return jsonify({"erro": "Valor da nota inválido."}), 400

    conn = conectar_db()
    cursor = conn.cursor()
    cursor.execute("UPDATE notas SET valor = ? WHERE id = ?", (valor_float, nota_id))
    conn.commit()
    conn.close()
    return jsonify({"mensagem": "Nota corrigida com sucesso!"})


@app.route("/api/notas/<int:nota_id>", methods=["DELETE"])
def remover_nota(nota_id):
    if "professor_id" not in session:
        return jsonify({"erro": "Acesso não autorizado."}), 401

    conn = conectar_db()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM notas WHERE id = ?", (nota_id,))
    conn.commit()
    conn.close()
    return jsonify({"mensagem": "Nota removida com sucesso!"})


@app.route("/api/alunos/<int:aluno_id>/frequencia", methods=["POST"])
def registrar_frequencia(aluno_id):
    if "professor_id" not in session:
        return jsonify({"erro": "Acesso não autorizado."}), 401

    dados = request.json or {}
    data = dados.get("data", "").strip()
    situacao = dados.get("situacao", "").strip()

    if not data or situacao not in ("P", "F"):
        return jsonify({"erro": "Data e situação válidas são obrigatórias."}), 400

    conn = conectar_db()
    cursor = conn.cursor()

    cursor.execute("SELECT id FROM frequencia WHERE aluno_id = ? AND data = ?", (aluno_id, data))
    if cursor.fetchone():
        conn.close()
        return jsonify({"erro": "Já existe uma chamada registrada para esse aluno nessa data."}), 400

    cursor.execute(
        "INSERT INTO frequencia (aluno_id, data, situacao) VALUES (?, ?, ?)",
        (aluno_id, data, situacao)
    )
    conn.commit()
    conn.close()
    return jsonify({"mensagem": "Chamada registrada com sucesso!"})


if __name__ == "__main__":
    inicializar_banco()
    app.run(host="0.0.0.0", port=5000, debug=False)
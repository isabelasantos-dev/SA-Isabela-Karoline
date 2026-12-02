import os
import sqlite3
import unicodedata
from flask import Flask, jsonify, request, render_template

app = Flask(
    __name__,
    static_folder="../interface",
    static_url_path="/interface"
)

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


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/alunos", methods=["GET"])
def listar_alunos():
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
    dados = request.json
    nome = " ".join(str(dados.get("nome", "")).split())
    idade = dados.get("idade")
    turma = " ".join(str(dados.get("turma", "")).split())

    if not nome or not turma or idade is None:
        return jsonify({"erro": "Preencha todos os campos obrigatórios."}), 400

    conn = conectar_db()
    cursor = conn.cursor()

    cursor.execute("SELECT id, nome, turma FROM alunos")
    for a in cursor.fetchall():
        if normalizar(a["nome"]) == normalizar(nome) and normalizar(a["turma"]) == normalizar(turma):
            conn.close()
            return jsonify({"erro": "Já existe um aluno com esse nome nessa turma."}), 400

    cursor.execute(
        "INSERT INTO alunos (nome, idade, turma) VALUES (?, ?, ?)",
        (nome, int(idade), turma)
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
    conn = conectar_db()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM alunos WHERE id = ?", (aluno_id,))
    conn.commit()
    conn.close()
    return jsonify({"mensagem": "Aluno removido com sucesso!"})


@app.route("/api/alunos/<int:aluno_id>/notas", methods=["POST"])
def adicionar_nota(aluno_id):
    dados = request.json
    descricao = " ".join(str(dados.get("descricao", "")).split())
    valor = dados.get("valor")

    if not descricao or valor is None:
        return jsonify({"erro": "Descrição e valor da nota são obrigatórios."}), 400

    conn = conectar_db()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO notas (aluno_id, descricao, valor) VALUES (?, ?, ?)",
        (aluno_id, descricao, float(valor))
    )
    conn.commit()
    conn.close()
    return jsonify({"mensagem": "Nota registrada com sucesso!"})


@app.route("/api/notas/<int:nota_id>", methods=["PUT"])
def editar_nota(nota_id):
    dados = request.json
    valor = dados.get("valor")

    if valor is None:
        return jsonify({"erro": "Informe o novo valor da nota."}), 400

    conn = conectar_db()
    cursor = conn.cursor()
    cursor.execute("UPDATE notas SET valor = ? WHERE id = ?", (float(valor), nota_id))
    conn.commit()
    conn.close()
    return jsonify({"mensagem": "Nota corrigida com sucesso!"})


@app.route("/api/notas/<int:nota_id>", methods=["DELETE"])
def remover_nota(nota_id):
    conn = conectar_db()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM notas WHERE id = ?", (nota_id,))
    conn.commit()
    conn.close()
    return jsonify({"mensagem": "Nota removida com sucesso!"})


@app.route("/api/alunos/<int:aluno_id>/frequencia", methods=["POST"])
def registrar_frequencia(aluno_id):
    dados = request.json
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
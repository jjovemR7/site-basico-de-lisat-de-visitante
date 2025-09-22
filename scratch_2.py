import sqlite3
import os
from flask import Flask, render_template, request, url_for, session, redirect

# Caminho absoluto para o banco de dados
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "database.db")

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "chave_secreta_Segura")
# Em produção, defina SECRET_KEY como variável de ambiente

def init_db():
    """Cria o banco de dados e a tabela de convidados, se não existir."""
    with sqlite3.connect(DB_PATH) as conn:
        c = conn.cursor()
        c.execute("""
            CREATE TABLE IF NOT EXISTS convidados (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL
            )
        """)
        conn.commit()

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/confirmar", methods=["POST"])
def confirmar():
    nome = request.form.get("nome", "").strip()
    if nome:
        with sqlite3.connect(DB_PATH) as conn:
            c = conn.cursor()
            c.execute("INSERT INTO convidados (nome) VALUES (?)", (nome,))
            conn.commit()
    return redirect(url_for("index"))

@app.route("/admin", methods=["GET", "POST"])
def admin():
    if request.method == "POST":
        senha = request.form.get("senha", "").strip()
        if senha == "110848":  # senha fixa apenas para exemplo
            session["admin"] = True
            return redirect(url_for("admin_area"))
        else:
            return render_template("login.html", erro="Senha inválida")
    return render_template("login.html")

@app.route("/admin/area")
def admin_area():
    if not session.get("admin"):
        return redirect(url_for("admin"))

    with sqlite3.connect(DB_PATH) as conn:
        c = conn.cursor()
        c.execute("SELECT * FROM convidados ORDER BY id DESC")
        convidados = c.fetchall()

    return render_template("admin.html", convidados=convidados)

@app.route("/admin/remover/<int:convidado_id>", methods=["POST"])
def remover_convidado(convidado_id):
    if not session.get("admin"):
        return redirect(url_for("admin"))
    with sqlite3.connect(DB_PATH) as conn:
        c = conn.cursor()
        c.execute("DELETE FROM convidados WHERE id = ?", (convidado_id,))
        conn.commit()
    return redirect(url_for("admin_area"))

@app.route("/logout")
def logout():
    session.pop("admin", None)
    return redirect(url_for("index"))

if __name__ == "__main__":
    init_db()
    app.run(debug=True)

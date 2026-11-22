import os
import sqlite3
import secrets
import urllib.request
import urllib.error
import json
from datetime import datetime
from functools import wraps
from flask import Flask, request, jsonify, render_template, session, redirect, url_for, g
from werkzeug.security import generate_password_hash, check_password_hash

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DB_PATH = os.path.join(BASE_DIR, "dchat.db")
app = Flask(__name__)
app.secret_key = os.environ.get("DCHAT_SECRET_KEY") or secrets.token_hex(32)
app.config.update(SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Lax")

AI_API_KEY = os.environ.get("DCHAT_AI_API_KEY", "").strip()
AI_BASE_URL = os.environ.get("DCHAT_AI_BASE_URL", "https://api.x.ai/v1").rstrip("/")
AI_MODEL = os.environ.get("DCHAT_AI_MODEL", "grok-3-mini")
AI_ENABLED = os.environ.get("DCHAT_AI_ENABLED", "true").lower() in ("1", "true", "yes", "sim")

def db():
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db

@app.teardown_appcontext
def close_db(_error=None):
    conn = g.pop("db", None)
    if conn is not None:
        conn.close()

def init_db():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("PRAGMA foreign_keys = ON")
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            display_name TEXT NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sender_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            recipient_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            body TEXT NOT NULL,
            created_at TEXT NOT NULL
        );
        CREATE INDEX IF NOT EXISTS idx_messages_pair ON messages(sender_id, recipient_id, id);
        """)
        # Demo users are only added when the database is first created.
        count = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
        if count == 0:
            now = datetime.now().isoformat(timespec="seconds")
            demos = [
                ("ana", "Ana Silva", "ana123"),
                ("lucas", "Lucas Ferreira", "lucas123"),
                ("camila", "Camila Souza", "camila123"),
            ]
            for username, display_name, password in demos:
                conn.execute("INSERT INTO users(username, display_name, password_hash, created_at) VALUES(?,?,?,?)",
                             (username, display_name, generate_password_hash(password), now))
            ids = {r[1]: r[0] for r in conn.execute("SELECT id, username FROM users").fetchall()}
            samples = [
                (ids["ana"], ids["lucas"], "Oi, Lucas! Você conseguiu acessar o material da aula?"),
                (ids["lucas"], ids["ana"], "Consegui sim! Obrigado por perguntar 😊"),
                (ids["ana"], ids["lucas"], "Imagina! Até a próxima aula."),
            ]
            for sender, recipient, body in samples:
                conn.execute("INSERT INTO messages(sender_id, recipient_id, body, created_at) VALUES(?,?,?,?)",
                             (sender, recipient, body, now))
        conn.commit()

def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not session.get("user_id"):
            return jsonify({"error": "Faça login para continuar."}), 401
        return fn(*args, **kwargs)
    return wrapper

def current_user():
    return db().execute("SELECT id, username, display_name FROM users WHERE id=?", (session["user_id"],)).fetchone()

@app.after_request
def security_headers(response):
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "same-origin"
    response.headers["Cache-Control"] = "no-store"
    return response

@app.route("/")
def index():
    if session.get("user_id"):
        return render_template("chat.html")
    return render_template("login.html")

@app.post("/api/register")
def register():
    data = request.get_json(silent=True) or {}
    username = str(data.get("username", "")).strip().lower()
    display_name = str(data.get("display_name", "")).strip()
    password = str(data.get("password", ""))
    if not (3 <= len(username) <= 24 and username.replace("_", "").isalnum()):
        return jsonify(error="Use um usuário de 3 a 24 caracteres (letras, números ou _)."), 400
    if not display_name or len(display_name) > 60:
        return jsonify(error="Informe seu nome (até 60 caracteres)."), 400
    if len(password) < 8:
        return jsonify(error="A senha precisa ter pelo menos 8 caracteres."), 400
    try:
        cur = db().execute(
            "INSERT INTO users(username, display_name, password_hash, created_at) VALUES(?,?,?,?)",
            (username, display_name, generate_password_hash(password), datetime.now().isoformat(timespec="seconds"))
        )
        db().commit()
        session.clear()
        session["user_id"] = cur.lastrowid
        return jsonify(ok=True)
    except sqlite3.IntegrityError:
        return jsonify(error="Esse nome de usuário já está em uso."), 409

@app.post("/api/login")
def login():
    data = request.get_json(silent=True) or {}
    username = str(data.get("username", "")).strip().lower()
    password = str(data.get("password", ""))
    user = db().execute("SELECT * FROM users WHERE username=?", (username,)).fetchone()
    if not user or not check_password_hash(user["password_hash"], password):
        return jsonify(error="Usuário ou senha inválidos."), 401
    session.clear()
    session["user_id"] = user["id"]
    return jsonify(ok=True)

@app.post("/api/logout")
def logout():
    session.clear()
    return jsonify(ok=True)

@app.get("/api/me")
@login_required
def me():
    u = current_user()
    return jsonify(id=u["id"], username=u["username"], display_name=u["display_name"])

@app.get("/api/users")
@login_required
def users():
    rows = db().execute("""
        SELECT u.id, u.username, u.display_name,
          (SELECT body FROM messages m WHERE
             (m.sender_id=u.id AND m.recipient_id=?) OR
             (m.sender_id=? AND m.recipient_id=u.id)
           ORDER BY m.id DESC LIMIT 1) AS last_message,
          (SELECT created_at FROM messages m WHERE
             (m.sender_id=u.id AND m.recipient_id=?) OR
             (m.sender_id=? AND m.recipient_id=u.id)
           ORDER BY m.id DESC LIMIT 1) AS last_time
        FROM users u WHERE u.id != ? ORDER BY COALESCE(last_time, u.created_at) DESC, u.display_name
    """, (session["user_id"], session["user_id"], session["user_id"], session["user_id"], session["user_id"])).fetchall()
    return jsonify([dict(r) for r in rows])

@app.get("/api/messages/<int:other_id>")
@login_required
def get_messages(other_id):
    exists = db().execute("SELECT id FROM users WHERE id=?", (other_id,)).fetchone()
    if not exists or other_id == session["user_id"]:
        return jsonify(error="Contato inválido."), 404
    rows = db().execute("""
      SELECT m.id, m.sender_id, m.recipient_id, m.body, m.created_at,
             u.display_name AS sender_name
      FROM messages m JOIN users u ON u.id=m.sender_id
      WHERE (m.sender_id=? AND m.recipient_id=?) OR (m.sender_id=? AND m.recipient_id=?)
      ORDER BY m.id ASC LIMIT 500
    """, (session["user_id"], other_id, other_id, session["user_id"])).fetchall()
    return jsonify([dict(r) for r in rows])

def ask_ai(history, user_message):
    if not (AI_ENABLED and AI_API_KEY):
        return None
    system_prompt = (
        "Você é o assistente opcional do D Chat. Responda em português brasileiro, "
        "com educação, clareza e concisão. Deixe claro quando não souber algo."
    )
    messages = [{"role": "system", "content": system_prompt}]
    for item in history[-12:]:
        messages.append({"role": "assistant" if item["sender_id"] == 0 else "user", "content": item["body"]})
    messages.append({"role": "user", "content": user_message})
    payload = json.dumps({"model": AI_MODEL, "messages": messages, "temperature": 0.7}).encode()
    req = urllib.request.Request(
        AI_BASE_URL + "/chat/completions", data=payload, method="POST",
        headers={"Authorization": "Bearer " + AI_API_KEY, "Content-Type": "application/json"}
    )
    try:
        with urllib.request.urlopen(req, timeout=35) as response:
            data = json.loads(response.read().decode("utf-8"))
        return data["choices"][0]["message"]["content"].strip()
    except (urllib.error.URLError, urllib.error.HTTPError, KeyError, IndexError, ValueError, TimeoutError):
        return None

@app.post("/api/messages/<int:other_id>")
@login_required
def send_message(other_id):
    data = request.get_json(silent=True) or {}
    body = str(data.get("body", "")).strip()
    if not body:
        return jsonify(error="Digite uma mensagem."), 400
    if len(body) > 4000:
        return jsonify(error="A mensagem deve ter no máximo 4.000 caracteres."), 400
    if other_id == session["user_id"] or not db().execute("SELECT id FROM users WHERE id=?", (other_id,)).fetchone():
        return jsonify(error="Contato inválido."), 404
    now = datetime.now().isoformat(timespec="seconds")
    db().execute("INSERT INTO messages(sender_id, recipient_id, body, created_at) VALUES(?,?,?,?)",
                 (session["user_id"], other_id, body, now))
    db().commit()
    return jsonify(ok=True)

@app.post("/api/ai")
@login_required
def ai_reply():
    data = request.get_json(silent=True) or {}
    prompt = str(data.get("body", "")).strip()
    if not prompt:
        return jsonify(error="Digite uma pergunta para a IA."), 400
    if not AI_API_KEY:
        return jsonify(error="IA não configurada. Defina DCHAT_AI_API_KEY nas variáveis de ambiente."), 503
    answer = ask_ai([], prompt)
    if not answer:
        return jsonify(error="Não foi possível obter resposta da IA. Verifique a chave, o modelo e a conexão."), 502
    return jsonify(answer=answer)

@app.get("/health")
def health():
    return jsonify(status="ok", app="D Chat")

if __name__ == "__main__":
    init_db()

    # 0.0.0.0 permite que outros computadores da rede acessem o servidor.
    HOST = os.environ.get("DCHAT_HOST", "0.0.0.0")
    PORT = int(os.environ.get("PORT", "8501"))

    print("\\nD Chat iniciado!")
    print(f"Neste computador: http://127.0.0.1:{PORT}")
    print(f"Em outros computadores: http://IP_DO_SERVIDOR:{PORT}")
    print("Use o IPv4 do computador servidor no lugar de IP_DO_SERVIDOR.")
    print("Pressione Ctrl+C para encerrar.\\n")

    app.run(host=HOST, port=PORT, debug=False)

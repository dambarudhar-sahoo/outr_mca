import os, re
import pymysql
from flask import Flask, request, jsonify, session
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__, static_folder="static", static_url_path="")
app.secret_key = os.environ.get("SECRET_KEY", "change-this-secret")
app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=os.environ.get("COOKIE_SECURE") == "1",  # set to 1 on HTTPS hosts
)
EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def db():
    kw = dict(
        host=os.environ.get("DB_HOST", "localhost"),
        port=int(os.environ.get("DB_PORT", "3306")),
        user=os.environ.get("DB_USER", "root"),
        password=os.environ.get("DB_PASSWORD", ""),
        database=os.environ.get("DB_NAME", "outr_mca"),
        cursorclass=pymysql.cursors.DictCursor,
        autocommit=True,
    )
    ca = os.environ.get("DB_SSL_CA")  # needed by cloud databases such as TiDB
    if ca:
        kw.update(ssl_ca=ca, ssl_verify_cert=True, ssl_verify_identity=True)
    return pymysql.connect(**kw)


def err(msg, code=400):
    return jsonify(error=msg), code


@app.get("/")
def index():
    return app.send_static_file("index.html")


@app.post("/api/register")
def register():
    d = request.get_json(silent=True) or {}
    name = (d.get("name") or "").strip()
    email = (d.get("email") or "").strip().lower()
    pw = d.get("password") or ""
    if len(name) < 2 or not EMAIL.match(email) or len(pw) < 8:
        return err("Enter a name, a valid email and a password of 8+ characters.")
    try:
        with db() as con, con.cursor() as cur:
            cur.execute(
                "INSERT INTO users (name, email, password_hash) VALUES (%s, %s, %s)",
                (name, email, generate_password_hash(pw)),
            )
    except pymysql.err.IntegrityError:
        return err("This email is already registered. Please log in.", 409)
    except pymysql.MySQLError as e:
        app.logger.error("Database error: %s", e)
        return err("Database error.", 500)
    session["user"] = {"name": name, "email": email}
    return jsonify(user=session["user"])


@app.post("/api/login")
def login():
    d = request.get_json(silent=True) or {}
    email = (d.get("email") or "").strip().lower()
    pw = d.get("password") or ""
    try:
        with db() as con, con.cursor() as cur:
            cur.execute("SELECT name, email, password_hash FROM users WHERE email=%s", (email,))
            row = cur.fetchone()
    except pymysql.MySQLError as e:
        app.logger.error("Database error: %s", e)
        return err("Database error.", 500)
    if not row or not check_password_hash(row["password_hash"], pw):
        return err("Invalid email or password.", 401)
    session["user"] = {"name": row["name"], "email": row["email"]}
    return jsonify(user=session["user"])


@app.post("/api/logout")
def logout():
    session.clear()
    return jsonify(ok=True)


@app.get("/api/me")
def me():
    u = session.get("user")
    return (jsonify(user=u) if u else err("Not logged in.", 401))


if __name__ == "__main__":
    app.run(debug=True)

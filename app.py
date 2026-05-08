from flask import Flask, request, redirect, render_template
import os
import time
import psycopg2

app = Flask(__name__)

DB_HOST = os.getenv("DB_HOST", "db")
DB_NAME = os.getenv("DB_NAME", "notesdb")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD", "postgres")

def get_conn(retries=20, delay=1):
    last_error = None
    for _ in range(retries):
        try:
            return psycopg2.connect(
                host=DB_HOST,
                database=DB_NAME,
                user=DB_USER,
                password=DB_PASSWORD
            )
        except psycopg2.OperationalError as e:
            last_error = e
            time.sleep(delay)
    raise last_error

def init_db():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS notes (
            id SERIAL PRIMARY KEY,
            content TEXT NOT NULL
        )
    """)
    conn.commit()
    cur.close()
    conn.close()

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        note = request.form.get("note", "").strip()
        if note:
            conn = get_conn()
            cur = conn.cursor()
            cur.execute("INSERT INTO notes (content) VALUES (%s)", (note,))
            conn.commit()
            cur.close()
            conn.close()
        return redirect("/")

    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT id, content FROM notes ORDER BY id DESC")
    notes = cur.fetchall()
    cur.close()
    conn.close()
    return render_template("index.html", notes=notes)

@app.route("/delete/<int:note_id>")
def delete(note_id):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("DELETE FROM notes WHERE id = %s", (note_id,))
    conn.commit()
    cur.close()
    conn.close()
    return redirect("/")

if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=8000)

import sqlite3, socket
from datetime import datetime
from flask import Flask, request, redirect, render_template_string

DB = "/data/app/app.db"
app = Flask(__name__)

def db():
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    return c

with db() as c:
    c.execute("CREATE TABLE IF NOT EXISTS records (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, note TEXT, created_at TEXT NOT NULL)")

PAGE = """
<!doctype html><title>DR Demo App</title>
<body style="font-family:Arial;max-width:720px;margin:30px auto">
<h2>DR Demo App</h2>
<p><a href="/">Home</a> | <a href="/dashboard">Dashboard</a> | <a href="/add">Add Record</a> | <a href="/records">Records</a></p><hr>
{{ body|safe }}
</body>
"""

def page(body):
    return render_template_string(PAGE, body=body)

@app.route("/")
def home():
    return page("<p>Sample application for the EC2 backup and disaster recovery project.</p>")

@app.route("/dashboard")
def dashboard():
    with db() as c:
        n = c.execute("SELECT COUNT(*) FROM records").fetchone()[0]
        last = c.execute("SELECT created_at FROM records ORDER BY id DESC LIMIT 1").fetchone()
    return page(f"<p>Host: <b>{socket.gethostname()}</b></p><p>Total records: <b>{n}</b></p><p>Latest record: <b>{last[0] if last else 'none'}</b></p><p>Database: {DB}</p>")

@app.route("/add", methods=["GET", "POST"])
def add():
    if request.method == "POST":
        with db() as c:
            c.execute("INSERT INTO records (name, note, created_at) VALUES (?,?,?)",
                      (request.form["name"], request.form["note"], datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
        return redirect("/records")
    return page('<form method="post">Name: <input name="name" required><br><br>Note: <input name="note"><br><br><button>Save</button></form>')

@app.route("/records")
def records():
    with db() as c:
        rows = c.execute("SELECT * FROM records ORDER BY id").fetchall()
    body = "<table border=1 cellpadding=6><tr><th>ID</th><th>Name</th><th>Note</th><th>Created</th></tr>"
    body += "".join(f"<tr><td>{r['id']}</td><td>{r['name']}</td><td>{r['note']}</td><td>{r['created_at']}</td></tr>" for r in rows)
    return page(body + "</table>")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)

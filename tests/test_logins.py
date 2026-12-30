import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHECK = """
import sqlite3, sys
sys.path.insert(0, {root!r})
import app
from werkzeug.security import generate_password_hash
app.app.config["TESTING"] = True

def sign_in(name, password):
    return app.app.test_client().post("/login", data=dict(username=name, password=password)).status_code

app.init_db()
assert sign_in("admin", "admin123") == 200, "published password must not work"
assert sign_in("admin", "chosen-by-owner") == 302

with app.db() as conn:
    conn.execute("UPDATE users SET password_hash=?", (generate_password_hash("admin123"),))
assert sign_in("admin", "admin123") == 302
app.init_db()
assert sign_in("admin", "admin123") == 200, "an old published password must be replaced"
"""


def test_published_passwords_do_not_work(tmp_path):
    import shutil

    copy = tmp_path / "app"
    shutil.copytree(ROOT, copy, ignore=shutil.ignore_patterns("data", ".git", "venv", ".venv"))
    env = {**os.environ, "ADMIN_PASSWORD": "chosen-by-owner"}
    subprocess.run([sys.executable, "-c", CHECK.format(root=str(copy))], check=True, env=env, cwd=copy)

import os
import signal
import sqlite3
import sys

from flask import Flask, g, redirect, render_template, request


def handle_sigterm(signum, frame):
    print("SIGTERM received")
    sys.exit(0)


app = Flask(__name__)
app.config["DATABASE"] = os.path.join('data', 'flaskr.sqlite')
signal.signal(signal.SIGTERM, handle_sigterm)


def get_db():
    if 'db' not in g:
        g.db = sqlite3.connect(
            app.config['DATABASE'],
            detect_types=sqlite3.PARSE_DECLTYPES
        )
        g.db.row_factory = sqlite3.Row

    return g.db


def close_db(e=None):
    db = g.pop('db', None)

    if db is not None:
        db.close()


def init_db():
    db = get_db()

    with app.open_resource('schema.sql') as f:
        db.executescript(f.read().decode('utf8'))


def init_app(app):
    app.teardown_appcontext(close_db)


with app.app_context():
    if not os.path.exists(app.config["DATABASE"]):
        os.makedirs('data', exist_ok=True)
        init_db()
        print(' * Database initialized')
    else:
        print(' * Database already exists')


@app.route("/", methods=['GET'])
def home():
    # tasks = mongo.db.tasks.find()
    db = get_db()
    tasks = db.execute("SELECT * FROM todo").fetchall()
    return render_template(
        "index.html",
        tasks=tasks,
        n_tasks=len(tasks))


@app.route("/", methods=['POST'])
def new_task():
    db = get_db()
    db.execute(
        "INSERT INTO todo (task) VALUES (?)", (request.form['task'],)
    )
    db.commit()
    return redirect('/')


@app.route("/delete", methods=['POST'])
def delete_task():
    db = get_db()
    db.execute(
        "DELETE FROM todo WHERE id=?", request.form['id']
    )
    db.commit()
    return redirect('/')

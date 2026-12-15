from flask import Flask, render_template, url_for, request, session, redirect
import sqlite3 as sql
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)

# Hemmelig nøkkel: Flask bruker den til å signere session-cookien
app.secret_key = "bytt-denne-nokkelen-i-produksjon"

DATABASE = "database.db"


def get_user(username):
    """Henter én bruker fra tabellen 'login', eller None hvis den ikke finnes."""
    with sql.connect(DATABASE) as con:
        con.row_factory = sql.Row  # gir tilgang til kolonner med navn: user['pwd']
        # '?' = parameterisert spørring, beskytter mot SQL injection
        return con.execute(
            "SELECT * FROM login WHERE username = ?", (username,)
        ).fetchone()


@app.route('/')
def index():
    """login-skjemaet"""
    return render_template('index.html')


@app.route('/login', methods=['POST'])
def login():
    """Sjekker brukernavn og passord fra login"""
    username = request.form.get('un', '').strip()
    pwd = request.form.get('pwd', '')

    user = get_user(username)
    # check_password_hash sammenligner innskrevet passord med hashen i basen
    if user and check_password_hash(user['pwd'], pwd):
        session['user'] = username             
        return redirect(url_for('welcome'))     

    # Samme melding for feil brukernavn og feil passord 
    return render_template('result.html', msg="Wrong username or password")


@app.route('/enternew')
def new_user():
    """Viser skjemaet for å opprette ny bruker"""
    return render_template('student.html')


@app.route('/addrec', methods=['POST'])
def addrec():
    """Oppretter ny bruker"""
    un = request.form.get('un', '').strip()
    pwd = request.form.get('pwd', '')

    if not un or not pwd:
        return render_template('result.html', msg="Fill in both username and password")

    try:
        with sql.connect(DATABASE) as con:  # 'with' gjør commit/rollback automatisk
            con.execute(
                "INSERT INTO login (username, pwd) VALUES (?,?)",
                (un, generate_password_hash(pwd)),  
            )
        msg = "User created. You can now log in."
    except sql.IntegrityError:
        # UNIQUE på username gir IntegrityError hvis brukernavnet er tatt
        msg = "Username already exists"
    return render_template('result.html', msg=msg)


@app.route('/list')
def list_users():
    with sql.connect(DATABASE) as con:
        con.row_factory = sql.Row
        rows = con.execute("SELECT username FROM login ORDER BY username").fetchall()
    return render_template('list.html', rows=rows)


@app.route('/welcome')
def welcome():
    """Beskyttet side"""
    if 'user' not in session:
        return redirect(url_for('index')) 
    return render_template('welcome.html', user=session['user'])


@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect(url_for('index'))


if __name__ == "__main__":
    app.run(debug=True, port=5001)
# 'flask run' bruker standardporten 5000, eller --port hvis du angir den

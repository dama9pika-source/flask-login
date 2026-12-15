import sqlite3
from werkzeug.security import generate_password_hash

# Åpner databasefilen
conn = sqlite3.connect("database.db")
print("opened db with success")

conn.execute(
    "CREATE TABLE login ("
    "id INTEGER PRIMARY KEY AUTOINCREMENT, "
    "username TEXT UNIQUE NOT NULL, "
    "pwd TEXT NOT NULL)"
)
print("table created successfully")

# Testdata: (brukernavn, passord i klartekst som hashes før lagring)
testbrukere = [("user", "name"), ("anna", "hemmelig")]
for brukernavn, passord in testbrukere:
    # '?' er plassholdere: verdiene sendes separat fra SQL (beskytter mot SQL injection)
    conn.execute(
        "INSERT INTO login (username, pwd) VALUES (?,?)",
        (brukernavn, generate_password_hash(passord)),
    )

conn.commit()  
conn.close()   
print("testdata added")

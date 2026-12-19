# imports

import argparse
import os
import sqlite3
from datetime import datetime, timezone

from flask import Flask, abort, g, jsonify, request, send_file
app = Flask(__name__)

# Static variables

server_dir = os.path.dirname(os.path.abspath(__file__))
data_dir = os.path.join(server_dir, "server_data")
encrypted_dir = os.path.join(data_dir, "encrypted_files")
db_path = os.path.join(data_dir, "filedrop.db")
PARTS = ("efile", "ekey", "signature")

# Storage

def initStorage():
    # makes server storage directory
    os.makedirs(encrypted_dir, exist_ok=True)

    # makes the database with two tables, users and uploads
    with sqlite3.connect(db_path) as db:
        db.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                name        TEXT PRIMARY KEY,
                ip          TEXT NOT NULL,
                pubCrypto   TEXT NOT NULL,
                pubSigning  TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS uploads (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                fromName    TEXT NOT NULL,
                fromIP      TEXT NOT NULL,
                toName      TEXT NOT NULL,
                toIP        TEXT NOT NULL,
                title       TEXT NOT NULL,
                uploadedAt  TEXT NOT NULL,
                UNIQUE (fromName, toName, title)
            );
            """
        )

def getDataBase():
    # opens one database connection
    if "db" not in g:
        g.db = sqlite3.connect(db_path)
        g.db.row_factory = sqlite3.Row
    return g.db

@app.teardown_appcontext
def closeDataBase(error):
    # closes the database connection
    db = g.pop("db", None)
    if db is not None:
        db.close()

def storedPath(uploadId, part):
    # returns path of stored file
    return os.path.join(encrypted_dir, f"{uploadId}_{part}")

def saveEncryptedFile(fileData, uploadId, part):
    # saves uploaded bytes
    fileData.save(storedPath(uploadId, part))

def deleteStoredFiles(uploadId):
    # deletes all stored files
    for part in PARTS:
        try:
            os.remove(storedPath(uploadId, part))
        except FileNotFoundError:
            pass

def requireFields(data, fields):
    # checks if all required fields are present
    missing = []

    for f in fields:
        value = data.get(f)

        if not isinstance(value, str) or not value.strip():
            missing.append(f)

    if missing:
        missingText = ", ".join(missing)
        message = "Missing field(s): " + missingText
        abort(400, description=message)

    return [data.get(f).strip() for f in fields]             

@app.errorhandler(400)
@app.errorhandler(404)
@app.errorhandler(409)
@app.errorhandler(415)
def jsonError(error):
    # sends errors
    return jsonify(error=error.description), error.code

# User

def userToDict(row):
    # users into dict
    return {
        "name": row["name"],
        "ip": row["ip"],
        "pubCrypto": row["pubCrypto"],
        "pubSigning": row["pubSigning"],
    }

@app.route("/register", methods=["POST"])
def registerUser():
    # post request to register
    data = request.get_json()

    if not isinstance(data, dict):
        abort(400, description="Invalid JSON data")

    name, ip, pubCrypto, pubSigning = requireFields(
        data, ["name", "ip", "pubCrypto", "pubSigning"]
    )

    db = getDataBase()

    try:
        db.execute(
            """
            INSERT INTO users (name, ip, pubCrypto, pubSigning)
            VALUES (?, ?, ?, ?)
            """,
            (name, ip, pubCrypto, pubSigning)
        )
        db.commit()

    except sqlite3.IntegrityError:
        abort(409, description="Username already registered")

    return jsonify(message="User registered successfully"), 201

@app.route("/users", methods=["GET"])
def listUsers():
    # get list of users
    db = getDataBase()

    rows = db.execute(
        "SELECT * FROM users ORDER BY name"
    ).fetchall()

    return jsonify([userToDict(row) for row in rows])

@app.route("/users/<name>", methods=["GET"])
def getUser(name):
    # get user
    db = getDataBase()

    row = db.execute(
        "SELECT * FROM users WHERE name = ?",
        (name,)
    ).fetchone()

    if row is None:
        abort(404, description="User not found")

    return jsonify(userToDict(row))

# Upload
@app.route("/upload", methods=["POST"])
def upload():
    # gets upload metadata
    fromName, toName, title = requireFields(
        request.form, ["fromName", "toName", "title"]
    )

    # checks that all file components are present
    for part in PARTS:
        if part not in request.files:
            abort(400, description=f"Missing file: {part}")

    db = getDataBase()

    # retrieves sender information
    sender = db.execute(
        "SELECT * FROM users WHERE name = ?",
        (fromName,)
    ).fetchone()

    # retrieves recipient information
    recipient = db.execute(
        "SELECT * FROM users WHERE name = ?",
        (toName,)
    ).fetchone()

    if sender is None:
        abort(404, description="Sender not found")

    if recipient is None:
        abort(404, description="Recipient not found")

    uploadedAt = datetime.now(timezone.utc).isoformat()

    # creates upload record
    try:
        cursor = db.execute(
            """
            INSERT INTO uploads
            (fromName, fromIP, toName, toIP, title, uploadedAt)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                fromName,
                sender["ip"],
                toName,
                recipient["ip"],
                title,
                uploadedAt
            )
        )

    except sqlite3.IntegrityError:
        db.rollback()
        abort(409, description="Upload already exists")

    uploadId = cursor.lastrowid

    # saves encrypted file, key, and signature
    try:
        for part in PARTS:
            saveEncryptedFile(
                request.files[part], uploadId, part
            )

        db.commit()

    except Exception:
        db.rollback()
        deleteStoredFiles(uploadId)
        raise

    return jsonify(
        message="Upload successful",
        uploadId=uploadId
    ), 201

# Download

def uploadToDict(row):
    # upload row into dict (metadata only, no file contents)
    return {
        "id": row["id"],
        "fromName": row["fromName"],
        "fromIP": row["fromIP"],
        "toName": row["toName"],
        "toIP": row["toIP"],
        "title": row["title"],
        "uploadedAt": row["uploadedAt"],
    }
 
@app.route("/inbox/<toName>", methods=["GET"])
def inbox(toName):
    # get list of uploads
    db = getDataBase()
 
    recipient = db.execute("SELECT name FROM users WHERE name = ?", (toName,)).fetchone()
 
    if recipient is None:
        abort(404, description="User not found")
 
    rows = db.execute(
        "SELECT * FROM uploads WHERE toName = ? ORDER BY uploadedAt DESC", (toName,)).fetchall()
 
    return jsonify([uploadToDict(row) for row in rows])

def findUpload(fromName, toName, title):
    # matching upload
    db = getDataBase()
 
    row = db.execute(
        """
        SELECT * FROM uploads
        WHERE fromName = ? AND toName = ? AND title = ?
        """,(fromName, toName, title)).fetchone()
 
    if row is None:
        abort(404, description="Upload not found")
 
    return row

@app.route("/download", methods=["GET"])
def download():
    # get upload
    fromName, toName, title, part = requireFields( request.args, ["fromName", "toName", "title", "part"])
 
    if part not in PARTS:
        abort(400, description="part must be one of: " + ", ".join(PARTS))
 
    upload = findUpload(fromName, toName, title)
    path = storedPath(upload["id"], part)
 
    if not os.path.isfile(path):
        abort(404, description="Stored file not found")
 
    return send_file(path, as_attachment=True, download_name=f"{part}.bin")
    
@app.route("/upload", methods=["DELETE"])
def deleteUpload():
    # deletes upload
    fromName, toName, title = requireFields(request.args, ["fromName", "toName", "title"])
    upload = findUpload(fromName, toName, title)
    uploadId = upload["id"]
 
    db = getDataBase()
    db.execute("DELETE FROM uploads WHERE id = ?", (uploadId,))
    db.commit()
 
    deleteStoredFiles(uploadId)
 
    return jsonify(message="Upload deleted")

def main():
    # gets host and port from command line
    parser = argparse.ArgumentParser()

    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=5000)

    args = parser.parse_args()

    # initializes server storage
    initStorage()

    # starts server
    app.run(host=args.host, port=args.port)

if __name__ == "__main__": main()

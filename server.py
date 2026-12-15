# imports

import argparse
import os
import sqlite3
from datetime import datetime, timezone

from flask import Flask, abort, g, jsonify, request, send_file

# Static variables

server_dir = os.path.dirname(os.path.abspath(__file__))
data_dir = os.path.join(server_dir, "server_data")
encrypted_dir = os.path.join(data_dir, "encrypted_files")
db_path = os.path.join(data_dir, "filedrop.db")

# Storage

def initStorage():
    # makes server storage directory

def getDataBase():
    # opens one database connection
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
    return g.db

def closeDataBase(error):
    # closes the database connection
    db = g.pop("db", None)
    if db is not None:
        db.close()

def storedPath(storedName):
    # returns path of stored file
    return os.path.join(encrypted_dir, f"{uploadId}_{part}")

def saveEncryptedFile(fileData):
    # saves uploaded bytes
    fileData.save(storedPath(uploadId, part))

def deleteStoredFiles(L):
    # deletes all stored files
    for part in PARTS:
        try:
            os.remove(storedPath(uploadId, part))
        except FileNotFoundError:
            pass

def requireFields(data, fields):
    # checks if all fields are in data
    
    # Checks for missing fields
    missing = []
    for f in fields:
        value = data.get(f)
        if not value:
            value = ""
            
        value = value.strip()
        
        if value == "":
            missing.append(f)
            
        # Checks if any fields are missing and stops with error
        if len(missing) > 0: 
                missingText = ", ".join(missing)
                message = "Missing field(s): " + missingText
                abort(400, description=message)
        
        # Everything is good, return the values
        values = []
        for f in fields:
            values.append(data.get(f).strip())
        return values                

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

def registerUser():
    # post request to register
    pass

def listUsers():
    # get list of users
    pass

def getUser(name):
    # get user
    pass

# Upload

def upload():
    # post request to upload
    pass

# Download

def inbox(toName):
    # get list of uploads
    pass

def findUpload(fromName, toName, title):
    # matching upload
    pass

def download():
    # get upload and decrypt
    pass

def deleteUpload():
    # deletes upload
    pass

def main():
    # gets host and port from command line
    # starts server
    pass

if __name__ == "__main__": main()

import os
from pathlib import Path

import requests

import GenerateKeyPairs

SERVER = "http://127.0.0.1:5000"

KEY_FILES = [
    "encryption_private.pem",
    "encryption_public.pem",
    "signing_private.pem",
    "signing_public.pem",
]

def makeKeys(folder):
    folder.mkdir(exist_ok=True)
    if all((folder / f).exists() for f in KEY_FILES):
        print(f"{folder}: keys already exist, skipping generation")
        return
    originalDir = os.getcwd()
    os.chdir(folder)
    try:
        GenerateKeyPairs.main()
    finally:
        os.chdir(originalDir)


def registerUser(name, folder):
    data = {
        "name": name,
        "ip": "127.0.0.1",
        "pubCrypto": (folder / "encryption_public.pem").read_text(),
        "pubSigning": (folder / "signing_public.pem").read_text()
    }

    response = requests.post(
        SERVER + "/register",
        json=data,
        timeout=10
    )

    print(f"{name}: {response.status_code}")
    print(response.json())


def main():
    for name in ["Alice", "Bob", "Charlie"]:
        folder = Path(name)
        makeKeys(folder)
        registerUser(name, folder)


if __name__ == "__main__": main()
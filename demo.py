"""Local File Drop walkthrough. Run alongside server.py in a fresh project copy."""
import argparse
import subprocess
import sys
from pathlib import Path
from uuid import uuid4

import client as c

URL = "http://127.0.0.1:5000"
IP = "127.0.0.1"
source = Path("Alice/message.txt")
output = Path("Bob/received.txt")
state = Path("demo_title.txt")


def setup():
    for name in ("Alice", "Bob", "Charlie"):
        folder = Path(name)
        folder.mkdir(exist_ok=True)
        if not any(folder.glob("*.pem")):
            subprocess.run([sys.executable, "../GenerateKeyPairs.py"], cwd=folder, check=True)
    subprocess.run([sys.executable, "register_users.py"], check=True)
    if not source.exists():
        source.write_bytes(b"This is a confidential File Drop message.")


def upload():
    title = "Test-" + uuid4().hex[:8]
    print("Alice -> Bob   |   Title:", title)
    print("Original:", source.read_text())
    c.encrypt(source, "Bob/encryption_public.pem", "Alice/signing_private.pem",
              URL, "Alice", IP, title, "Bob", IP)
    state.write_text(title)


def storage():
    folder = Path("server_data/encrypted_files")
    for item in sorted(folder.iterdir()):
        print(f"{item.name:18} {item.stat().st_size:5} bytes")
    latest = max(folder.glob("*_efile"), key=lambda f: int(f.name.split("_")[0]))
    print("Encrypted file prefix:", latest.read_bytes()[:30].decode())
    print("Storage database: server_data/filedrop.db")


def receive():
    result = c.decrypt("Alice", IP, state.read_text(), "Alice/signing_public.pem",
                       "Bob/encryption_private.pem", str(output), "Bob", URL)
    if not result or output.read_bytes() != source.read_bytes():
        raise RuntimeError("Transfer did not match")
    print("Bob opened:", output.read_text())
    print("Byte comparison: all", output.stat().st_size, "bytes match")


def verify():
    # Test both keys locally against the identical downloaded package.
    file, key, sig = c.downloadFiles(URL, "Alice", "Bob", state.read_text())
    try:
        for name, expected in [("Alice", True), ("Charlie", False)]:
            valid = c.checkSignKey(f"{name}/signing_public.pem", key, sig, file,
                                   "Bob", state.read_text())
            print(name, "signing public key:", "verified" if valid else "rejected")
            if valid != expected:
                raise RuntimeError("Unexpected signature result")
        c.decryptsKey(key, "Bob/encryption_private.pem")
        print("Bob recovered the file key.")
        try:
            c.decryptsKey(key, "Charlie/encryption_private.pem")
        except ValueError as error:
            if not isinstance(error.__context__, ValueError):
                raise
            print("Charlie could not decrypt the same encrypted key.")
        else:
            raise RuntimeError("Unexpected key recovery")
    finally:
        c.deleteTempFiles([file, key, sig])


if __name__ == "__main__":
    actions = dict(setup=setup, upload=upload, storage=storage, receive=receive, verify=verify)
    parser = argparse.ArgumentParser()
    parser.add_argument("step", choices=actions)
    actions[parser.parse_args().step]()

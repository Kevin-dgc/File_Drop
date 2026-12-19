# File Drop
CPSC 352-04 • Fall 2026 • Programming project 2

## Group members and contributions
Kevin Geier-Conney, Yu Ting Keung, Mohammed Khalaf, Brandon Wu, Saif Majali and Ryan Glass contributed equally. All six members shared responsibility for the design, implementation, testing, documentation and presentation.

## Run the local demonstration
Use Python 3.11 or newer in a freshly extracted FileDrop directory. Commands below use macOS or Linux. On Windows use py instead of python3 to create the environment, then activate with .venv\Scripts\Activate.ps1 in PowerShell.

Terminal 1, from FileDrop:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python server.py
```

Leave the server running at http://127.0.0.1:5000. In a second terminal open the same FileDrop directory and activate the same environment. Run each step separately.

```sh
source .venv/bin/activate
python demo.py setup
python demo.py upload
python demo.py storage
python demo.py receive
python demo.py verify
```

1. Run setup once. GenerateKeyPairs.py creates two RSA pairs per user in separate directories. register_users.py sends public keys to Flask. Expect three 201 responses. A 409 indicates an existing name. Keep the original keys with that database or start in a fresh copy.
2. Upload encrypts Alice/message.txt for Bob, signs the transfer and saves a unique title in demo_title.txt. Repeat from upload for a new recording.
3. Storage lists server_data/encrypted_files and the encrypted prefix. SQLite stores metadata in server_data/filedrop.db.
4. Receive uses Bob’s keys and Alice’s public signing key. Compare Bob/received.txt with Alice/message.txt. The default message has 41 bytes.
5. Verify tests the same downloaded package with different keys. Alice’s signing public key verifies it. Charlie’s does not. Bob recovers the file key and Charlie cannot. This is a local comparison using test identities, not a server login check.

Stop the server with Ctrl+C. Do not commit generated keys, user directories, databases or local settings.

## Interactive client
After setup run python client.py. Use 127.0.0.1:5000 for Server_IP and 127.0.0.1 for the IP prompts. Choose Alice or Bob as myName. Use a separate working directory for each client or move its info.json and keyLocations.json before changing identity. Use absolute paths when working outside the project directory. Enter these files in prompt order, replacing OTHER and SELF with the user folder names.

1. OTHER/encryption_public.pem
2. SELF/encryption_private.pem
3. SELF/encryption_public.pem
4. OTHER/signing_public.pem
5. SELF/signing_private.pem
6. SELF/signing_public.pem

Alice selects 1, supplies the source path, a new title and Bob as recipient. Bob selects 2, enters Alice as sender, the same title and a new output path. The interactive client uses manually trusted public keys. Run one operation at a time per directory because temporary names are fixed.

## Standalone crypto checks
In a fresh copy with dependencies installed, run python GenerateKeyPairs.py once in the project root, then python test_crypto.py. The generator overwrites existing root PEM files. These eight checks use one test identity and include a modified ciphertext. They do not require Flask.

## Design and configuration
The original client.py and server.py implement the transfer. demo.py is an additional local walkthrough using those functions. No external configuration or pre-generated keys are needed. Keep the default loopback host and port for registration and the demo. Use sample data only. This local demonstration shares one OS account, uses HTTP and stores unencrypted private PEM files. It does not enforce operating-system separation or authenticate account logins. The sender has the key during encryption. Only Bob gets a recoverable copy in the upload.

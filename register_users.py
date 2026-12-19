
import requests
from pathlib import Path

SERVER = "http://127.0.0.1:5000"

for name in ["Alice", "Bob", "Charlie"]:

    folder = Path(name)

    data = {
        "name": name,
        "ip": "127.0.0.1",
        "pubCrypto": (
            folder / "encryption_public.pem"
        ).read_text(),
        "pubSigning": (
            folder / "signing_public.pem"
        ).read_text()
    }

    response = requests.post(
        SERVER + "/register",
        json=data,
        timeout=10
    )

    print(f"{name}: {response.status_code}")
    print(response.json())

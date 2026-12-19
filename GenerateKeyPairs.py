import os

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa

def saveKeyPair(privateKey, publicKey, privatePath, publicPath):
    # Save the private key in PEM format
    with open(privatePath, "wb") as f:
        f.write(
            privateKey.private_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PrivateFormat.PKCS8,
                encryption_algorithm=serialization.NoEncryption()
            )
        )

    # Save the public key in PEM format
    with open(publicPath, "wb") as f:
        f.write(
            publicKey.public_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PublicFormat.SubjectPublicKeyInfo
            )
        )


def generateKeys():
    # Generate RSA encryption key pair
    privateKey = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048
    )

    publicKey = privateKey.public_key()

    saveKeyPair(
        privateKey,
        publicKey,
        "encryption_private.pem",
        "encryption_public.pem"
    )

    print("Encryption key pair generated successfully.")


def generateSigningKeys():
    # Generate RSA signing key pair
    privateKey = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048
    )

    publicKey = privateKey.public_key()

    saveKeyPair(
        privateKey,
        publicKey,
        "signing_private.pem",
        "signing_public.pem"
    )

    print("Signing key pair generated successfully.")

def main():
    #generateKeys()
    #generateSigningKeys()
    return 1

if __name__ == "__main__": main()
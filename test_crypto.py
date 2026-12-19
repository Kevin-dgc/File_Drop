
from client import (
    generateSymmetric,
    encryptFile,
    encryptKey,
    signKey,
    checkSignKey,
    decryptsKey,
    decryptFile
)

# Create a sample plaintext file
message = b"This is a confidential File Drop message."

with open("test_message.txt", "wb") as f:
    f.write(message)

# Test 1: Generate symmetric key
key = generateSymmetric()
print("[PASS] Symmetric key generated")

# Test 2: Encrypt the file
encryptedFile = encryptFile("test_message.txt", key)
print("[PASS] File encrypted")

# Test 3: Encrypt the symmetric key
encryptedKey = encryptKey(key, "encryption_public.pem")
print("[PASS] Symmetric key encrypted using RSA")

# Test 4: Generate digital signature
signature = signKey(
    encryptedKey,
    encryptedFile,
    "signing_private.pem",
    "Bob",
    "Test"
)
print("[PASS] Digital signature generated")

# Test 5: Verify digital signature
verified = checkSignKey(
    "signing_public.pem",
    encryptedKey,
    signature,
    encryptedFile,
    "Bob",
    "Test"
)

assert verified, "Signature verification failed"
print("[PASS] Digital signature verified")

# Test 6: Recover symmetric key
recoveredKey = decryptsKey(
    encryptedKey,
    "encryption_private.pem"
)

assert recoveredKey == key, "Recovered key does not match"
print("[PASS] Symmetric key recovered")

# Test 7: Decrypt the file
decryptFile(encryptedFile, recoveredKey, "decrypted_test.txt")

with open("decrypted_test.txt", "rb") as f:
    assert f.read() == message, "Decrypted file does not match"

print("[PASS] File decrypted successfully")

# Test 8: Modify encrypted file
with open(encryptedFile, "ab") as f:
    f.write(b"tampered")

verified = checkSignKey(
    "signing_public.pem",
    encryptedKey,
    signature,
    encryptedFile,
    "Bob",
    "Test"
)

assert not verified, "Tampered file passed verification"
print("[PASS] Tampered file rejected")

print("\nAll cryptographic tests passed!")

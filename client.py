import json
import os
import hashlib
import requests
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from cryptography.exceptions import InvalidSignature

OAEP = padding.OAEP(
    mgf=padding.MGF1(algorithm=hashes.SHA256()),
    algorithm=hashes.SHA256(),
    label=None,
)

PSS = padding.PSS(
    mgf=padding.MGF1(hashes.SHA256()),
    salt_length=padding.PSS.MAX_LENGTH,
)

def getServerURL(Server_IP):
    Server_IP = Server_IP.strip().rstrip("/")

    if Server_IP.startswith(("http://", "https://")):
        return Server_IP

    return f"http://{Server_IP}"


def getUsers(Server_IP):
    url = getServerURL(Server_IP) + "/users"
    
    res = requests.get(url, timeout=10)
    res.raise_for_status()

    return res.json()

def getUserName(Server_IP, name):
    Users = getUsers(Server_IP)
    for u in Users:
        if u["name"] == name:
            otherUser = u
            break
    return otherUser

def printgetUsers(Server_IP):
    users = getUsers(Server_IP)
 
    print("Users:")
    for user in users:
        print(f"  {user['name']}  ({user['ip']})")

def getFileLocations(otherName, Server_IP):
    pairs = [
        "pubKeyLocation_NotYours",
        "prvKeyLocation",
        "pubKeyLocation",
        "signingPubKeyLocation_NotYours",
        "signingPrvLocation",
        "signingPubLocation"
    ]
 
    locations = {}
 
    usecur = input("Use current files? (y/n): ").lower() == "y"
 
    if usecur:
        try:
            with open("keyLocations.json") as f:
                locations = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            print("Configuration not found. Creating new configuration.")
 
    # gets the other person's public keys from the server and saves them to files
    Users = getUsers(Server_IP)
    for u in Users:
        if u["name"] == otherName:
            otherUser = u
            break
    otherUser
 
    for pair, field, fileName in [
        (pairs[0], "pubCrypto", f"{otherName}_encryption_public.pem"),
        (pairs[3], "pubSigning", f"{otherName}_signing_public.pem"),
    ]:
        with open(fileName, "w") as f:
            f.write(otherUser[field])
        locations[pair] = fileName
 
    for pair in pairs:
        while not os.path.isfile(locations.get(pair, "")):
            locations[pair] = input(f"{pair}: ").strip()
 
            if not os.path.isfile(locations[pair]):
                print("File not found. Try again.")
 
    with open("keyLocations.json", "w") as f:
        json.dump(locations, f, indent=4)
 
    return (
        (locations[pairs[1]], locations[pairs[2]]),
        (locations[pairs[4]], locations[pairs[5]]),
        (locations[pairs[0]], locations[pairs[3]])
    )

def getUserInfo():
    infofields = ["Server_IP", "myIP", "myName"]

    try:
        with open("info.json") as f:
            info = json.load(f)

        if not all(field in info for field in infofields):
            raise ValueError("Incomplete configuration")

    except (FileNotFoundError, json.JSONDecodeError, ValueError):
        info = {}

        for infofield in infofields:
            cur = input(f"Please enter {infofield}: ")
            info[infofield] = cur

        with open("info.json", "w") as f:
            json.dump(info, f, indent=4)

    return info["Server_IP"], info["myIP"], info["myName"]

def deleteTempFiles(L):
    for f in L:
        if os.path.isfile(f):
            os.remove(f)
    # deletes all files in list L

def hash(str):
    return hashlib.sha256(str).digest()

def combindHash(L):
    res = b""
    for cur in L:
        res += hash(cur)
    res = hash(res)
    
    # returns hash(hash(L[0]) + hash(L[1])...)
    return res

# Encryption functions

def generateSymmetric():
    return Fernet.generate_key()
    # creates a one time use symmetricKey and returns it

def encryptFile(filelocation, symmertricKey):
    with open(filelocation, "rb") as f:
        data = f.read()
    with open("tempEncryptedFile.bin", "wb") as f:
        f.write(Fernet(symmertricKey).encrypt(data))
    return "tempEncryptedFile.bin"
    # encrypts file and saves to temp file in cur dir and returns file location



def encryptKey(symmertricKey, pubKeyLocation_NotYours):
    try:
        with open(pubKeyLocation_NotYours, "rb") as f:
            pub = serialization.load_pem_public_key(f.read())

        encryptedKey = pub.encrypt(symmertricKey, OAEP)

        with open("tempEncryptedSymmetricKey.bin", "wb") as f:
            f.write(encryptedKey)

        return "tempEncryptedSymmetricKey.bin"

    except (OSError, ValueError, TypeError) as e:
        raise ValueError(f"ERROR ENCRYPTING SYMMETRIC KEY: {e}")
    # encrypts Symmertirc Key with other persons pub key and returns file location

def signKey(tempEncryptedSymmertricKeyLocation, tempEncryptedFileLocation, signingPrvLocation, toName, title):

    try:
        data = []

        with open(tempEncryptedSymmertricKeyLocation, "rb") as f:
            data.append(f.read())

        with open(tempEncryptedFileLocation, "rb") as f:
            data.append(f.read())

        data.append(toName.encode())
        data.append(title.encode())

        data = combindHash(data)

        with open(signingPrvLocation, "rb") as f:
            prv = serialization.load_pem_private_key(
                f.read(),
                password=None
            )

        signature = prv.sign(data, PSS, hashes.SHA256())

        with open("tempSignature.bin", "wb") as f:
            f.write(signature)

        return "tempSignature.bin"

    except (OSError, ValueError, TypeError) as e:
        raise ValueError(f"ERROR GENERATING SIGNATURE: {e}")

def sendToServer(Server_IP, tempEncryptedFileLocation,
                 tempEncryptedSymmertricKeyLocation,
                 tempSignedKey, myName, myIP,
                 title, toName, toIP):

    url = getServerURL(Server_IP) + "/upload"

    data = {
        "fromName": myName,
        "toName": toName,
        "title": title
    }

    with open(tempEncryptedFileLocation, "rb") as efile, \
         open(tempEncryptedSymmertricKeyLocation, "rb") as ekey, \
         open(tempSignedKey, "rb") as signature:

        files = {
            "efile": efile,
            "ekey": ekey,
            "signature": signature
        }

        response = requests.post(
            url,
            data=data,
            files=files,
            timeout=10
        )

    response.raise_for_status()

    print("Server response:", response.json())

    return response.json()

def encrypt(filelocation, pubKeyLocation_NotYours, signingPrvLocation, Server_IP, myName, myIP, title, toName, toIP):
    symmertricKey = generateSymmetric()
    
    tempEncryptedFileLocation = encryptFile(filelocation, symmertricKey)
    
    tempEncryptedSymmertricKeyLocation = encryptKey(symmertricKey, pubKeyLocation_NotYours)
    
    tempSignedKey = signKey(tempEncryptedSymmertricKeyLocation, tempEncryptedFileLocation, signingPrvLocation, toName, title)
    
    sendToServer(Server_IP, tempEncryptedFileLocation, tempEncryptedSymmertricKeyLocation, tempSignedKey, myName, myIP, title, toName, toIP)
        
    deleteTempFiles([tempEncryptedFileLocation, tempEncryptedSymmertricKeyLocation, tempSignedKey])
    
    return

# Decryption functions



def downloadFiles(Server_IP, otherName, myName, title):

    url = getServerURL(Server_IP) + "/download"

    parts = {
        "efile": "tempEncryptedFile.bin",
        "ekey": "tempEncryptedSymmetricKey.bin",
        "signature": "tempSignature.bin"
    }

    for part, filename in parts.items():

        params = {
            "fromName": otherName,
            "toName": myName,
            "title": title,
            "part": part
        }

        response = requests.get(
            url,
            params=params,
            timeout=10
        )

        response.raise_for_status()

        with open(filename, "wb") as f:
            f.write(response.content)

        print(f"Downloaded: {part}")

    return (
        parts["efile"],
        parts["ekey"],
        parts["signature"]
    )

def checkSignKey(signingPubKeyLocation_NotYours, tempEncryptedSymmertricKeyLocation, tempSignatureLocation, tempEncryptedFileLocation, toName, title):
    try:
        data = []

        with open(tempEncryptedSymmertricKeyLocation, "rb") as f:
            data.append(f.read())

        with open(tempEncryptedFileLocation, "rb") as f:
            data.append(f.read())

        with open(tempSignatureLocation, "rb") as f:
            signature = f.read()

        with open(signingPubKeyLocation_NotYours, "rb") as f:
            pub = serialization.load_pem_public_key(f.read())

        data.append(toName.encode())
        data.append(title.encode())

        data = combindHash(data)

        try:
            pub.verify(signature, data, PSS, hashes.SHA256())
            return True

        except InvalidSignature:
            return False

    except (OSError, ValueError, TypeError) as e:
        raise ValueError(f"ERROR VERIFYING SIGNATURE: {e}")
    
    # returns true/false if it decrypts to tempEncryptedSymmertricKeyLocation 
    # check if combindHash([encrypted key, encryptedFile, toName, title] = verify tempSignedKeyLocation with signingPubKeyLocation_NotYours
    pass

def decryptsKey(tempEncryptedSymmertricKeyLocation, prvKeyLocation):
    try:
        with open(tempEncryptedSymmertricKeyLocation, "rb") as f:
            encryptedKey = f.read()

        with open(prvKeyLocation, "rb") as f:
            prv = serialization.load_pem_private_key(
                f.read(),
                password=None
            )

        return prv.decrypt(encryptedKey, OAEP)

    except (OSError, ValueError, TypeError) as e:
        raise ValueError(f"ERROR DECRYPTING SYMMETRIC KEY: {e}")

def decryptFile(tempEncryptedFileLocation, symmerticKey, fileName):
    try:
            with open(tempEncryptedFileLocation, 'rb') as f:
                file = f.read()
            data = Fernet(symmerticKey).decrypt(file)
            with open(fileName, 'wb') as f:
                f.write(data)
            return fileName
    except:
        raise FileNotFoundError("ERROR LOADING FILE - decryptsKey")
    # uses symmertric key to decrypt encrypted file and returns file location of decrypted file
    # saves file as fileName
    
def getInbox(Server_IP, myName):
    url = getServerURL(Server_IP) + "/inbox/" + myName

    res = requests.get(url, timeout=10)
    res.raise_for_status()

    return res.json()

def printgetInbox(Server_IP, myName):
    uploads = getInbox(Server_IP, myName)

    if not uploads:
        print("No files in your inbox.")
        return

    print("Inbox:")
    for u in uploads:
        print(f"  From: {u['fromName']} ({u['fromIP']})  Title: {u['title']}  Uploaded: {u['uploadedAt']}")

def decrypt(otherName, otherIP, title,
            signingPubKeyLocation_NotYours,
            prvKeyLocation, fileName, myName, Server_IP):

    tempEncryptedFileLocation, \
    tempEncryptedSymmertricKeyLocation, \
    tempSignatureLocation = downloadFiles(
        Server_IP, otherName, myName, title
    )

    try:
        signedCorrectly = checkSignKey(
            signingPubKeyLocation_NotYours,
            tempEncryptedSymmertricKeyLocation,
            tempSignatureLocation,
            tempEncryptedFileLocation,
            myName,
            title
        )

        if signedCorrectly:
            print("Digital signature verified successfully.")

            symmerticKey = decryptsKey(
                tempEncryptedSymmertricKeyLocation,
                prvKeyLocation
            )

            print("Symmetric key recovered successfully.")

            DecryptedFileLocation = decryptFile(
                tempEncryptedFileLocation,
                symmerticKey,
                fileName
            )

            return DecryptedFileLocation

        else:
            print("Digital signature verification failed.")
            return None

    finally:
        deleteTempFiles([
            tempEncryptedFileLocation,
            tempEncryptedSymmertricKeyLocation,
            tempSignatureLocation
        ])

def main():
    Server_IP, myIP, myName = getUserInfo() 
    othersName = input("Who is the other person: ")
    myKeys, mySigningKeys, OthersPubKeys = getFileLocations(othersName, Server_IP)
    # prv, pub   prvsign, pubsign    otherpub,  otherpubsign
    Mode = None
    printgetUsers(Server_IP)
    while Mode == None:
        Mode = int(input("1) Encrypt\n2) Decrpyt\n"))
        if not (Mode == 1 or Mode == 2):
            Mode = None
            print("Invalid mode")
    
    if Mode == 1:
        # Encrypting
        filelocation = input("File location of file you want to encrypt: ")
        # verifiy file exists --TODO
        
        title = input("Title of upload: ")
        toName = othersName
        toIP = getUserName(Server_IP, toName)["ip"]
    
        encrypt(filelocation, OthersPubKeys[0], mySigningKeys[0], Server_IP, myName, myIP, title, toName, toIP)
        print("File was uploaded")
    elif Mode == 2:
        # Decrypting
        printgetInbox(Server_IP, myName)
        otherIP = getUserName(Server_IP, othersName)["ip"]
        otherTitle = input("Others Title: ")
        fileName = input("where do you want to save the file: ")
        
        fileLocation = decrypt(othersName, otherIP, otherTitle, OthersPubKeys[1], myKeys[0], fileName, myName, Server_IP)
        if fileLocation != None:
            print(f'File has been saved to\n{fileLocation}')
        else:
            print("Symmertric Key does not match its signnature")
    
    return

if __name__ == "__main__": main()
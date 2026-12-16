import json
import os
import hashlib
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from cryptography.exceptions import InvalidSignature

OAEP = padding.OAEP(
    mgf=padding.MGF1(algorithm=hashes.SHA256),
    algorithm=hashes.SHA256(),
    label=None,
)

PSS = padding.PSS(
    mgf=padding.MGF1(hashes.SHA256()),
    salt_length=padding.PSS.MAX_LENGTH,
)

def getFileLocations():
    pairs = ["pubKeyLocation_NotYours", "prvKeyLocation", "pubKeyLocation", "signingPubKeyLocation_NotYours", "signingPrvLocation", "signingPubLocation"]
    locations = {}

    usecur = input("Use current files? (y/n): ").lower() == 'y'
    if usecur:
        try:
            with open("keyLocations.json") as f:
                locations = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            print("File not found please create file")
            for pair in pairs:
                if pair == "prvKeyLocation":
                        location = input('{pair}: ')
                        locations[pair] = location
            with open("keyLocations.json", "w") as f:
                        json.dump(locations, f, indent=4)
    else:
        for pair in pairs:
            location = input('{pair}: ')
            locations[pair] = location
        with open("keyLocations.json", "w") as f:
            json.dump(locations, f, indent=4)
        
    return ((locations[pairs[1]], locations[pairs[2]]), (locations[pairs[4]], locations[pairs[5]]), (locations[pairs[0]], locations[pairs[3]]))
    # should prompt user if they want to use cur file locations or new ones
    # attempt to load all file locations from json
    # prompt user for file location if a file fails to load
    # no json file
    # should ask user to provide file location for each file
    # verify all files exist
    # save all file location to json
    # return two pairs (pubKeyLocation_NotYours, prvKeyLocation), (signingPubKeyLocation_NotYours, signingPrvLocation)

def getUserInfo():
    try:
        with open("info.json") as f:
            info = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        infofields = ["Server_IP", "myIP", "myName"]
        info = {}
        for infofield in infofields:
            cur = input("Please enter {infofield}: ")
            info[infofield] = cur
        with open("info.json", "w") as f:
                json.dump(info, f, indent=4)
    return info[infofields[0]], info[infofields[1]], info[infofields[2]]
    
    # trys to pull from JSON file name, ip, server ip and returns in order
    # Server_IP, myIP, myName
    # if no JSON then prompt user and make JSON
    pass

def getOtherNames(Server_IP):
    # returns a list of all other (Name, IP, pubCypto, pubSigning) tuples
    pass

def addSelfToServer(Server_IP):
    # adds your name, ip, pubCypto, pubSigning pairs
    # might not be used, might add keys mannually else we need a real CA to make sure they say who they say they are
    pass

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
    key = Fernet.generate_key()
    return Fernet(key)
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
        with open(pubKeyLocation_NotYours, 'rb') as f:
            pub = f.read()
            return pub.encrypt(symmertricKey, OAEP)
    except:
        raise FileNotFoundError("ERROR LOADING OTHER PUB KEY - EncryptKey")
    # encrypts Symmertirc Key with other persons pub key and returns file location

def signKey(tempEncryptedSymmertricKeyLocation, tempEncryptedFileLocation, signingPrvLocation, toName, title):
    # signs the combindHash([encrypted key, encryptedFile, toName, title]) and returns signed key
    try:
        data = []
        with open(tempEncryptedSymmertricKeyLocation, 'rb') as f:
            data.append(f.read())
        with open(tempEncryptedFileLocation, 'rb') as f:
                    data.append(f.read())
        data.append(toName.encode())
        data.append(title.encode())
        data = combindHash(data)
        
        with open(signingPrvLocation, 'rb') as f:
            prv = serialization.load_pem_private_key(f.read(), password=None)
            return prv.sign(data, PSS, hashes.SHA256())
    except:
        raise FileNotFoundError("ERROR LOADING FILE - signKey")
    pass

def sendToServer(Server_IP, tempEncryptedFileLocation, tempEncryptedSymmertricKeyLocation, tempSignedKey, myName, myIP, title, toName, toIP):
    # sends all info to server
    pass

def encrypt(filelocation, pubKeyLocation_NotYours, signingPrvLocation, Server_IP, myName, myIP, title, toName, toIP):
    symmertricKey = generateSymmetric()
    
    tempEncryptedFileLocation = encryptFile(filelocation, symmertricKey)
    
    tempEncryptedSymmertricKeyLocation = encryptKey(symmertricKey, pubKeyLocation_NotYours)
    
    tempSignedKey = signKey(tempEncryptedSymmertricKeyLocation, tempEncryptedFileLocation, signingPrvLocation, toName, title)
    
    sendToServer(Server_IP, tempEncryptedFileLocation, tempEncryptedSymmertricKeyLocation, tempSignedKey, myName, myIP, title, toName, toIP)
        
    deleteTempFiles([tempEncryptedFileLocation, tempEncryptedSymmertricKeyLocation, tempSignedKey])
    
    return

# Decryption functions

def downlaodFiles(otherName, otherIP, title):
    # downloads and saves files to locations and return 3 locations in order
    # tempEncryptedFileLocation, tempEncryptedSymmertricKeyLocation, tempSignatureLocation
    pass

def checkSignKey(signingPubKeyLocation_NotYours, tempEncryptedSymmertricKeyLocation, tempSignatureLocation, tempEncryptedFileLocation, toName, title):
    try:
            data = []
            with open(tempEncryptedSymmertricKeyLocation, 'rb') as f:
                data.append(f.read())
            with open(tempEncryptedFileLocation, 'rb') as f:
                        data.append(f.read())
            with open(tempSignatureLocation, 'rb') as f:
                signature = f.read() 
            with open(signingPubKeyLocation_NotYours, 'rb') as f:
                pub = serialization.load_pem_public_key(f.read())
            data.append(toName.encode())
            data.append(title.encode())
            data = combindHash(data)
            
            try:
                pub.verify(signature, data, PSS, hashes.SHA256())
                return True
            except InvalidSignature("SIGNATURE DOES NOT MATCH - checkSignKey"):
                return False
    except:
        raise FileNotFoundError("ERROR LOADING FILE - checkSignKey")
    
    # returns true/false if it decrypts to tempEncryptedSymmertricKeyLocation 
    # check if combindHash([encrypted key, encryptedFile, toName, title] = verify tempSignedKeyLocation with signingPubKeyLocation_NotYours
    pass

def decryptsKey(tempEncryptedSymmertricKeyLocation, prvKeyLocation):
    try:
            with open(tempEncryptedSymmertricKeyLocation, 'rb') as f:
                file = f.read()
            with open(prvKeyLocation, 'rb') as f:
                prv = serialization.load_pem_private_key(f.read(), password=None)
                return Fernet(prv).decrypt(file, OAEP)
    except:
        raise FileNotFoundError("ERROR LOADING FILE - decryptsKey")
    # decrypts symmertric key with prvkey and returns it
    pass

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

def decrypt(otherName, otherIP, title, signingPubKeyLocation_NotYours, prvKeyLocation, fileName, myName):
    tempEncryptedFileLocation, tempEncryptedSymmertricKeyLocation, tempSignatureLocation =  downlaodFiles(otherName, otherIP, title) 
    
    signedCorrectly = checkSignKey(signingPubKeyLocation_NotYours, tempEncryptedSymmertricKeyLocation, tempSignatureLocation, tempEncryptedFileLocation, myName, title)
    
    if(signedCorrectly):
        symmerticKey = decryptsKey(tempEncryptedSymmertricKeyLocation, prvKeyLocation)
        DecryptedFileLocation = decryptFile(tempEncryptedFileLocation, symmerticKey, fileName)
        
        deleteTempFiles([tempEncryptedFileLocation, tempEncryptedSymmertricKeyLocation, tempSignatureLocation])
        return DecryptedFileLocation
    else:
        deleteTempFiles([tempEncryptedFileLocation, tempEncryptedSymmertricKeyLocation, tempSignatureLocation])
        return None

def main():
    Server_IP, myIP, myName = getUserInfo() 
    myKeys, mySigningKeys, OthersPubKeys = getFileLocations()
    # prv, pub   prvsign, pubsign    otherpub,  otherpubsign
    Mode = None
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
        toName = input("To who Name: ")
        toIP = input("To who IP: ")
    
        encrypt(filelocation, OthersPubKeys[0], mySigningKeys[0], Server_IP, myName, myIP, title, toName, toIP)
        print("File was uploaded")
    elif Mode == 2:
        # Decrypting
        otherName = input("Name: ")
        otherIP = input("IP: ")
        otherTitle = input("Title: ")
        fileName = input("where do you want to save the file: ")
        
        fileLocation = decrypt(otherName, otherIP, otherTitle, OthersPubKeys[1], myKeys[0], fileName, myName)
        if fileLocation != None:
            print(f'File has been saved to\n{fileLocation}')
        else:
            print("Symmertric Key does not match its signnature")
    
    return

if __name__ == "__main__": main()
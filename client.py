def getFileLocations():
    # should prompt user if they want to use cur file locations or new ones
    # attempt to load all file locations from json
    # prompt user for file location if a file fails to load
    
    # no json file
    # should ask user to provide file location for each file
    # verify all files exist
    # save all file location to json
    
    # return two pairs (pubKeyLocation_NotYours, prvKeyLocation), (signingPubKeyLocation_NotYours, signingPrvLocation)
    pass

def getUserInfo():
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
    # deletes all files in list L
    pass

def combindHash(L):
    # returns hash(hash(L[0]) + hash(L[1])...)
    pass

# Encryption functions

def generateSymmetric():
    # creates a one time use symmetricKey and returns it
    pass

def encryptFile(filelocation, symmertricKey):
    # encrypts file and saves to temp file in cur dir and returns file location
    pass

def encryptKey(symmertricKey, pubKeyLocation_NotYours):
    # encrypts Symmertirc Key with other persons pub key and returns file location
    pass

def signKey(tempEncryptedSymmertricKeyLocation, tempEncryptedFileLocation, signingPrvLocation, toName, title):
    # signs the combindHash([encrypted key, encryptedFile, toName, title]) and returns signed key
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
    # tempEncryptedFileLocation, tempEncryptedSymmertricKeyLocation, tempSignedKeyLocation
    pass

def checkSignKey(signingPubKeyLocation_NotYours, tempEncryptedSymmertricKeyLocation, tempSignedKeyLocation, tempEncryptedFileLocation, toName, title):
    # returns true/false if it decrypts to tempEncryptedSymmertricKeyLocation 
    # check if combindHash([encrypted key, encryptedFile, toName, title] = verify tempSignedKeyLocation with signingPubKeyLocation_NotYours
    pass

def decryptsKey(tempEncryptedSymmertricKeyLocation, prvKeyLocation):
    # decrypts symmertric key with prvkey and returns it
    pass

def decryptFile(tempEncryptedFileLocation, symmerticKey, fileName):
    # uses symmertric key to decrypt encrypted file and returns file location of decrypted file
    # saves file as fileName
    pass

def decrypt(otherName, otherIP, title, signingPubKeyLocation_NotYours, prvKeyLocation, fileName, myName):
    tempEncryptedFileLocation, tempEncryptedSymmertricKeyLocation, tempSignedKeyLocation =  downlaodFiles(otherName, otherIP, title) 
    
    signedCorrectly = checkSignKey(signingPubKeyLocation_NotYours, tempEncryptedSymmertricKeyLocation, tempSignedKeyLocation, tempEncryptedFileLocation, myName, title)
    
    if(signedCorrectly):
        symmerticKey = decryptsKey(tempEncryptedSymmertricKeyLocation, prvKeyLocation)
        DecryptedFileLocation = decryptFile(tempEncryptedFileLocation, symmerticKey, fileName)
        
        deleteTempFiles([tempEncryptedFileLocation, tempEncryptedSymmertricKeyLocation, tempSignedKeyLocation])
        return DecryptedFileLocation
    else:
        deleteTempFiles([tempEncryptedFileLocation, tempEncryptedSymmertricKeyLocation, tempSignedKeyLocation])
        return None

def main():
    Server_IP, myIP, myName = getUserInfo() 
    cytpoKeys, signingKeys = getFileLocations()
    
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
    
        encrypt(filelocation, cytpoKeys[0], signingKeys[1], Server_IP, myName, myIP, title, toName, toIP)
        print("File was uploaded")
    elif Mode == 2:
        # Decrypting
        otherName = input("Name: ")
        otherIP = input("IP: ")
        otherTitle = input("Title: ")
        fileName = input("where do you want to save the file: ")
        
        fileLocation = decrypt(otherName, otherIP, otherTitle, signingKeys[0], cytpoKeys[1], fileName, myName)
        if fileLocation != None:
            print(f'File has been saved to\n{fileLocation}')
        else:
            print("Symmertric Key does not match its signnature")
    
    return

if __name__ == "__main__": main()
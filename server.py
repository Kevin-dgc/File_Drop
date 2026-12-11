# imports

# Storage

def initStorage():
    # makes server storage directory
    pass

def getDataBase():
    # opens one database connection
    pass

def closeDataBase(error):
    # closes the database connection
    pass

def storedPath(storedName):
    # returns path of stored file
    pass

def saveEncryptedFile(fileData):
    # saves uploaded bytes
    pass

def deleteStoredFiles(L):
    # deletes all stored files
    pass

def requireFields(data, fields):
    # checks if all fields are in data
    pass

def jsonError(error):
    # sends errors
    pass

# User

def userToDict(row):
    # users into dict
    pass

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

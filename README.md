# File_Drop
Contributors: Kevin Geier-Conney, Yu Ting Keung, Mohammed Khalaf, Brandon Wu, Saif Majali, Ryan Glass

Alice will encrypt with Bobs public key the symmetric key and send both the encrypted symmetric key and the symmetric encrypted file to the server. Bob will then download the encrypted file and key, decrypt key to then decrypt file.
Alice will send (Name, IP, title, Efile size, Ekey size, Efile, Ekey) 
Alice will sign the encrypted symmetric key

All temp files are made and then deleted in the dir the client.py is run in

myIP might not be needed, depends on if this needs to work with a real CA

TODO:
    change encrypting and signing to work with file locations and not load data into mem - inc max file size
LeftToDO:
    GenerateKeyPairs.py
    
    getOtherNames - get data from server
    addSelfToServer - send data to server
    sendToServer - send data to server
    downlaodFiles - get data from server

    registerUser - post request to client
    listUsers - return data
    getUser - return data
    upload - post request to client
    inbox - return data
    findUpload - return data
    download - get data from client

Installing Dependencies:
Before running the application, install the required Python libraries:
    py -m pip install flask cryptography requests

Starting the Server
    py server.py

Generating Key Pairs
    py GenerateKeyPairs.py
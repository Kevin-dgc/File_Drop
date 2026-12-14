# File_Drop
Contributors: Kevin Geier-Conney, Yu Ting Keung, Mohammed Khalaf, Brandon Wu

Alice will encrypt with Bobs public key the symmetric key and send both the encrypted symmetric key and the symmetric encrypted file to the server. Bob will then download the encrypted file and key, decrypt key to then decrypt file.
Alice will send (Name, IP, title, Efile size, Ekey size, Efile, Ekey) 
Alice will sign the encrypted symmetric key

All temp files are made and then deleted in the dir the client.py is run in

myIP might not be needed, depends on if this needs to work with a real CA

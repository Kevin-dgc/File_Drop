from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding, rsa

def generateKeys():
    # prompt user to make pub prv rsa key pairs and where to save them to
    # allow user to pick custom location or to save keys in project/cur dir
    pass

def generateSigningKeys():
    # prompt user to make pub prv rsa signing key pairs and where to save them to
    # allow user to pick custom location or to save keys in project/cur dir
    pass

def main():
    generateKeys()
    generateSigningKeys()

if __name__ == "__main__": main()
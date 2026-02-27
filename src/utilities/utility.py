from passlib.hash import pbkdf2_sha256


def encrypt_decrypt(mode, password, hash=""):
    if mode == "encrypt":
        hash = pbkdf2_sha256.hash(password)
        return hash
    else:
        isvalid = pbkdf2_sha256.verify(password, hash)
        if isvalid == True:
            return True
        else:
            return False

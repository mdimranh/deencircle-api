import base64

from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad


class AESCipher:
    def __init__(self, key=None, iv=None):
        self.key = "XJgipphV4LtpsRtu00UaDqBbwM8UdWZy" if key is None else key
        self.iv = (
            "8545214841226958".encode("utf-8") if iv is None else iv.encode("utf-8")
        )

    def encrypt(self, data):
        data = pad(data.encode(), 16)
        cipher = AES.new(self.key.encode("utf-8"), AES.MODE_CBC, self.iv)
        return base64.b64encode(cipher.encrypt(data))

    def decrypt(self, enc):
        enc = base64.b64decode(enc)
        cipher = AES.new(self.key.encode("utf-8"), AES.MODE_CBC, self.iv)
        return unpad(cipher.decrypt(enc), 16)

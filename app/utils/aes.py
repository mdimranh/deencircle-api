import base64

from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad


class AESCipher:
    def __init__(self, key=None, iv=None):
        self.key = "XJgipphV4LtpsRtu00UaDqBbwM8UdWZy" if key is None else key
        self.iv = (
            "8545214841226958".encode("utf-8") if iv is None else iv.encode("utf-8")
        )

    def encrypt(self, data: str) -> str:
        data = pad(data.encode("utf-8"), AES.block_size)
        cipher = AES.new(self.key.encode("utf-8"), AES.MODE_CBC, self.iv)
        encrypted = cipher.encrypt(data)
        return base64.b64encode(encrypted).decode(
            "utf-8"
        )  # ✅ Return clean base64 string

    def decrypt(self, enc: str) -> str:
        encrypted_bytes = base64.b64decode(enc.encode("utf-8"))
        cipher = AES.new(self.key.encode("utf-8"), AES.MODE_CBC, self.iv)
        decrypted = cipher.decrypt(encrypted_bytes)
        return unpad(decrypted, AES.block_size).decode(
            "utf-8"
        )  # ✅ Return clean decrypted string

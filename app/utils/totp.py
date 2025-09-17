import base64
import datetime
import hashlib
import hmac
import struct
import time


class totp:

    def __init__(self, **kwargs):
        self.prefix = "" if "prefix" not in kwargs else str(kwargs["prefix"])
        self.secret = (
            self.generetae_secret() if "secret" not in kwargs else kwargs["secret"]
        )
        self.period = 30 if "period" not in kwargs else int(kwargs["period"])
        self.digits = 6 if "digits" not in kwargs else kwargs["digits"]

    def get_hotp_token(self, secret):
        key = base64.b32decode(secret, True)
        msg = struct.pack(">Q", int(time.time()) // self.period)
        h = hmac.new(key, msg, hashlib.sha1).digest()
        o = h[19] & 15
        h = (struct.unpack(">I", h[o : o + 4])[0] & 0x7FFFFFFF) % 1000000
        return h

    def get_totp_token(self, **kwargs):
        secret = self.secret if "secret" not in kwargs else kwargs["secret"]
        x = str(self.get_hotp_token(secret=secret))
        while len(x) != self.digits:
            x = "0" + x
        return x

    def generetae_secret(self):
        reandom_str = self.prefix + str(datetime.datetime.now().timestamp())
        reandom_str_bytes = reandom_str.encode("ascii")
        base64_bytes = base64.b32encode(reandom_str_bytes)
        secret = base64_bytes.decode("ascii")
        return secret

    def get_uri(self, friendly_name="", email=""):
        return f"otpauth://totp/{friendly_name}:{email}?secret={self.secret}&issuer={friendly_name}&algorithm=SHA1&digits={self.digits}&period={self.period}"

    def verify(self, secret, otp):
        token = self.get_totp_token(secret=secret)
        return str(token) == otp

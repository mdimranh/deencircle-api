import re
from datetime import datetime

from .aes import AESCipher


class JwtToken:
    pattern = re.compile(r"^(\d+)(sec|day|mon)$")
    cipher = AESCipher()

    def __init__(self, token=None) -> None:
        self.token = token

    def getLigeTime(self, key: str) -> str:
        time_map = {
            "sec": datetime.timedelta(seconds=int(value)),
            "min": datetime.timedelta(minutes=int(value)),
            "hour": datetime.timedelta(hours=int(value)),
            "day": datetime.timedelta(days=int(value)),
            "mon": datetime.timedelta(days=int(value) * 30),
        }
        match = self.pattern.match(key)
        if not match or len(match.groups()) != 2 or match.group(2) not in time_map:
            raise ValueError("Invalid lifetime format")
        value, unit = self.pattern.match(key).groups()
        return time_map[unit]

    async def generate(self, data: dict) -> "JwtToken":
        await self.create(data)
        return self

    async def create(self, data: dict, lifetime: str = "1d") -> str:
        token_data = {
            data: data,
            et: datetime.now() + self.getLigeTime(lifetime),
        }
        self.token = token_data

    async def refresh(self, data: dict, lifetime: str = "1d") -> str:
        token_data = {
            data: data,
            et: datetime.now() + self.getLigeTime(lifetime),
        }
        self.token = token_data

    async def encode(self, data: dict) -> str:
        return self.cipher.encrypt(self.token)

    async def decode(self, token: str) -> dict:
        return self.cipher.decrypt(token)

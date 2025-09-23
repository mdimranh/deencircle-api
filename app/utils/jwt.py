import json
import re
from datetime import datetime, timedelta

from .aes import AESCipher


def default_serializer(o):
    if isinstance(o, datetime):
        return o.isoformat()
    raise TypeError(f"Type {o.__class__.__name__} not serializable")


class JwtToken:
    pattern = re.compile(r"^(\d+)(sec|day|mon)$")
    cipher = AESCipher()

    def __init__(self, token=None) -> None:
        self.token = token

    def getLifeTime(self, key: str) -> str:
        time_map = {
            "sec": lambda value: timedelta(seconds=int(value)),
            "min": lambda value: timedelta(minutes=int(value)),
            "hour": lambda value: timedelta(hours=int(value)),
            "day": lambda value: timedelta(days=int(value)),
            "mon": lambda value: timedelta(days=int(value) * 30),
        }
        match = self.pattern.match(key)
        if not match or len(match.groups()) != 2 or match.group(2) not in time_map:
            raise ValueError("Invalid lifetime format")
        value, unit = self.pattern.match(key).groups()
        return time_map[unit](value)

    async def generate(self, data: dict) -> "JwtToken":
        await self.create(data)
        return self

    async def create(self, data: dict, lifetime: str = "1day") -> str:
        token_data = {
            "data": data,
            "et": datetime.now() + self.getLifeTime(lifetime),
        }
        self.token = await self.encode(token_data)

    async def refresh(self, data: dict, lifetime: str = "1day") -> str:
        token_data = {
            "data": data,
            "et": datetime.now() + self.getLifeTime(lifetime),
        }
        self.token = await self.encode(token_data)

    async def encode(self, data: dict) -> str:
        data = json.dumps(data, default=default_serializer)
        return self.cipher.encrypt(data)

    async def decode(self, token: str) -> dict:
        decoded = self.cipher.decrypt(token)
        return json.loads(decoded)

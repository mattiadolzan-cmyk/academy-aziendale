from typing import Literal
from pydantic import PositiveInt

from .common import Schema
from .user import Person


class RefreshRequest(Schema):
    refresh_token: str


class TokenPair(Schema):
    access_token: str
    refresh_token: str
    token_type: Literal["bearer"]
    expires_in: PositiveInt


class LoginResult(TokenPair):
    user: Person

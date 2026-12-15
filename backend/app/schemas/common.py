from typing import Annotated
from pydantic import BaseModel, ConfigDict, StringConstraints


Name = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)]


class Schema(BaseModel):
    model_config = ConfigDict(extra="forbid", from_attributes=True)


class ApiError(BaseModel):
    detail: str

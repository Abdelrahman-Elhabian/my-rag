from pydantic import BaseModel, Field
from typing import Optional


class PushRequest(BaseModel):
    do_reset: Optional[int] = Field(default=0, ge=0, le=1)


class SearchRequest(BaseModel):
    text: str
    limit: Optional[int] = 5
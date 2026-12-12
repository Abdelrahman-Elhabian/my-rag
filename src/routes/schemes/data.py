from pydantic import BaseModel, Field, validator
from typing import Optional

class ProcessRequest(BaseModel):
    file_id: Optional[str] = None
    chunk_size: int = Field(default=100, gt=0)
    overlap_size: int = Field(default=20, ge=0)
    do_reset: int = Field(default=0, ge=0, le=1)

    @validator("overlap_size")
    def validate_overlap(cls, overlap_size, values):
        chunk_size = values.get("chunk_size")
        if chunk_size is not None and overlap_size >= chunk_size:
            raise ValueError("overlap_size must be smaller than chunk_size")
        return overlap_size

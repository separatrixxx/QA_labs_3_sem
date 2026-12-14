from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class TaskResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: UUID
    reference: UUID
    title: str = Field(min_length=1, max_length=80)
    status: Literal["open", "done"]
    priority: int = Field(strict=True, ge=1, le=5)

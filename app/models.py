from datetime import date, datetime

from pydantic import BaseModel, Field, field_validator


class TaskCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    due_date: date

    @field_validator("title")
    @classmethod
    def title_not_blank(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("title must not be blank")
        return value


class TaskStatusUpdate(BaseModel):
    completed: bool


class Task(BaseModel):
    id: int
    title: str
    due_date: date
    completed: bool
    created_at: datetime

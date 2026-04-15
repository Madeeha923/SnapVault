from pydantic import BaseModel

class NoteCreate(BaseModel):
    title: str
    content: str

class NoteUpdate(BaseModel):
    title: str | None = None
    content: str | None = None

class NoteResponse(BaseModel):
    id: int
    title: str
    content: str
    category: str | None = None
    confidence_score: str | None = None

    class Config:
        from_attributes = True   # for SQLAlchemy -> Pydantic






from pydantic import BaseModel


class NoteCreate(BaseModel):
    id: int
    title: str

class NoteRead(NoteCreate):
    id: int
    title: str
from fastapi import Depends, FastAPI, HTTPException
from sqlmodel import Session, select
from app.database import Note, get_db_session
from app.schema import NoteCreate, NoteRead
from scalar_fastapi import get_scalar_api_reference

app = FastAPI(
    title="Notes API",
    description="Notes API",
    version="0.1.0",
)

@app.get("/notes", response_model=list[NoteRead])
def get_notes(db: Session = Depends(get_db_session)):
    notes = db.exec(select(Note)).all()
    return notes

@app.get("/notes/{note_id}", response_model=NoteRead)
def get_note(note_id: int, db: Session = Depends(get_db_session)):
    note = db.get(Note, note_id)
    if not note:
       raise HTTPException(status_code=404, detail="Note not found")
    return note.model_dump()

@app.post("/notes", response_model=NoteRead)
def create_note(note: NoteCreate, db: Session = Depends(get_db_session)):
    new_note= Note(title=note.title, content=note.content)

    db.add(new_note)
    db.commit()
    db.refresh(new_note)

    return new_note.model_dump()

@app.patch("/notes/{note_id}", response_model=NoteRead)
def update_note(note_id: int, note: NoteCreate, db: Session = Depends(get_db_session)):
    existing_note = db.get(Note, note_id)
    if not existing_note:
        raise HTTPException(status_code=404, detail="Note not found")

    existing_note.title = note.title
    existing_note.content = note.content

    db.add(existing_note)
    db.commit()
    db.refresh(existing_note)

    return existing_note.model_dump()

@app.delete("/notes/{note_id}", response_model=NoteRead)
def delete_note(note_id: int, db: Session = Depends(get_db_session)):
    note = db.get(Note, note_id)
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")

    db.delete(note)
    db.commit()

    return note.model_dump()



@app.get("/scalar", include_in_schema=False)
async def scalar_html():
    if app.openapi_url is None:
        return {"message": "OpenAPI schema is not available."}
    return get_scalar_api_reference(
        openapi_url=app.openapi_url,
        title="Scalar API Reference",
    )


from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models.notes import Note          # SQLAlchemy model 
from app.schemas.notes1 import NoteCreate, NoteResponse, NoteUpdate
from app.services.ml import ml_service   # to classify text

router = APIRouter(prefix="/notes", tags=["Notes"])

@router.post("", response_model=NoteResponse, status_code=status.HTTP_201_CREATED)
@router.post("/create", response_model=NoteResponse, status_code=status.HTTP_201_CREATED, include_in_schema=False)
def create_note(note_data: NoteCreate, db: Session = Depends(get_db)):
    #  ML classification
    category, confidence = ml_service.classify_note(
        note_data.title,
        note_data.content
    )

    # 2) create SQLAlchemy Note object
    note = Note(
        title=note_data.title,
        content=note_data.content,
        category=category,
        confidence_score=f"{confidence:.2f}%",
        # user_id = 1,
         )

    # 3) save to DB
    db.add(note)
    db.commit()
    db.refresh(note)

    # 4) return as response
    return note


@router.get("/", response_model=List[NoteResponse])
def list_notes(db: Session = Depends(get_db), skip: int = 0, limit: int = 20):
    notes = (
        db.query(Note)
        .offset(skip)
        .limit(limit)
        .all()
    )
    return notes



@router.get("/{note_id}", response_model = NoteResponse)
def get_note_by_id(
    note_id: int,
    db: Session = Depends(get_db)
):
   note = db.query(Note).filter(Note.id == note_id).first()
   if not note:
       raise HTTPException(
           status_code = 404,
           detail = "Note not found"

       )
   return note


@router.put("/{note_id}", response_model=NoteResponse)
def update_note(
    note_id: int,
    note_data: NoteUpdate,
    db: Session = Depends(get_db)
):
    note = db.query(Note).filter(Note.id == note_id).first()
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")

    if note_data.title is None and note_data.content is None:
        raise HTTPException(status_code=400, detail="Provide title or content to update")

    if note_data.title is not None:
        note.title = note_data.title
    if note_data.content is not None:
        note.content = note_data.content

    # Recompute classification after content/title changes.
    category, confidence = ml_service.classify_note(note.title, note.content)
    note.category = category
    note.confidence_score = f"{confidence:.2f}%"

    db.commit()
    db.refresh(note)
    return note


@router.delete("/{note_id}", status_code=status.HTTP_200_OK)
def delete_note(
    note_id: int,
    db: Session = Depends(get_db)
):
    note = db.query(Note).filter(Note.id == note_id).first()
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")

    db.delete(note)
    db.commit()
    return {"message": "Note deleted successfully", "note_id": note_id}




    
    



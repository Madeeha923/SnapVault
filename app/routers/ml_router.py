from fastapi import APIRouter
from pydantic import BaseModel
from app.services.ml import ml_service

router = APIRouter(prefix="/predict", tags=["Prediction"])

class NotePredictRequest(BaseModel):
    title: str
    content: str

class NotePredictResponse(BaseModel):
    category: str
    confidence: float
    text_preview: str

@router.post("/", response_model=NotePredictResponse)
def predict_note_category(data: NotePredictRequest):
    """
    Simple endpoint for predicting a note's category using ML model.
    """
    category, confidence = ml_service.classify_note(
        data.title, data.content
    )

    return NotePredictResponse(
        category=category,
        confidence=confidence,
        text_preview=f"{data.title[:50]}..."
    )




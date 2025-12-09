"""
Fake Review Detection API

This FastAPI application loads a voting classifier model and provides
a prediction endpoint to classify reviews as FAKE or REAL.

To run the server:
    cd backend
    pip install -r requirements.txt
    uvicorn app:app --reload

The server will be available at http://127.0.0.1:8000
API documentation at http://127.0.0.1:8000/docs
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import joblib
import os

# Load the model at startup
model_path = os.path.join(os.path.dirname(__file__), "text_pipeline_v1.joblib")
model = joblib.load(model_path)
print("Loaded model type in backend:", type(model))
print("Loaded model type in backend:", type(model))


app = FastAPI(title="Fake Review Detection API")

# Enable CORS for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ReviewRequest(BaseModel):
    """Request model for review text"""
    text: str


class PredictionResponse(BaseModel):
    """Response model for prediction"""
    prediction: str


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "message": "API is running"}


@app.post("/predict", response_model=PredictionResponse)
async def predict_review(review: ReviewRequest):
    """
    Predict if a review is FAKE or REAL.

    Assumes the loaded joblib is a text-processing pipeline (e.g. vectorizer +
    classifier) that can accept raw review text.
    """
    text = review.text

    try:
        # Model expects an iterable of samples
        raw_pred = model.predict([text])[0]
    except Exception as exc:
        # Surface a clean error instead of crashing with 500 and stacktrace
        raise RuntimeError(f"Model prediction failed: {exc}") from exc

    # Normalize prediction to "FAKE" or "REAL"
    if isinstance(raw_pred, (int, float)):
        # Common convention: 0 = FAKE, 1 = REAL (adjust if your model differs)
        pred_str = "REAL" if raw_pred == 1 else "FAKE"
    else:
        pred_str = str(raw_pred).strip().upper()
        if pred_str in {"0", "FAKE", "NEGATIVE", "FALSE"}:
            pred_str = "FAKE"
        elif pred_str in {"1", "REAL", "POSITIVE", "TRUE"}:
            pred_str = "REAL"
        else:
            # Fallback: keep whatever the model returned
            pred_str = pred_str or "FAKE"

    return PredictionResponse(prediction=pred_str)


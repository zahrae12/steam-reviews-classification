from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from app.predict import predict_review

# Create the FastAPI application
app = FastAPI(
    title="Steam Reviews Classification API",
    description="Classifies Steam reviews as Recommended or Not Recommended.",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Define the expected request format


class ReviewRequest(BaseModel):
    review: str


# Basic endpoint to check whether the API is running
@app.get("/")
def home():
    return {
        "message": "Steam Reviews Classification API is running!"
    }


# Endpoint to classify a review
@app.post(
    "/predict",
    responses={
        400: {"description": "Invalid or empty review"}
    }
)
def predict(request: ReviewRequest):
    try:
        result = predict_review(request.review)
        return result

    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )

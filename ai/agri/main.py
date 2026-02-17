from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import time
from .model import load_model, predict_image
from .rate_limit import check_rate_limit
from .utils import fetch_image_bytes

app = FastAPI(title="DeltaCare Agri AI")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

model = load_model()

class PredictResponse(BaseModel):
    diseaseName: str
    confidenceScore: float
    riskLevel: str
    treatmentSteps: list[str]
    modelVersion: str

class PredictRequest(BaseModel):
    imageUrl: str

@app.post("/predict", response_model=PredictResponse)
async def predict(payload: PredictRequest):
    if not check_rate_limit():
        raise HTTPException(status_code=429, detail="rate_limited")

    image_bytes = fetch_image_bytes(payload.imageUrl)
    if not image_bytes:
        raise HTTPException(status_code=400, detail="image_fetch_failed")

    start = time.time()
    result = await predict_image(model, image_bytes)
    elapsed = time.time() - start

    if result["confidenceScore"] < 0.6:
        return PredictResponse(
            diseaseName="Unknown",
            confidenceScore=result["confidenceScore"],
            riskLevel="LOW",
            treatmentSteps=["Please retake a clearer image."],
            modelVersion=result["modelVersion"],
        )

    return PredictResponse(**result)

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import joblib
import pandas as pd

app = FastAPI(title="Digital Twin AI API", description="Risk prediction API for digital twin")

# Load the trained model
model = joblib.load("model/best_model.pkl")

class PredictionRequest(BaseModel):
    speed: float
    load: float
    temperature: float

class PredictionResponse(BaseModel):
    prediction: float
    status: str

@app.post("/predict", response_model=PredictionResponse)
async def predict(request: PredictionRequest):
    try:
        # Create input dataframe
        input_data = pd.DataFrame([[request.speed, request.load, request.temperature]],
                                  columns=['speed', 'load', 'temperature'])

        # Make prediction
        prediction = model.predict(input_data)[0]

        return PredictionResponse(
            prediction=float(prediction),
            status="success"
        )

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/")
async def home():
    return {
        "message": "Digital Twin AI API",
        "endpoints": {
            "predict": "POST /predict - requires JSON with speed, load, temperature"
        }
    }
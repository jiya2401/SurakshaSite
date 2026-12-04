from fastapi import FastAPI
from pydantic import BaseModel, Field
from src.safety_twin.fusion import classify_context

app = FastAPI(title="Industrial Construction Safety Research Prototype",
              version="0.1.0",
              description="Research/demo API. Not for operational safety decisions.")

class ContextRequest(BaseModel):
    person_in_zone: bool
    equipment_state: str = Field(pattern="^(ACTIVE|INACTIVE)$")
    gas_ppm: float = Field(ge=0, description="Illustrative simulated value, not a real sensor reading")

@app.get("/health")
def health():
    return {"status": "ok", "mode": "research_prototype"}

@app.post("/api/v1/context")
def evaluate_context(payload: ContextRequest):
    return classify_context(payload.person_in_zone, payload.equipment_state, payload.gas_ppm)

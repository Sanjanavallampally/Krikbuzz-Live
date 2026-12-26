from fastapi import APIRouter
from backend.simulator import score
router = APIRouter(
    prefix = "/predictions",
    tags =["AI Predictions"]
)
@router.get("/next-over")
def predict_next_over():
    current_run_rate = score["run_rate"]
    wickets = score["wickets"]
    predicted_runs = round(current_run_rate*6/6)
    if wickets >=8:
        predicted_runs = max(2, predicted_runs -3)
    elif wickets >=5:
        predicted_runs = max(3, predicted_runs -1)
    return{
        "match":"India",
        "current_score": f'{score["runs"]}/{wickets}',
        "current_overs": f'{score["overs"]}.{score["balls"]}',
        "predicted_next_over_runs": predicted_runs,
        "predicition_type":" Statistical estimate"
    }
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel,Field
from sqlalchemy import func

from backend.database import get_db
from backend.models import User, Prediction
router = APIRouter(
    prefix="/leaderboard",
    tags=["Leaderboard"]
)
class PredictionSubmit(BaseModel):
    user_id: int
    predicted_runs: int = Field(ge=0, le=60)
class ActualRuns(BaseModel):
    actual_runs:int = Field(ge =0,le=60)

@router.post("/predict")
def submit_prediction(
    data: PredictionSubmit,
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(
        User.id == data.user_id
    ).first()

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    prediction = Prediction(
        user_id=data.user_id,
        predicted_runs=data.predicted_runs,
        points=0
    )

    db.add(prediction)
    db.commit()
    db.refresh(prediction)

    return {
        "message": "Prediction submitted successfully",
        "prediction_id": prediction.id,
        "user": user.name,
        "predicted_runs": prediction.predicted_runs
    }
@router.post("/calculate/{prediction_id}")
def calculate_points(
    prediction_id: int,
    data : ActualRuns,
    db:Session = Depends(get_db)
):
    prediction = db.query(Prediction).filter(Prediction.id == prediction_id).first() 
    if not prediction:
        raise HTTPException(status_code=404, detail="Prediction not found")
    if prediction.actual_runs is not None:
        raise HTTPException(status_code=400, detail="points already calculated")
    difference = abs (prediction.predicted_runs - data.actual_runs)
    if difference == 0:
        points = 10
    elif difference <= 2:
        points = 5
    elif difference <= 5:
        points =2
    else:
        points = 0
    prediction.actual_runs = data.actual_runs
    prediction.points =points
    db.commit()
    return{
        "message":"Points calculated successfully",
        "predicted_runs": prediction.predicted_runs,
        "actual_runs": data.actual_runs,
        "difference": difference,
        "points_awarded": points
    }
    

@router.get("/")
def get_leaderboard(db: Session = Depends(get_db)):
    results = (
        db.query(
            User.name,
            func.sum(Prediction.points).label("total_points")
        )
        .join(Prediction, User.id == Prediction.user_id)
        .group_by(User.id, User.name)
        .order_by(func.sum(Prediction.points).desc())
        .all()
    )

    return [
        {
            "name": result.name,
            "points": result.total_points or 0
        }
        for result in results
    ]

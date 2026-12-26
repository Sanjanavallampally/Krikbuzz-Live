from fastapi import APIRouter
from backend.simulator import get_live_score
router =APIRouter(prefix="/matches",tags=["Cricket Matches"])

matches_data =[
    {
        "id":1,
        "team1":"India",
        "team2":"Australia",
        "team1_score":185,
        "team1_wickets":4,
        "overs":18.2,
        "status":"Live"
   }
]
@router.get("/live-score")
def live_score():
    return get_live_score()
@router.get("/")
def get_matches():
    return matches_data
@router.get("/{match_id}")
def get_match(match_id:int):
    for match in matches_data:
        if match["id"] == match_id:
            return match
    return{"message":"match not found"}

from fastapi import APIRouter
from backend.database.db import db

router = APIRouter()

# Dummy route (optional)
@router.get("/workout")
def workout_data():
    return {"reps": 10, "status": "Good Form"}


# Main route (with performance score)
@router.get("/workouts")
def get_workouts():
    data = list(db.workouts.find({}, {"_id": 0}))

    total_reps = len(data)

    if total_reps <= 5:
        score = "Beginner"
    elif total_reps <= 12:
        score = "Intermediate"
    else:
        score = "Advanced"

    return {
        "workouts": data,
        "total_reps": total_reps,
        "performance": score
    }
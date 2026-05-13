from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.routes import workout

app = FastAPI()

# ✅ ADD CORS HERE
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routes
app.include_router(workout.router)

@app.get("/")
def home():
    return {"message": "AI Fitness Assistant Running 🚀"}

from backend.routes import diet

app.include_router(diet.router)
from backend.routes import workout

app.include_router(workout.router)
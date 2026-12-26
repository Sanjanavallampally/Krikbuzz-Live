from contextlib import asynccontextmanager
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
import asyncio
from backend.database import engine,Base
from backend import models
from backend.auth import router as auth_router
from backend.matches import router as matches_router
from backend.simulator import score, update_score
from backend.predictions import router as predictions_router
from backend.leaderboard import router as leaderboard_router
from backend.ask_match import router as ask_match_router
from backend.chat import router as chat_router
Base.metadata.create_all(bind=engine)
@asynccontextmanager
async def lifespan(app:FastAPI):
    simulator_task = asyncio.create_task(update_score())
    yield
    simulator_task.cancel()
    try:
        await simulator_task
    except asyncio.CancelledError:
        pass

app = FastAPI(
    title="Krikbuzz Live",
    description="Live Cricket Match Centre with AI",
    version="1.0.0",
    lifespan=lifespan
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5500",
        "http://localhost:5500",
        "https://krikbuzz-live-frontend-rouge.vercel.app",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(auth_router)
app.include_router(matches_router)
app.include_router(predictions_router)
app.include_router(leaderboard_router)
app.include_router(chat_router)
app.include_router(ask_match_router)

@app.get("/")
def home():
    return {
        "message": "Welcome to Krikbuzz Live!!",
        "status": "Application is running"
    }
@app.get("/api/health")
def health():
    return {"status": "ok"}

@app.websocket("/ws/live-score")
async def live_score_websocket(websocket: WebSocket):
    await websocket.accept()
    print("WebSocket connected!")
    try:
        while True:
            await websocket.send_json(score)
            await asyncio.sleep(3)

    except WebSocketDisconnect:
        print("User disconnected from live score")
@app.get("/debug/routes")
def debug_routes():
    routes = []
    for route in app.routes:
        path = getattr(route,"path",None)
        if path:
            routes.append({
                "path":path,
                "type": type(route).__name__
            })
    return routes
            
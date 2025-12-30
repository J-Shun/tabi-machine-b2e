from fastapi import FastAPI
from app.database import engine, Base
from app.models import user
from app.models import trip
from app.models import trip_item
from app.models import refresh_token
from app.routers import tabi
from app.api import auth
from app.api import trips
from app.api import trip_items
from fastapi.middleware.cors import CORSMiddleware


origins = [
    "http://localhost:5173", # Vite dev
    "http://127.0.0.1:5173",
    "https://*.ngrok-free.app",  # 用 ngrok 時允許
]

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Tabi Machine FastAPI",
    description="A FastAPI application for Tabi Machine functionalities.",
    version="0.1.0"
)

# router
app.include_router(tabi.router, prefix="/api", tags=["tabi"])
app.include_router(auth.router, prefix="/api", tags=["auth"])
app.include_router(trips.router, prefix="/api", tags=["trips"])
app.include_router(trip_items.router, prefix="/api", tags=["trip_items"])

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def root():
    return {
        "status" : 'running',
        "message" : "Welcome to Tabi Machine FastAPI!"
    }
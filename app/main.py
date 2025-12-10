from fastapi import FastAPI
from app.routers import tabi
from fastapi.middleware.cors import CORSMiddleware

origins = [
    "http://localhost:5173", # Vite dev
    "http://127.0.0.1:5173",
    "https://*.ngrok-free.app",  # 用 ngrok 時允許
]

app = FastAPI(
    title="Tabi Machine FastAPI",
    description="A FastAPI application for Tabi Machine functionalities.",
    version="0.1.0"
)

# router
app.include_router(tabi.router, prefix="/api", tags=["tabi"])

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
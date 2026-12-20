
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import APP_NAME, FRONTEND_URL
from app.api.routes import router


app = FastAPI(
    title=APP_NAME,
    description="AI-powered business analytics assistant",
    version="0.1.0",
)


allowed_origins = [
    FRONTEND_URL,
    "https://data-pilot-ai-snowy.vercel.app",
    "http://127.0.0.1:5173",
    "http://localhost:5173",
]


# Allow Vite development frontend from private LAN addresses.
lan_origin_regex = (
    r"^https?://("
    r"localhost|127\.0\.0\.1|"
    r"192\.168\.\d{1,3}\.\d{1,3}|"
    r"10\.\d{1,3}\.\d{1,3}\.\d{1,3}|"
    r"172\.(1[6-9]|2\d|3[01])\.\d{1,3}\.\d{1,3}"
    r"):5173$"
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_origin_regex=lan_origin_regex,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def root():
    return {
        "application": APP_NAME,
        "message": "DataPilot AI backend is running",
        "version": "0.1.0",
    }


app.include_router(router)

import os
from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

load_dotenv(Path(__file__).parent.parent / ".env")

app = FastAPI(
    title="Receipt Expense Tracker API",
    description="영수증 OCR 기반 지출 관리 API",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# uploads 디렉토리 자동 생성
UPLOAD_DIR = Path(__file__).parent / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)

# data 디렉토리 및 expenses.json 자동 생성
DATA_DIR = Path(__file__).parent / "data"
DATA_DIR.mkdir(exist_ok=True)
EXPENSES_FILE = DATA_DIR / "expenses.json"
if not EXPENSES_FILE.exists():
    EXPENSES_FILE.write_text("[]", encoding="utf-8")


@app.get("/")
def root():
    return {"message": "Receipt Expense Tracker API", "docs": "/docs"}


@app.get("/health")
def health():
    return {"status": "ok"}

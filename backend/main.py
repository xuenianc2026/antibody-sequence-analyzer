
import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from translate import translate_dna
from protparam import analyze_protein

app = FastAPI(
    title="AbSeq Analyzer API",
    version="1.0.0"
)

# Replace with your actual GitHub Pages origin.
# Example: https://yourname.github.io
allowed_origins = [
    origin.strip()
    for origin in os.getenv(
        "ALLOWED_ORIGINS",
        "http://localhost:8000,http://127.0.0.1:8000"
    ).split(",")
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


class SequenceRequest(BaseModel):
    sequence: str = Field(min_length=1, max_length=40000)


@app.get("/")
def home():
    return {
        "name": "AbSeq Analyzer",
        "version": "1.0.0",
        "status": "running"
    }


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.post("/api/translate")
def translate(request: SequenceRequest):
    try:
        records = translate_dna(request.sequence)
        return {"translations": records}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=502, detail=str(e))


@app.post("/api/protparam")
def protparam(request: SequenceRequest):
    try:
        result = analyze_protein(request.sequence)
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

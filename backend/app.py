from __future__ import annotations

import json
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .agents import critique_receipt, explain_receipt, generate_receipt
from .models import ReceiptRequest, ReceiptResponse


app = FastAPI(title="Food Receipt Planner", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/api/receipt", response_model=ReceiptResponse)
def build_receipt(payload: ReceiptRequest) -> ReceiptResponse:
    receipt = generate_receipt(payload)
    critic = critique_receipt(receipt, payload)
    explanation = explain_receipt(receipt, critic, payload)
    return ReceiptResponse(receipt=receipt, critic=critic, explanation=explanation)


@app.get("/api/samples")
def samples() -> dict:
    data_path = Path(__file__).parent / "data" / "sample_receipts.json"
    with data_path.open("r", encoding="ascii") as f:
        data = json.load(f)
    return {"samples": data}

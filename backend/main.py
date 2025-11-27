# backend/main.py
from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
import numpy as np
import cv2

from fall_model import simple_fall_heuristic

app = FastAPI()

# 프론트 도메인 허용 (Vite: 5173, CRA: 3000)
origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.post("/api/fall-detect")
async def fall_detect(file: UploadFile = File(...)):
    """
    프론트에서 보낸 한 프레임(JPEG)을 받아서 낙상 여부 리턴
    """
    img_bytes = await file.read()
    nparr = np.frombuffer(img_bytes, np.uint8)
    img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

    if img is None:
        return {"fall": False, "score": 0.0, "error": "decode_failed"}

    is_fall, score = simple_fall_heuristic(img)

    return {
        "fall": is_fall,
        "score": score,
    }

"""FastAPI 入口"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from analyzer import analyze

app = FastAPI(title="Awatcher", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/analyze/{symbol}")
async def analyze_symbol(symbol: str):
    symbol = symbol.strip()
    if not symbol.isdigit():
        raise HTTPException(status_code=400, detail="代码必须为纯数字")
    try:
        return analyze(symbol)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"分析失败: {e}")


@app.get("/api/health")
async def health():
    return {"status": "ok"}

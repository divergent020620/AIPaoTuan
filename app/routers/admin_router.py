from fastapi import APIRouter
from app.services.seed_service import seed_service
from config import CONFIG_FILE
import json
import os

router = APIRouter(tags=["admin"])


@router.get("/seeds/{table_name}")
async def get_seed_table(table_name: str):
    data = seed_service.get_table(table_name)
    return data


@router.get("/seeds")
async def list_seed_tables():
    return {"tables": seed_service.list_tables()}


@router.get("/config")
async def get_config():
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    from config import DEFAULT_CONFIG
    return DEFAULT_CONFIG


@router.put("/config")
async def update_config(data: dict):
    os.makedirs(os.path.dirname(CONFIG_FILE), exist_ok=True)
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    return data


@router.get("/health")
async def health():
    from config import DEEPSEEK_API_KEY
    return {
        "status": "ok",
        "api_configured": bool(DEEPSEEK_API_KEY and DEEPSEEK_API_KEY != "your_deepseek_api_key_here"),
        "version": "1.0.0"
    }

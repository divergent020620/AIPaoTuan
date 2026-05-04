from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
import uvicorn
import os
from config import DATA_DIR, WORLDS_DIR, CHARACTERS_DIR, SESSIONS_DIR, SEED_TABLES_DIR, CONFIG_FILE, DEFAULT_CONFIG, STATIC_DIR

os.makedirs(WORLDS_DIR, exist_ok=True)
os.makedirs(CHARACTERS_DIR, exist_ok=True)
os.makedirs(SESSIONS_DIR, exist_ok=True)
os.makedirs(SEED_TABLES_DIR, exist_ok=True)

import json
if not os.path.exists(CONFIG_FILE):
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(DEFAULT_CONFIG, f, ensure_ascii=False, indent=2)

app = FastAPI(title="aiPaoTuan", description="AI本地跑团游戏", version="1.0.0")

from app.routers import world_router, character_router, game_router, dice_router, admin_router

app.include_router(world_router.router, prefix="/api")
app.include_router(character_router.router, prefix="/api")
app.include_router(game_router.router, prefix="/api")
app.include_router(dice_router.router, prefix="/api")
app.include_router(admin_router.router, prefix="/api")

app.mount("/", StaticFiles(directory=STATIC_DIR, html=True), name="static")

if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)

from fastapi import APIRouter, HTTPException
from app.repositories.world_repo import world_repo
from app.services.world_generator import world_generator
from app.services.seed_service import seed_service
from app.models.world import WorldGenerateRequest, WorldModel
import json

router = APIRouter(tags=["world"])


@router.get("/world/templates")
async def get_world_templates():
    genre_table = seed_service.get_table("genre_types")
    return genre_table


@router.post("/world/generate")
async def generate_world(req: WorldGenerateRequest):
    params = {
        "seed_word": req.seed_word,
        "genre": req.genre,
        "sub_genre": req.sub_genre,
        "sliders": req.sliders,
        "toggle_flags": req.toggle_flags
    }
    world_data = world_generator.generate(params)
    world_repo.save(WorldModel(**world_data))
    return world_data


@router.get("/world/generate-preview")
async def generate_preview(seed_word: str = "", genre: str = "high_fantasy"):
    params = {"seed_word": seed_word, "genre": genre, "sub_genre": "", "sliders": {}, "toggle_flags": {}}
    world_data = world_generator.generate(params)
    return {
        "id": world_data["id"],
        "name": world_data["name"],
        "continent_count": len(world_data.get("geography", {}).get("continents", [])),
        "race_count": len(world_data.get("races", [])),
        "faction_count": len(world_data.get("factions", [])),
        "city_count": len(world_data.get("cities", [])),
        "npc_count": len(world_data.get("npcs", [])),
        "summary": f"世界: {world_data['name']}, 大陆: {len(world_data.get('geography',{}).get('continents',[]))}, 种族: {len(world_data.get('races',[]))}, 势力: {len(world_data.get('factions',[]))}"
    }


@router.get("/world/list")
async def list_worlds():
    worlds = world_repo.list_all()
    from app.repositories.character_repo import character_repo
    result = []
    for w in worlds:
        char_count = len([c for c in character_repo.list_all() if getattr(c, 'world_id', '') == w.id])
        result.append({
            "id": w.id,
            "name": w.name,
            "genre": w.generation_params.genre if w.generation_params else "",
            "created_at": str(w.created_at),
            "character_count": char_count,
            "last_played": str(w.updated_at)
        })
    return result


@router.get("/world/{world_id}")
async def get_world(world_id: str):
    world = world_repo.get(world_id)
    if not world:
        raise HTTPException(404, "世界不存在")
    return world.model_dump()


@router.put("/world/{world_id}")
async def update_world(world_id: str, data: dict):
    world = world_repo.get(world_id)
    if not world:
        raise HTTPException(404, "世界不存在")
    existing = world.model_dump()
    existing.update(data)
    existing["updated_at"] = __import__("datetime").datetime.now().isoformat()
    world_repo.save(WorldModel(**existing))
    return existing


@router.delete("/world/{world_id}")
async def delete_world(world_id: str):
    if not world_repo.delete(world_id):
        raise HTTPException(404, "世界不存在")
    return {"ok": True}


@router.post("/world/{world_id}/ai-enhance")
async def ai_enhance_world(world_id: str):
    world = world_repo.get(world_id)
    if not world:
        raise HTTPException(404, "世界不存在")
    world_data = world.model_dump()
    narrative = world_generator.ai_enhance(world_data)
    world_data["ai_narrative"] = narrative
    world_repo.save(WorldModel(**world_data))
    return {"narrative": narrative}

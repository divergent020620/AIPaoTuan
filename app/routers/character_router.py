from fastapi import APIRouter, HTTPException
from app.repositories.character_repo import character_repo
from app.services.character_generator import character_generator
from app.models.character import CharacterModel
from datetime import datetime

router = APIRouter(tags=["character"])


@router.post("/characters/generate")
async def generate_character(data: dict):
    char_data = character_generator.generate(data)
    character_repo.save(CharacterModel(**char_data))
    return char_data


@router.post("/characters/random-name")
async def random_name(race: str = "human", gender: str = "female"):
    from app.services.character_generator import CharacterGenerator
    cg = CharacterGenerator()
    identity = cg._gen_identity("random_" + race, race, gender)
    return {"name": identity["name"], "race": identity["race"], "gender": identity["gender"]}


@router.get("/characters/list")
async def list_characters():
    chars = character_repo.list_all()
    result = []
    for c in chars:
        result.append({
            "id": c.id,
            "name": c.name,
            "race": c.identity.race if c.identity else "",
            "gender": c.identity.gender if c.identity else "",
            "level": c.progression.level if c.progression else 1,
            "world_id": c.world_id,
            "created_at": str(c.created_at),
            "hp": f"{c.derived_stats.current_hp}/{c.derived_stats.max_hp}" if c.derived_stats else "?",
            "sex_count": c.sexual_history.total_encounters if c.sexual_history else 0,
            "partner_count": c.sexual_history.total_partners if c.sexual_history else 0,
        })
    return result


@router.get("/characters/{char_id}")
async def get_character(char_id: str):
    char = character_repo.get(char_id)
    if not char:
        raise HTTPException(404, "角色不存在")
    return char.model_dump()


@router.put("/characters/{char_id}")
async def update_character(char_id: str, data: dict):
    char = character_repo.get(char_id)
    if not char:
        raise HTTPException(404, "角色不存在")
    existing = char.model_dump()
    existing.update(data)
    existing["updated_at"] = datetime.now().isoformat()
    character_repo.save(CharacterModel(**existing))
    return existing


@router.delete("/characters/{char_id}")
async def delete_character(char_id: str):
    if not character_repo.delete(char_id):
        raise HTTPException(404, "角色不存在")
    return {"ok": True}


@router.get("/characters/{char_id}/relationships")
async def get_relationships(char_id: str):
    char = character_repo.get(char_id)
    if not char:
        raise HTTPException(404, "角色不存在")
    return char.relationships.model_dump() if char.relationships else {}


@router.put("/characters/{char_id}/relationships/{npc_id}")
async def update_npc_relationship(char_id: str, npc_id: str, data: dict):
    char = character_repo.get(char_id)
    if not char:
        raise HTTPException(404, "角色不存在")
    rels = char.relationships.model_dump() if char.relationships else {}
    npcs = rels.get("npcs", [])
    for n in npcs:
        if n.get("npc_id") == npc_id:
            n.update(data)
            break
    else:
        npcs.append({"npc_id": npc_id, **data})
    rels["npcs"] = npcs
    char_data = char.model_dump()
    char_data["relationships"] = rels
    char_data["updated_at"] = datetime.now().isoformat()
    character_repo.save(CharacterModel(**char_data))
    return rels


@router.post("/characters/{char_id}/sex/encounter")
async def record_encounter(char_id: str, encounter: dict):
    char = character_repo.get(char_id)
    if not char:
        raise HTTPException(404, "角色不存在")
    history = char.sexual_history.model_dump() if char.sexual_history else {}
    encounter_log = history.get("encounter_log", [])
    encounter_log.append(encounter)
    history["encounter_log"] = encounter_log
    history["total_encounters"] = history.get("total_encounters", 0) + 1
    char_data = char.model_dump()
    char_data["sexual_history"] = history
    char_data["updated_at"] = datetime.now().isoformat()
    character_repo.save(CharacterModel(**char_data))
    return history


@router.get("/characters/{char_id}/sex/stats")
async def get_sex_stats(char_id: str):
    char = character_repo.get(char_id)
    if not char:
        raise HTTPException(404, "角色不存在")
    return {
        "total_encounters": char.sexual_history.total_encounters if char.sexual_history else 0,
        "total_partners": char.sexual_history.total_partners if char.sexual_history else 0,
        "libido": char.sexuality.libido if char.sexuality else 0,
        "orientation": char.sexuality.orientation if char.sexuality else "",
        "kinks_count": len(char.sexuality.kinks) if char.sexuality else 0,
        "sexual_skills": [s.model_dump() for s in char.skills if s.category in ("sexual","sexual_social","sexual_magic")] if char.skills else [],
        "current_arousal": char.current_sexual_status.current_arousal if char.current_sexual_status else 0,
        "body_measurements": char.body.measurements.model_dump() if char.body and char.body.measurements else {},
    }

from fastapi import APIRouter, HTTPException
from app.repositories.session_repo import session_repo
from app.repositories.character_repo import character_repo
from app.repositories.world_repo import world_repo
from app.services.game_engine import game_engine
from app.services.dice_service import DiceService
from app.models.session import SessionCreateRequest, ActionRequest
from datetime import datetime
import json

router = APIRouter(tags=["game"])
dice_service = DiceService()


@router.post("/sessions")
async def create_session(req: SessionCreateRequest):
    char = character_repo.get(req.character_id)
    if not char:
        raise HTTPException(404, "角色不存在")
    world = world_repo.get(req.world_id)
    if not world:
        raise HTTPException(404, "世界不存在")
    session_data = game_engine.new_session(req.world_id, req.character_id)
    world_data = world.model_dump()
    char_data = char.model_dump()
    session_data["game_state"]["current_location"] = (world_data.get("cities", [{}])[0].get("name", "冒险的起点") if world_data.get("cities") else "冒险的起点")
    from app.models.session import SessionModel
    session_repo.save(SessionModel(**session_data))
    return session_data


@router.post("/sessions/{session_id}/action")
async def process_action(session_id: str, req: ActionRequest):
    session = session_repo.get(session_id)
    if not session:
        raise HTTPException(404, "会话不存在")
    char = character_repo.get(session.character_id)
    if not char:
        raise HTTPException(404, "角色不存在")
    world = world_repo.get(session.world_id)
    if not world:
        raise HTTPException(404, "世界不存在")

    dice_result = None
    if req.use_dice:
        try:
            dice_result = dice_service.roll(req.use_dice).model_dump()
        except:
            pass
    if req.dice_result:
        dice_result = req.dice_result

    session_dict = session.model_dump()
    world_dict = world.model_dump()
    char_dict = char.model_dump()

    result = game_engine.process_action(world_dict, char_dict, session_dict, req.action, dice_result)

    from app.models.session import SessionModel
    from app.models.character import CharacterModel
    session_repo.save(SessionModel(**result["session"]))
    character_repo.save(CharacterModel(**result["character"]))

    return {"dm_response": result["dm_response"], "stat_changes": result.get("stat_changes", []), "choices": result.get("choices")}


@router.get("/sessions/list")
async def list_sessions():
    sessions = session_repo.list_all()
    result = []
    for s in sessions:
        result.append({
            "id": s.id,
            "character_id": s.character_id,
            "world_id": s.world_id,
            "status": s.status,
            "location": s.game_state.current_location if s.game_state else "",
            "chapter": s.game_state.chapter_title if s.game_state else "",
            "created_at": str(s.created_at),
            "updated_at": str(s.updated_at),
        })
    return result


@router.get("/sessions/{session_id}")
async def get_session(session_id: str):
    session = session_repo.get(session_id)
    if not session:
        raise HTTPException(404, "会话不存在")
    return session.model_dump()


@router.put("/sessions/{session_id}")
async def update_session(session_id: str, data: dict):
    session = session_repo.get(session_id)
    if not session:
        raise HTTPException(404, "会话不存在")
    existing = session.model_dump()
    for key, value in data.items():
        if isinstance(value, dict) and isinstance(existing.get(key), dict):
            existing[key].update(value)
        else:
            existing[key] = value
    existing["updated_at"] = datetime.now().isoformat()
    from app.models.session import SessionModel
    session_repo.save(SessionModel(**existing))
    return existing


@router.delete("/sessions/{session_id}")
async def delete_session(session_id: str):
    if not session_repo.delete(session_id):
        raise HTTPException(404, "会话不存在")
    return {"ok": True}


@router.get("/sessions/{session_id}/summary")
async def get_summary(session_id: str):
    session = session_repo.get(session_id)
    if not session:
        raise HTTPException(404, "会话不存在")
    char = character_repo.get(session.character_id)
    world = world_repo.get(session.world_id)
    return {
        "session_id": session_id,
        "character_name": char.name if char else "",
        "world_name": world.name if world else "",
        "location": session.game_state.current_location if session.game_state else "",
        "time": session.game_state.current_time if session.game_state else "",
        "chapter": session.game_state.chapter_title if session.game_state else "",
        "active_quests": session.game_state.active_quests if session.game_state else [],
        "recent_events": session.conversation_context.key_recap_points if session.conversation_context else [],
    }

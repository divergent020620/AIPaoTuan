from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class NPCRelationship(BaseModel):
    npc_id: str
    name: str
    type: str = "neutral"
    affection: int = 0
    trust: int = 0
    respect: int = 0
    fear: int = 0
    attraction: int = 0
    sexual_tension: int = 0
    relationship_tags: list[str] = []
    history: list[str] = []
    sexual_history: list[dict] = []
    romance_flags: dict = {}


class FactionReputation(BaseModel):
    faction_id: str
    name: str = ""
    reputation: int = 0
    rank: str = ""


class SexualReputation(BaseModel):
    location: str = ""
    rumor: str = ""


class RelationshipData(BaseModel):
    npcs: list[NPCRelationship] = []
    factions: list[FactionReputation] = []
    sexual_reputation: list[SexualReputation] = []

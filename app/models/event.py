from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class WorldEvent(BaseModel):
    id: str
    title: str
    description: str
    event_type: str = "world"
    trigger_condition: str = ""
    effects: list[dict] = []
    resolved: bool = False
    timestamp: str = ""


class QuestObjective(BaseModel):
    text: str
    done: bool = False


class Quest(BaseModel):
    id: str
    title: str
    giver: str = ""
    status: str = "in_progress"
    objectives: list[QuestObjective] = []
    rewards: str = ""
    time_limit: str = ""
    days_remaining: int = 0


class ChoiceConsequence(BaseModel):
    chapter: int = 1
    choice: str = ""
    consequence: str = ""
    consequence_pending: str = ""


class GameEvent(BaseModel):
    id: str = ""
    title: str = ""
    description: str = ""
    event_type: str = "random"
    effects: dict = {}


class WorldEventState(BaseModel):
    active_events: list[GameEvent] = []
    world_state_flags: dict = {}
    player_choices_matter: list[ChoiceConsequence] = []
    knowledge_discovered: list[str] = []

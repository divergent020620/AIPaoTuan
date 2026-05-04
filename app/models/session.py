from pydantic import BaseModel
from typing import Optional


class Message(BaseModel):
    role: str
    content: str
    timestamp: str = ""
    color: str = ""


class NPCState(BaseModel):
    alive: bool = True
    current_location: str = ""
    mood: str = ""
    current_goal: str = ""
    knows_about_player: list[str] = []


class SessionLocation(BaseModel):
    name: str = ""
    description: str = ""
    connections: list[str] = []


class GameState(BaseModel):
    current_location: str = ""
    current_location_desc: str = ""
    current_time: str = ""
    chapter: int = 1
    chapter_title: str = ""
    weather: str = ""
    moon_phase: str = ""
    active_quests: list[dict] = []
    completed_quests: list[dict] = []
    world_state_flags: dict = {}
    player_choices_matter: list[dict] = []
    knowledge_discovered: list[str] = []
    economy_state: dict = {}
    intro_shown: bool = False


class ConversationContext(BaseModel):
    system_prompt_version: int = 1
    dm_style: str = "immersive_dark_fantasy"
    narrative_tone: str = "gritty_with_hope"
    compressed_history_summary: str = ""
    message_count: int = 0
    token_count_estimate: int = 0
    last_compression_at: str = ""
    key_recap_points: list[str] = []


class SessionModel(BaseModel):
    id: str = ""
    character_id: str = ""
    world_id: str = ""
    created_at: str = ""
    updated_at: str = ""
    status: str = "active"
    play_time_hours: float = 0.0
    save_slot: int = 1

    game_state: GameState = GameState()
    npc_states: dict = {}
    conversation_context: ConversationContext = ConversationContext()
    conversation_history: list[Message] = []


class SessionCreateRequest(BaseModel):
    character_id: str
    world_id: str


class ActionRequest(BaseModel):
    action: str
    use_dice: Optional[str] = None
    dice_result: Optional[dict] = None


class SessionSummary(BaseModel):
    session_id: str
    character_name: str
    world_name: str
    location: str
    time: str
    chapter: str
    active_quests: list[dict]
    recent_events: list[str]
    key_npcs: list[str]


class SessionListItem(BaseModel):
    id: str
    character_id: str
    world_id: str
    created_at: str
    updated_at: str
    status: str
    location: str
    chapter_title: str

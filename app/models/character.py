from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from .relationship import RelationshipData


class BodyMeasurements(BaseModel):
    bust_cm: int = 0
    waist_cm: int = 0
    hip_cm: int = 0
    cup_size: str = ""
    description: str = ""


class BodyData(BaseModel):
    height_cm: int = 170
    weight_kg: int = 60
    measurements: BodyMeasurements = BodyMeasurements()
    body_type: str = "average"
    skin_tone: str = ""
    hair_color: str = ""
    hair_style: str = ""
    eye_color: str = ""
    distinguishing_marks: list[str] = []
    intimate_piercings: list[str] = []
    tattoos: list[dict] = []
    grooming: dict = {}
    voice: dict = {}
    sexual_characteristics: dict = {}


class SexualityData(BaseModel):
    orientation: str = "heterosexual"
    orientation_details: str = ""
    libido: int = 5
    libido_description: str = ""
    dominance: str = "switch"
    dominance_details: str = ""
    experience_level: str = ""
    kinks: list[dict] = []
    limits: list[str] = []
    fetishes: list[str] = []
    turn_offs: list[str] = []
    orgasm_characteristics: dict = {}


class SexualEncounterLog(BaseModel):
    date: str = ""
    partner: str = ""
    partner_gender: str = ""
    partner_race: str = ""
    location: str = ""
    duration_minutes: int = 0
    type: str = "casual"
    initiator: str = "mutual"
    player_orgasms: int = 0
    partner_orgasms: int = 0
    activities: list[str] = []
    kinks_explored: list[str] = []
    mood: str = ""
    notes: str = ""


class NotablePartner(BaseModel):
    name: str = ""
    role_in_life: str = ""
    times: int = 0
    relationship: str = ""
    significance: str = ""


class SexualHistoryData(BaseModel):
    total_encounters: int = 0
    total_partners: int = 0
    encounter_log: list[SexualEncounterLog] = []
    notable_partners: list[NotablePartner] = []
    virginity_details: dict = {}
    longest_dry_spell_days: int = 0


class CurrentSexualStatus(BaseModel):
    last_orgasm: str = ""
    last_partner: str = ""
    menstrual_cycle: dict = {}
    pregnancy_status: dict = {}
    birth_control: str = ""
    std_status: str = "clean"
    current_arousal: int = 0
    arousal_state: str = "normal"


class IdentityData(BaseModel):
    race: str = "human"
    subrace: str = ""
    gender: str = ""
    age: int = 25
    apparent_age: int = 25
    birthplace: str = ""
    background: str = ""
    personality_traits: list[str] = []
    flaws: list[str] = []
    ideals: list[str] = []
    bonds: list[str] = []
    appearance: str = ""
    voice_style: str = ""
    secret: str = ""
    title: str = ""


class Skill(BaseModel):
    name: str
    level: int = 1
    attribute: str = ""
    category: str = ""


class Talent(BaseModel):
    name: str = ""
    description: str = ""
    tier: str = "common"


class EquippedItem(BaseModel):
    name: str = ""
    type: str = ""
    damage: str = ""
    properties: list[str] = []
    ac_bonus: int = 0


class EquippedGear(BaseModel):
    main_hand: Optional[EquippedItem] = None
    off_hand: Optional[EquippedItem] = None
    armor: Optional[EquippedItem] = None
    accessory_1: Optional[EquippedItem] = None
    accessory_2: Optional[EquippedItem] = None


class BackpackItem(BaseModel):
    name: str = ""
    type: str = ""
    qty: int = 1
    effect: str = ""


class Inventory(BaseModel):
    equipped: EquippedGear = EquippedGear()
    backpack: list[BackpackItem] = []


class Wallet(BaseModel):
    gold_dragon: int = 0
    silver_scale: int = 0
    copper_claw: int = 0


class Companion(BaseModel):
    npc_id: str = ""
    name: str = ""
    type: str = ""
    species: str = ""
    bond_level: int = 1
    stats: dict = {}
    abilities: list[str] = []


class Achievement(BaseModel):
    id: str = ""
    name: str = ""
    desc: str = ""
    unlocked_at: str = ""


class SexualMilestone(BaseModel):
    name: str = ""
    unlocked: bool = False
    progress: str = ""


class Progression(BaseModel):
    level: int = 1
    experience: int = 0
    xp_to_next: int = 1000
    total_play_time_hours: float = 0.0
    sexual_milestones: list[SexualMilestone] = []


class Attributes(BaseModel):
    strength: int = 10
    dexterity: int = 10
    constitution: int = 10
    intelligence: int = 10
    wisdom: int = 10
    charisma: int = 10
    luck: int = 10
    sexual_stamina: int = 5
    sexual_technique: int = 5
    seduction: int = 5


class DerivedStats(BaseModel):
    max_hp: int = 20
    current_hp: int = 20
    armor_class: int = 10
    initiative: int = 0
    speed: int = 30
    carry_capacity: int = 100
    sanity: dict = {"current": 100, "max": 100}
    corruption: dict = {"current": 0, "max": 100}
    arousal_max: int = 100
    arousal_thresholds: dict = {"mild": 20, "moderate": 40, "high": 60, "desperate": 80, "peak": 100}


class GenerationParams(BaseModel):
    seed_word: str = ""
    genre: str = "high_fantasy"
    gender: str = "random"
    generation_style: str = "balanced"


class CharacterModel(BaseModel):
    id: str = ""
    name: str = ""
    title: str = ""
    portrait_seed: str = ""
    created_at: str = ""
    updated_at: str = ""
    world_id: str = ""

    identity: IdentityData = IdentityData()
    body: BodyData = BodyData()
    sexuality: SexualityData = SexualityData()
    sexual_history: SexualHistoryData = SexualHistoryData()
    current_sexual_status: CurrentSexualStatus = CurrentSexualStatus()

    attributes: Attributes = Attributes()
    derived_stats: DerivedStats = DerivedStats()

    skills: list[Skill] = []
    talents: list[Talent] = []

    inventory: Inventory = Inventory()
    wallet: Wallet = Wallet()

    relationships: RelationshipData = RelationshipData()
    companions: list[Companion] = []

    progression: Progression = Progression()
    achievements: list[Achievement] = []
    status_effects: list[str] = []
    conditions: list[str] = []

    generation_params: GenerationParams = GenerationParams()

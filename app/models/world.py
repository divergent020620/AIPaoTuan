from pydantic import BaseModel
from typing import Optional


class Plane(BaseModel):
    name: str
    type: str = "material"
    description: str = ""


class Cosmology(BaseModel):
    universe_origin: str = ""
    planes_of_existence: list[Plane] = []


class Region(BaseModel):
    name: str = ""
    ruler: str = ""
    population: str = ""
    cities: list[dict] = []


class Continent(BaseModel):
    name: str = ""
    climate_zones: list[str] = []
    biomes: list[str] = []
    special_features: list[str] = []
    regions: list[Region] = []


class Geography(BaseModel):
    continents: list[Continent] = []


class TimelineEvent(BaseModel):
    era: str = ""
    year: str = ""
    events: list[str] = []


class Culture(BaseModel):
    name: str = ""
    values: list[str] = []
    customs: list[str] = []
    taboos: list[str] = []
    language: str = ""
    art_style: str = ""


class Race(BaseModel):
    name: str = ""
    subraces: list[str] = []
    lifespan: str = ""
    traits: list[str] = []
    population_ratio: str = ""


class MagicSubtype(BaseModel):
    name: str = ""
    subtypes: list[str] = []


class MagicSystem(BaseModel):
    name: str = ""
    types: list[MagicSubtype] = []
    mana_system: str = ""
    schools: list[str] = []


class Religion(BaseModel):
    name: str = ""
    type: str = ""
    deity: str = ""
    beliefs: list[str] = []
    hierarchy: list[str] = []
    power_level: str = ""


class Faction(BaseModel):
    id: str = ""
    name: str = ""
    type: str = ""
    power_level: int = 1
    territory: list[str] = []
    leader: str = ""
    goals: list[str] = []
    description: str = ""
    relationships: dict = {}
    secrets: list[str] = []
    services: list[str] = []
    joinable: bool = False
    perks: list[str] = []


class Economy(BaseModel):
    currency: dict = {}
    exchange_rate: str = ""
    major_trades: list[str] = []
    guilds: list[str] = []


class District(BaseModel):
    name: str = ""
    description: str = ""
    notable_locations: list[dict] = []


class City(BaseModel):
    name: str = ""
    size: str = ""
    description: str = ""
    population: str = ""
    districts: list[District] = []


class NPC(BaseModel):
    id: str = ""
    name: str = ""
    role: str = ""
    race: str = ""
    location: str = ""
    traits: list[str] = []
    personality: str = ""
    goals: str = ""
    secrets: str = ""
    status: str = "alive"
    gender: str = ""
    age: int = 0
    appearance: str = ""
    faction: str = ""
    relationships: dict = {}
    romance_available: bool = False
    sexual_orientation: str = ""
    sexual_openness: str = ""


class SeedParams(BaseModel):
    continent_count: int = 3
    magic_density: str = "high"
    technology_level: str = "steampunk_medieval"
    conflict_level: str = "high"
    mystery_density: str = "very_high"
    moral_ambiguity: str = "grey"


class WorldGenParams(BaseModel):
    seed_word: str = ""
    genre: str = "high_fantasy"
    sub_genre: str = ""
    sliders: dict = {}
    toggle_flags: dict = {}


class WorldModel(BaseModel):
    id: str = ""
    seed: str = ""
    name: str = ""
    created_at: str = ""
    updated_at: str = ""

    cosmology: Cosmology = Cosmology()
    geography: Geography = Geography()
    history_timeline: list[TimelineEvent] = []
    cultures: list[Culture] = []
    races: list[Race] = []
    magic_system: MagicSystem = MagicSystem()
    religions: list[Religion] = []
    factions: list[Faction] = []
    economy: Economy = Economy()
    cities: list[City] = []
    npcs: list[NPC] = []

    world_seed_params: SeedParams = SeedParams()
    generation_params: WorldGenParams = WorldGenParams()
    story_events: list[dict] = []
    world_state: dict = {}
    ai_narrative: str = ""


class WorldListItem(BaseModel):
    id: str
    name: str
    genre: str
    created_at: str
    character_count: int
    last_played: str


class WorldGenerateRequest(BaseModel):
    seed_word: str = ""
    genre: str = "high_fantasy"
    sub_genre: str = "dark_fantasy"
    sliders: dict = {}
    toggle_flags: dict = {}


class WorldGeneratePreview(BaseModel):
    id: str
    name: str
    continent_count: int
    race_count: int
    faction_count: int
    city_count: int
    npc_count: int
    summary: str

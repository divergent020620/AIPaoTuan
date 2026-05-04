from .base_repo import BaseRepo
from app.models.character import CharacterModel
from config import CHARACTERS_DIR


character_repo = BaseRepo[CharacterModel](CHARACTERS_DIR, CharacterModel)

from .base_repo import BaseRepo
from app.models.world import WorldModel
from config import WORLDS_DIR


world_repo = BaseRepo[WorldModel](WORLDS_DIR, WorldModel)

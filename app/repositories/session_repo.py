from .base_repo import BaseRepo
from app.models.session import SessionModel
from config import SESSIONS_DIR


session_repo = BaseRepo[SessionModel](SESSIONS_DIR, SessionModel)

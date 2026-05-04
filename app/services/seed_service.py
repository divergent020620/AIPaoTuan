import json
import random
from app.repositories.seed_repo import SeedRepo
from app.services.seed_data import ALL_SEED_DATA


class SeedService:
    def __init__(self):
        self.repo = SeedRepo()
        self._ensure_defaults()

    def _ensure_defaults(self):
        for name, data in ALL_SEED_DATA.items():
            if not self.repo.load(name):
                self.repo.save(name, data)

    def get_table(self, name: str) -> dict:
        data = self.repo.load(name)
        if not data:
            self._ensure_defaults()
            data = self.repo.load(name) or {}
        return data

    def random_pick(self, table_name: str, key: str = "items", count: int = 1) -> list:
        table = self.get_table(table_name)
        if not table:
            return []
        if key in table:
            items = table[key]
        elif isinstance(table, list):
            items = table
        elif isinstance(table, dict):
            items = list(table.values())
        else:
            items = []
        items = [item for item in items if item]
        if not items:
            return []
        if count >= len(items):
            return items[:]
        return random.sample(items, count)

    def random_pick_one(self, table_name: str, key: str = "items") -> str:
        result = self.random_pick(table_name, key, 1)
        return result[0] if result else ""

    def deterministic_pick(self, seed: str, sub_seed: str, table_name: str, key: str = "items") -> str:
        from app.utils.id_generator import deterministic_choice
        table = self.get_table(table_name)
        if not table:
            return ""
        if key in table:
            items = table[key]
        elif isinstance(table, list):
            items = table
        elif isinstance(table, dict):
            items = list(table.values())
        else:
            items = []
        items = [item for item in items if item]
        if not items:
            return ""
        return deterministic_choice(seed, sub_seed, items) or ""

    def deterministic_multi_pick(self, seed: str, sub_seed: str, table_name: str,
                                  key: str = "items", count: int = 3) -> list:
        from app.utils.id_generator import deterministic_shuffle
        table = self.get_table(table_name)
        if not table:
            return []
        if key in table:
            items = table[key]
        elif isinstance(table, list):
            items = table
        elif isinstance(table, dict):
            items = list(table.values())
        else:
            items = []
        items = [item for item in items if item]
        if not items:
            return []
        shuffled = deterministic_shuffle(seed, sub_seed, items)
        return shuffled[:count]

    def list_tables(self) -> list[str]:
        return self.repo.list_tables()


seed_service = SeedService()

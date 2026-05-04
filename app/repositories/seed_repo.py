import json
import os
from config import SEED_TABLES_DIR


class SeedRepo:
    def __init__(self):
        self.directory = SEED_TABLES_DIR
        os.makedirs(self.directory, exist_ok=True)

    def load(self, table_name: str) -> dict:
        path = os.path.join(self.directory, f"{table_name}.json")
        if not os.path.exists(path):
            return {}
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)

    def save(self, table_name: str, data: dict):
        os.makedirs(self.directory, exist_ok=True)
        path = os.path.join(self.directory, f"{table_name}.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def list_tables(self) -> list[str]:
        if not os.path.exists(self.directory):
            return []
        return [f[:-5] for f in os.listdir(self.directory) if f.endswith(".json")]

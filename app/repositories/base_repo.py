import json
import os
from typing import TypeVar, Generic, Optional

T = TypeVar("T")


class BaseRepo(Generic[T]):
    def __init__(self, directory: str, model_class):
        self.directory = directory
        self.model_class = model_class
        os.makedirs(directory, exist_ok=True)

    def _path(self, id: str) -> str:
        return os.path.join(self.directory, f"{id}.json")

    def get(self, id: str) -> Optional[T]:
        path = self._path(id)
        if not os.path.exists(path):
            return None
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return self.model_class(**data)

    def save(self, entity: T) -> T:
        if hasattr(entity, "model_dump"):
            data = entity.model_dump()
        elif hasattr(entity, "dict"):
            data = entity.dict()
        else:
            data = entity
        path = self._path(data["id"])
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        return entity

    def delete(self, id: str) -> bool:
        path = self._path(id)
        if os.path.exists(path):
            os.remove(path)
            return True
        return False

    def list_all(self) -> list[T]:
        results = []
        if not os.path.exists(self.directory):
            return results
        for filename in os.listdir(self.directory):
            if filename.endswith(".json"):
                filepath = os.path.join(self.directory, filename)
                with open(filepath, "r", encoding="utf-8") as f:
                    data = json.load(f)
                results.append(self.model_class(**data))
        return sorted(results, key=lambda x: getattr(x, "updated_at", getattr(x, "created_at", "")), reverse=True)

    def count(self) -> int:
        if not os.path.exists(self.directory):
            return 0
        return len([f for f in os.listdir(self.directory) if f.endswith(".json")])

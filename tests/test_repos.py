import pytest
import os
import sys
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from app.repositories.base_repo import BaseRepo
from app.repositories.world_repo import world_repo
from app.repositories.character_repo import character_repo
from app.repositories.session_repo import session_repo
from app.repositories.seed_repo import SeedRepo


class TestBaseRepo:
    def test_save_and_get(self, tmp_path):
        class FakeModel:
            def __init__(self, **data):
                self.__dict__.update(data)
            def model_dump(self):
                return self.__dict__

        repo = BaseRepo(str(tmp_path), FakeModel)
        entity = FakeModel(id="test_1", name="Test", created_at="2024-01-01")
        repo.save(entity)
        result = repo.get("test_1")
        assert result is not None
        assert result.__dict__["name"] == "Test"

    def test_list_all(self, tmp_path):
        class FakeModel:
            def __init__(self, **data):
                self.__dict__.update(data)
            def model_dump(self):
                return self.__dict__

        repo = BaseRepo(str(tmp_path), FakeModel)
        repo.save(FakeModel(id="a", name="A", created_at="2024-01-01", updated_at="2024-01-01"))
        repo.save(FakeModel(id="b", name="B", created_at="2024-01-02", updated_at="2024-01-02"))
        results = repo.list_all()
        assert len(results) == 2

    def test_delete(self, tmp_path):
        class FakeModel:
            def __init__(self, **data):
                self.__dict__.update(data)
            def model_dump(self):
                return self.__dict__

        repo = BaseRepo(str(tmp_path), FakeModel)
        repo.save(FakeModel(id="x", name="X", created_at="2024-01-01", updated_at="2024-01-01"))
        assert repo.delete("x") is True
        assert repo.get("x") is None
        assert repo.delete("nonexistent") is False


class TestSeedRepo:
    def test_save_and_load(self, tmp_path):
        repo = SeedRepo()
        repo.directory = str(tmp_path)
        repo.save("test_table", {"items": ["a", "b", "c"]})
        loaded = repo.load("test_table")
        assert loaded == {"items": ["a", "b", "c"]}

    def test_list_tables(self, tmp_path):
        repo = SeedRepo()
        repo.directory = str(tmp_path)
        repo.save("table1", {})
        repo.save("table2", {})
        tables = repo.list_tables()
        assert "table1" in tables
        assert "table2" in tables

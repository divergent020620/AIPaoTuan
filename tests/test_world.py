import pytest
import os
import sys
import json

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from app.services.seed_service import seed_service
from app.services.world_generator import world_generator


class TestSeedService:
    def test_genre_types(self):
        table = seed_service.get_table("genre_types")
        assert "genres" in table
        assert len(table["genres"]) >= 15

    def test_slider_defaults(self):
        table = seed_service.get_table("genre_types")
        assert "slider_defaults" in table
        assert "high_fantasy" in table["slider_defaults"]

    def test_random_pick(self):
        result = seed_service.random_pick("world_prefixes", count=3)
        assert len(result) <= 3

    def test_deterministic_pick(self):
        r1 = seed_service.deterministic_pick("test_seed", "sub1", "world_prefixes")
        r2 = seed_service.deterministic_pick("test_seed", "sub1", "world_prefixes")
        assert r1 == r2

    def test_all_seed_tables_available(self):
        tables = seed_service.list_tables()
        assert len(tables) > 0
        assert "genre_types" in tables


class TestWorldGenerator:
    def test_generate_basic(self):
        params = {"seed_word": "test_seed_42", "genre": "high_fantasy", "sub_genre": "", "sliders": {}, "toggle_flags": {}}
        world = world_generator.generate(params)
        assert world["id"].startswith("w_")
        assert len(world["name"]) > 0
        assert "cosmology" in world
        assert "geography" in world
        assert len(world.get("races", [])) > 0
        assert len(world.get("factions", [])) > 0
        assert len(world.get("npcs", [])) > 0

    def test_deterministic_generation(self):
        params = {"seed_word": "det_seed_99", "genre": "dark_fantasy", "sub_genre": "", "sliders": {}, "toggle_flags": {}}
        w1 = world_generator.generate(params)
        w2 = world_generator.generate(params)
        assert w1["name"] == w2["name"]
        assert w1["seed"] == w2["seed"]

    def test_different_seeds_different(self):
        w1 = world_generator.generate({"seed_word": "seed_a", "genre": "high_fantasy", "sub_genre": "", "sliders": {}, "toggle_flags": {}})
        w2 = world_generator.generate({"seed_word": "seed_b", "genre": "high_fantasy", "sub_genre": "", "sliders": {}, "toggle_flags": {}})
        assert w1["name"] != w2["name"] or len(w1["races"]) != len(w2["races"])

    def test_different_genres_different(self):
        w1 = world_generator.generate({"seed_word": "seed_x", "genre": "high_fantasy", "sub_genre": "", "sliders": {}, "toggle_flags": {}})
        w2 = world_generator.generate({"seed_word": "seed_x", "genre": "cyberpunk", "sub_genre": "", "sliders": {}, "toggle_flags": {}})
        assert w1["races"] != w2["races"] or w1["magic_system"]["name"] != w2["magic_system"]["name"]

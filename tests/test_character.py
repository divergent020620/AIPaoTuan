import pytest
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from app.services.character_generator import character_generator


class TestCharacterGenerator:
    def test_generate_basic(self):
        params = {"seed_word": "test_char_1", "world_id": "world_test", "race": "random", "gender": "random", "generation_style": "balanced"}
        char = character_generator.generate(params)
        assert char["id"].startswith("ch_")
        assert len(char["name"]) > 0
        assert "identity" in char
        assert "body" in char
        assert "sexuality" in char
        assert "attributes" in char
        assert "skills" in char

    def test_generate_specific_race(self):
        params = {"seed_word": "test_human", "world_id": "w1", "race": "人类", "gender": "female", "generation_style": "social"}
        char = character_generator.generate(params)
        assert char["identity"]["race"] == "人类"
        assert char["identity"]["gender"] == "female"

    def test_deterministic(self):
        params = {"seed_word": "det_char", "world_id": "w1", "race": "random", "gender": "random", "generation_style": "balanced"}
        c1 = character_generator.generate(params)
        c2 = character_generator.generate(params)
        assert c1["name"] == c2["name"]
        assert c1["identity"]["race"] == c2["identity"]["race"]

    def test_body_data(self):
        params = {"seed_word": "body_test", "world_id": "w1", "race": "random", "gender": "female", "generation_style": "erotic"}
        char = character_generator.generate(params)
        body = char["body"]
        assert body["height_cm"] > 130
        assert body["weight_kg"] > 30
        assert "measurements" in body
        assert "sexual_characteristics" in body

    def test_sexuality_data(self):
        params = {"seed_word": "sex_test", "world_id": "w1", "race": "random", "gender": "random", "generation_style": "erotic"}
        char = character_generator.generate(params)
        sex = char["sexuality"]
        assert "orientation" in sex
        assert sex["libido"] > 0
        assert len(sex.get("kinks", [])) > 0

    def test_inventory(self):
        params = {"seed_word": "inv_test", "world_id": "w1", "race": "random", "gender": "random", "generation_style": "balanced"}
        char = character_generator.generate(params)
        inv = char["inventory"]
        assert "equipped" in inv
        assert "backpack" in inv
        assert len(inv.get("backpack", [])) > 0

    def test_different_styles_different(self):
        c1 = character_generator.generate({"seed_word": "style_a", "world_id": "w1", "race": "random", "gender": "random", "generation_style": "combat"})
        c2 = character_generator.generate({"seed_word": "style_a", "world_id": "w1", "race": "random", "gender": "random", "generation_style": "social"})
        assert c1["skills"] != c2["skills"]

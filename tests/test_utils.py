import pytest
import os
import json
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from app.utils.dice_parser import parse_dice, roll_ability, roll_check
from app.utils.id_generator import generate_id, deterministic_random, deterministic_choice, deterministic_shuffle


class TestDiceParser:
    def test_parse_simple(self):
        result = parse_dice("1d20")
        assert "rolls" in result
        assert len(result["rolls"]) == 1
        assert 1 <= result["rolls"][0] <= 20

    def test_parse_with_modifier(self):
        result = parse_dice("2d6+3")
        assert len(result["rolls"]) == 2
        assert result["modifier"] == 3
        assert result["total"] == sum(result["rolls"]) + 3

    def test_parse_default(self):
        result = parse_dice("")
        assert len(result["rolls"]) == 1
        assert 1 <= result["rolls"][0] <= 20

    def test_ability_roll(self):
        scores = roll_ability()
        assert len(scores) == 6
        for s in scores:
            assert 3 <= s <= 18

    def test_check_success(self):
        result = roll_check(5, 10)
        assert "success" in result
        assert "total" in result


class TestIdGenerator:
    def test_generate_id(self):
        id1 = generate_id()
        id2 = generate_id()
        assert id1 != id2
        assert len(id1) > 0

    def test_deterministic_random(self):
        v1 = deterministic_random("seed1", "sub1", 0, 100)
        v2 = deterministic_random("seed1", "sub1", 0, 100)
        assert v1 == v2

        v3 = deterministic_random("seed2", "sub1", 0, 100)
        assert v1 != v3

    def test_deterministic_choice(self):
        items = ["a", "b", "c", "d", "e"]
        c1 = deterministic_choice("seed", "test", items)
        c2 = deterministic_choice("seed", "test", items)
        assert c1 == c2
        assert c1 in items

    def test_deterministic_shuffle(self):
        items = [1, 2, 3, 4, 5]
        s1 = deterministic_shuffle("seed", "a", items)
        s2 = deterministic_shuffle("seed", "a", items)
        assert s1 == s2
        assert sorted(s1) == sorted(items)

import pytest
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from app.services.context_manager import context_manager
from app.services.relationship_system import relationship_system


class TestContextManager:
    def test_compress_history(self):
        messages = []
        for i in range(50):
            messages.append({"role": "user", "content": f"action {i}", "timestamp": ""})
            messages.append({"role": "assistant", "content": f"response {i}", "timestamp": ""})
        compressed, summary = context_manager.compress_history(messages)
        assert len(compressed) <= len(messages)
        assert len(summary) > 0

    def test_build_system_prompt(self):
        world = {"name": "测试世界", "cosmology": {"universe_origin": "测试创世"}, "races": [{"name": "人类"}, {"name": "影族"}], "magic_system": {"name": "测试魔法"}, "factions": [], "npcs": []}
        character = {"name": "测试角色", "identity": {"race": "人类", "background": "测试背景", "personality_traits": ["勇敢"], "flaws": [], "appearance": "", "voice_style": "", "secret": "", "gender": ""}, "body": {"height_cm": 170, "weight_kg": 60, "body_type": "普通"}, "inventory": {"equipped": {}}, "sexuality": {"orientation": "hetero", "kinks": []}, "skills": [], "current_sexual_status": {"current_arousal": 0}}
        session = {"game_state": {"current_location": "测试地点", "current_location_desc": "", "current_time": "", "weather": "", "moon_phase": "", "active_quests": [], "knowledge_discovered": [], "player_choices_matter": [], "world_state_flags": {}}, "conversation_history": []}
        prompt = context_manager.build_system_prompt(world, character, session)
        assert "测试世界" in prompt
        assert "测试角色" in prompt


class TestRelationshipSystem:
    def test_update_affection(self):
        rel = {"affection": 50, "history": []}
        updated = relationship_system.update_affection(rel, 10, "帮忙完成任务")
        assert updated["affection"] == 60
        assert len(updated["history"]) == 1

    def test_affection_capped(self):
        rel = {"affection": 95}
        updated = relationship_system.update_affection(rel, 20)
        assert updated["affection"] == 100

        rel2 = {"affection": -95}
        updated2 = relationship_system.update_affection(rel2, -20)
        assert updated2["affection"] == -100

    def test_record_sexual_encounter(self):
        rel = {"affection": 50, "attraction": 40, "sexual_tension": 60, "sexual_history": [], "romance_flags": {"progress": 30}}
        encounter = {"attraction_delta": 10, "tension_delta": -15, "romance_delta": 15, "activities": ["口交"]}
        updated = relationship_system.record_sexual_encounter(rel, encounter)
        assert updated["attraction"] == 50
        assert updated["sexual_tension"] == 45
        assert len(updated["sexual_history"]) == 1

    def test_check_romance_available(self):
        npc_rel = {"affection": 50, "trust": 40}
        npc_data = {"romance_available": True}
        result = relationship_system.check_romance_available(npc_rel, npc_data)
        assert result["available"] is True

        npc_rel2 = {"affection": 10, "trust": 10}
        result2 = relationship_system.check_romance_available(npc_rel2, npc_data)
        assert result2["available"] is False

from typing import Optional


class RelationshipSystem:
    def update_affection(self, npc_rel: dict, delta: int, reason: str = "") -> dict:
        if not npc_rel:
            return {}
        npc_rel["affection"] = max(-100, min(100, npc_rel.get("affection", 0) + delta))
        if reason:
            npc_rel.setdefault("history", []).append(reason)
        return npc_rel

    def update_trust(self, npc_rel: dict, delta: int, reason: str = "") -> dict:
        if not npc_rel:
            return {}
        npc_rel["trust"] = max(0, min(100, npc_rel.get("trust", 0) + delta))
        if reason:
            npc_rel.setdefault("history", []).append(reason)
        return npc_rel

    def update_attraction(self, npc_rel: dict, delta: int, reason: str = "") -> dict:
        if not npc_rel:
            return {}
        npc_rel["attraction"] = max(0, min(100, npc_rel.get("attraction", 0) + delta))
        npc_rel["sexual_tension"] = max(0, min(100, npc_rel.get("sexual_tension", 0) + delta))
        if reason:
            npc_rel.setdefault("history", []).append(reason)
        return npc_rel

    def record_sexual_encounter(self, npc_rel: dict, encounter: dict) -> dict:
        if not npc_rel:
            return {}
        npc_rel.setdefault("sexual_history", []).append(encounter)
        npc_rel["attraction"] = max(0, min(100, npc_rel.get("attraction", 0) + encounter.get("attraction_delta", 5)))
        npc_rel["sexual_tension"] = max(0, min(100, npc_rel.get("sexual_tension", 0) + encounter.get("tension_delta", -10)))
        romance = npc_rel.get("romance_flags", {})
        romance["progress"] = min(100, max(0, romance.get("progress", 0) + encounter.get("romance_delta", 10)))
        npc_rel["romance_flags"] = romance
        return npc_rel

    def update_faction_reputation(self, faction_rel: dict, delta: int) -> dict:
        if not faction_rel:
            return {}
        faction_rel["reputation"] = max(-100, min(100, faction_rel.get("reputation", 0) + delta))
        return faction_rel

    def get_relationship_summary(self, npc_rel: dict) -> str:
        if not npc_rel:
            return "无关系"
        affection = npc_rel.get("affection", 0)
        trust = npc_rel.get("trust", 0)
        attraction = npc_rel.get("attraction", 0)
        tension = npc_rel.get("sexual_tension", 0)
        parts = []
        parts.append(f"好感: {affection}")
        parts.append(f"信任: {trust}")
        if attraction > 20:
            parts.append(f"吸引力: {attraction}")
        if tension > 30:
            parts.append(f"性张力: {tension}")
        return " | ".join(parts)

    def check_romance_available(self, npc_rel: dict, npc_data: dict = None) -> dict:
        result = {"available": False, "reason": ""}
        if not npc_rel:
            return result
        if not npc_data or not npc_data.get("romance_available", False):
            result["reason"] = "该角色不可攻略"
            return result
        if npc_rel.get("affection", 0) < 30:
            result["reason"] = "好感度不足"
            return result
        if npc_rel.get("trust", 0) < 20:
            result["reason"] = "信任度不足"
            return result
        result["available"] = True
        return result


relationship_system = RelationshipSystem()

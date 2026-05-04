from datetime import datetime
import re
from app.services.context_manager import context_manager
from app.services.ai_service import ai_service
from app.services.relationship_system import relationship_system
from app.services.dice_service import DiceService
from app.utils.dice_parser import parse_dice
from app.utils.id_generator import generate_id


class GameEngine:
    def __init__(self):
        self.dice = DiceService()

    def process_action(self, world: dict, character: dict, session: dict, action: str, dice_result: dict = None) -> dict:
        action = self._resolve_macros(action)
        messages = context_manager.prepare_messages(world, character, session)

        dice_text = ""
        if dice_result:
            total = dice_result.get('total', 0)
            detail = dice_result.get('detail', str(total))
            dc = dice_result.get('difficulty', 0) or dice_result.get('dc', 0)
            if dc > 0:
                success = total >= dc
                crit = dice_result.get('critical_success') or (dice_result.get('rolls', [None])[0] == 20)
                cfail = dice_result.get('critical_failure') or (dice_result.get('rolls', [None])[0] == 1)
                if crit: verdict = '🎉自然20大成功'
                elif cfail: verdict = '💀自然1大失败'
                elif success: verdict = f'✅成功(≥DC{dc})'
                else: verdict = f'❌失败(<DC{dc})'
                dice_text = f"\n[玩家掷骰: {detail}={total} vs DC{dc} — {verdict}]"
            else:
                dice_text = f"\n[玩家掷骰: {detail} = {total}]"

        user_message = {"role": "user", "content": action + dice_text, "timestamp": datetime.now().isoformat()}
        messages.append(user_message)

        ai_response = ai_service.chat(messages)

        # --- DICE AUTO-LOOP ---
        max_loops = 3
        loop_count = 0
        all_responses = [ai_response]
        dice_results_data = []

        while loop_count < max_loops:
            dice_check = context_manager.parse_dice_request(ai_response)
            if not dice_check:
                break
            loop_count += 1
            roll_result = parse_dice(dice_check["expression"])
            dice_msg, dice_color = context_manager.build_dice_result_message(dice_check, roll_result)
            dice_results_data.append({"msg": dice_msg, "color": dice_color, "check": dice_check, "roll": roll_result})

            clean_response = context_manager.strip_markers(ai_response)
            all_responses[-1] = clean_response

            followup = f"[系统·自动检定] 检定{dice_check['expression']}结果为: {roll_result['formula']}={roll_result['total']} {'vs DC'+str(dice_check.get('difficulty',15))}。请据此结果继续叙事。"
            messages.append({"role": "system", "content": dice_msg.replace('\n',' '), "timestamp": datetime.now().isoformat()})
            messages.append({"role": "user", "content": followup, "timestamp": datetime.now().isoformat()})

            ai_response = ai_service.chat(messages)
            all_responses.append(ai_response)

        # --- STAT CHANGES ---
        clean_final = context_manager.strip_markers(all_responses[-1])
        all_responses[-1] = clean_final
        for i in range(len(all_responses)):
            all_responses[i] = context_manager.strip_markers(all_responses[i])

        final_display = "".join(all_responses)

        stat_changes = context_manager.parse_stat_changes(final_display)
        self._apply_stat_changes(character, stat_changes, session)

        final_display = self._strip_stat_markers(final_display)

        choices = context_manager.parse_choices(final_display)
        display_text = context_manager.strip_choice_block(final_display)
        display_text = context_manager.strip_markers(display_text)
        display_text = self._strip_stat_markers(display_text)

        dm_message = {"role": "assistant", "content": display_text, "timestamp": datetime.now().isoformat()}
        messages.append(dm_message)

        history = session.get("conversation_history", [])
        history.append(user_message)
        for dr in dice_results_data:
            history.append({"role": "dice", "content": dr["msg"], "color": dr["color"], "timestamp": datetime.now().isoformat()})
        history.append(dm_message)
        session["conversation_history"] = history

        session["conversation_context"] = {
            "message_count": len(history),
            "token_count_estimate": sum(len(m.get("content", "")) for m in history) // 3,
            "last_compression_at": datetime.now().isoformat() if len(history) > 60 else ""
        }

        self._update_game_state(session, action, final_display)
        self._update_character_status(character, session)

        session["updated_at"] = datetime.now().isoformat()
        character["updated_at"] = datetime.now().isoformat()

        return {
            "dm_response": display_text,
            "session": session,
            "character": character,
            "stat_changes": stat_changes,
            "choices": choices
        }

    def _resolve_macros(self, action: str) -> str:
        def repl(m):
            expr = m.group(1).strip()
            try:
                r = parse_dice(expr)
                return f"{r['detail']}={r['total']}"
            except:
                return m.group(0)
        return re.sub(r'\{\{(.+?)\}\}', repl, action)

    def _apply_stat_changes(self, character: dict, changes: list[dict], session: dict):
        wallet = character.get("wallet", {})
        dl = character.get("derived_stats", {})
        inv = character.get("inventory", {})
        backpack = inv.get("backpack", [])
        gs = session.get("game_state", {})
        prog = character.get("progression", {})
        skills_list = character.get("skills", [])
        attr_dict = character.get("attributes", {})
        rels = character.get("relationships", {})
        rel_npcs = rels.get("npcs", [])
        sex_hist = character.get("sexual_history", {})
        css = character.get("current_sexual_status", {})
        level_ups = 0

        for ch in changes:
            t = ch["type"]
            if t == "gold":
                wallet["gold_dragon"] = max(0, (wallet.get("gold_dragon", 0) + ch["value"]))
            elif t == "silver":
                wallet["silver_scale"] = max(0, (wallet.get("silver_scale", 0) + ch["value"]))
            elif t == "copper":
                wallet["copper_claw"] = max(0, (wallet.get("copper_claw", 0) + ch["value"]))
            elif t == "hp":
                cur = dl.get("current_hp", 0)
                dl["current_hp"] = max(0, min(dl.get("max_hp", 100), cur + ch["value"]))
            elif t == "xp":
                prog["experience"] = prog.get("experience", 0) + ch["value"]
                xp_next = prog.get("xp_to_next", 1000)
                while prog["experience"] >= xp_next:
                    prog["level"] = prog.get("level", 1) + 1
                    prog["experience"] -= xp_next
                    prog["xp_to_next"] = int(xp_next * 1.5)
                    level_ups += 1
            elif t == "gain_item":
                backpack.append({"name": ch["name"], "type": "item", "qty": 1})
            elif t == "lose_item":
                for i, item in enumerate(backpack):
                    if item.get("name", "").strip() == ch["name"].strip():
                        if item.get("qty", 1) > 1: item["qty"] -= 1
                        else: backpack.pop(i)
                        break
            elif t == "quest":
                quests = gs.get("active_quests", [])
                for q in quests:
                    if q.get("title", "").strip() == ch["name"].strip():
                        if ch.get("status") in ("完成", "completed"):
                            quests.remove(q)
                            gs.setdefault("completed_quests", []).append(q)
                        else:
                            q["status"] = ch.get("status", "进行中")
                        break
            elif t == "gain_skill":
                skills_list.append({
                    "name": ch.get("name", "新技能"),
                    "level": ch.get("level", 1),
                    "attribute": ch.get("attribute", ""),
                    "category": ch.get("category", "general")
                })
            elif t == "skill_up":
                for s in skills_list:
                    if s.get("name", "").strip() == ch.get("name", "").strip():
                        s["level"] = min(10, (s.get("level", 1) + 1))
                        break
            elif t == "attr_point":
                prog["pending_attr_points"] = prog.get("pending_attr_points", 0) + ch.get("value", 1)
            elif t == "sex_encounter":
                sex_hist["total_encounters"] = sex_hist.get("total_encounters", 0) + 1
                partner_name = ch.get("partner", "某人")
                new_partner = True
                for n in rel_npcs:
                    if n.get("name", "") == partner_name:
                        n["attraction"] = min(100, n.get("attraction", 0) + 5)
                        n["sexual_tension"] = max(0, n.get("sexual_tension", 0) - 20)
                        if n.get("romance_flags"):
                            n["romance_flags"]["progress"] = min(100, n["romance_flags"].get("progress", 0) + 10)
                        new_partner = False
                        break
                if new_partner:
                    sex_hist["total_partners"] = sex_hist.get("total_partners", 0) + 1
                encounter_log = sex_hist.get("encounter_log", [])
                encounter_log.append({
                    "date": datetime.now().isoformat()[:10],
                    "partner": partner_name,
                    "location": gs.get("current_location", ""),
                    "player_orgasms": ch.get("orgasms", 0),
                    "activities": ch.get("activities", []),
                    "notes": ch.get("notes", "")
                })
                sex_hist["encounter_log"] = encounter_log
                css["current_arousal"] = max(0, css.get("current_arousal", 50) - 80)
                css["last_orgasm"] = datetime.now().isoformat()
            elif t == "arousal":
                css["current_arousal"] = max(0, min(100, css.get("current_arousal", 0) + ch.get("value", 0)))
            elif t == "hp_max":
                dl["max_hp"] = max(1, dl.get("max_hp", 20) + ch.get("value", 0))
                dl["current_hp"] = min(dl.get("current_hp", 0) + ch.get("value", 0), dl["max_hp"])

        character["wallet"] = wallet
        character["derived_stats"] = dl
        character["inventory"] = inv
        character["progression"] = prog
        character["skills"] = skills_list
        character["attributes"] = attr_dict
        character["relationships"] = rels
        character["sexual_history"] = sex_hist
        character["current_sexual_status"] = css
        session["game_state"] = gs
        if level_ups > 0:
            changes.append({"type": "level_up", "level": prog.get("level", 1)})

    def _strip_stat_markers(self, text: str) -> str:
        markers = [r'\[金币:\+?-?\d+\]', r'\[银鳞:\+?-?\d+\]', r'\[铜爪:\+?-?\d+\]',
                    r'\[生命:\+?-?\d+\]', r'\[生命上限:\+?-?\d+\]', r'\[经验:\+?\d+\]',
                    r'\[获得物品:[^\]]+\]', r'\[失去物品:[^\]]+\]',
                    r'\[获得技能:[^\]]+\]', r'\[技能提升:[^\]]+\]', r'\[属性点:\+?\d+\]',
                    r'\[性爱:[^\]]+\]', r'\[欲望:\+?-?\d+\]', r'\[任务更新:[^\]]+\]', r'\[升级\]']
        for pattern in markers:
            text = re.sub(pattern, '', text)
        return re.sub(r'\n{3,}', '\n\n', text).strip()

    def _update_game_state(self, session: dict, action: str, response: str):
        state = session.get("game_state", {})
        combined = (action + " " + response).lower()
        if "天亮" in combined or "早晨" in combined or "黎明" in combined:
            state["current_time"] = state.get("current_time", "").replace("黄昏", "清晨").replace("夜晚", "清晨").replace("午后", "清晨")
        elif "天黑" in combined or "夜晚" in combined or "入夜" in combined:
            state["current_time"] = state.get("current_time", "").replace("清晨", "夜晚").replace("午后", "夜晚").replace("黄昏", "夜晚")
        session["game_state"] = state

    def _update_character_status(self, character: dict, session: dict):
        css = character.get("current_sexual_status", {})
        arousal = css.get("current_arousal", 0)
        arousal = max(0, arousal - 2)
        css["current_arousal"] = arousal
        if arousal < 20: css["arousal_state"] = "normal"
        elif arousal < 40: css["arousal_state"] = "mild"
        elif arousal < 60: css["arousal_state"] = "moderate"
        elif arousal < 80: css["arousal_state"] = "high"
        else: css["arousal_state"] = "desperate"
        character["current_sexual_status"] = css

    def new_session(self, world_id: str, character_id: str) -> dict:
        session_id = generate_id("sess_")
        now = datetime.now().isoformat()
        return {
            "id": session_id, "character_id": character_id, "world_id": world_id,
            "created_at": now, "updated_at": now, "status": "active",
            "play_time_hours": 0.0, "save_slot": 1,
            "game_state": {
                "current_location": "冒险的起点", "current_location_desc": "",
                "current_time": "清晨·第一天·冒险之始", "chapter": 1,
                "chapter_title": "旅途的起点", "weather": "晴朗", "moon_phase": "新月",
                "active_quests": [], "completed_quests": [],
                "world_state_flags": {}, "player_choices_matter": [],
                "knowledge_discovered": [], "economy_state": {},
                "intro_shown": False
            },
            "npc_states": {},
            "conversation_context": {
                "system_prompt_version": 2, "dm_style": "immersive",
                "narrative_tone": "gritty_with_hope",
                "compressed_history_summary": "", "message_count": 0,
                "token_count_estimate": 0, "last_compression_at": "", "key_recap_points": []
            },
            "conversation_history": []
        }


game_engine = GameEngine()

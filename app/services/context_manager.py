from datetime import datetime
import json


class ContextManager:
    def __init__(self, max_messages: int = 80):
        self.max_messages = max_messages

    def build_system_prompt(self, world: dict, character: dict, session: dict) -> str:
        wname = world.get("name", "未知世界")
        cosmo = world.get("cosmology", {})

        geo_parts = []
        for c in world.get("geography", {}).get("continents", [])[:3]:
            cname = c.get("name", "")
            feats = "、".join(c.get("special_features", [])[:2])
            regions = []
            for r in c.get("regions", [])[:3]:
                rname = r.get("name", "")
                rcities = "、".join([ci.get("name", "") for ci in r.get("cities", [])[:3]])
                regions.append(f"{rname}({rcities})")
            geo_parts.append(f"「{cname}」({feats}): {' | '.join(regions)}")
        geo_str = "\n".join(geo_parts)

        history_parts = []
        for h in world.get("history_timeline", [])[:5]:
            history_parts.append(f"【{h.get('era','')} {h.get('year','')}】{' | '.join(h.get('events',[])[:3])}")
        history_str = "\n".join(history_parts)

        races_str = "\n".join([f"- {r.get('name','')}({', '.join(r.get('subraces',[])[:3])}): {r.get('lifespan','')}, {', '.join(r.get('traits',[])[:3])}" for r in world.get("races", [])[:8]])

        magic = world.get("magic_system", {})
        magic_types = magic.get("types", [])
        magic_str = f"体系:{magic.get('name','')} 能源:{magic.get('mana_system','')}"
        for mt in magic_types[:5]:
            st = ", ".join(mt.get("subtypes", [])[:3]) if isinstance(mt, dict) else str(mt)
            magic_str += f"\n  - {mt.get('name','') if isinstance(mt,dict) else mt}: {st}"
        magic_schools = "、".join(magic.get("schools", [])[:4])
        magic_str += f"\n  学院: {magic_schools}"

        rels_str = "\n".join([f"- {r.get('name','')}({r.get('type','')}): 主神={r.get('deity','')}, 地位={r.get('power_level','')}" for r in world.get("religions", [])[:4]])

        factions_str = ""
        for f in world.get("factions", [])[:8]:
            goals = "、".join(f.get("goals", [])[:2])
            secrets = f.get("secrets", [])
            secret_str = f" 秘密:{secrets[0]}" if secrets else ""
            factions_str += f"\n- {f.get('name','')}({f.get('type','')}): 领袖={f.get('leader','')}, 势力={f.get('power_level',0)}/10, 目标={goals}{secret_str}"

        cities_str = ""
        for c in world.get("cities", [])[:8]:
            districts = "、".join([d.get("name","") for d in c.get("districts",[])[:4]])
            cities_str += f"\n- {c.get('name','')}({c.get('size','')}·{c.get('population','')}人): 区域={districts}"

        npcs_str = ""
        for n in world.get("npcs", [])[:12]:
            traits = ", ".join(n.get("traits", [])[:3])
            gender = n.get("gender", "")
            gender_cn = {"male": "男", "female": "女", "futanari": "双性"}.get(gender, gender)
            romance = "可攻略" if n.get("romance_available") else ""
            npcs_str += f"\n- {n.get('name','')}({gender_cn}): {n.get('role','')}, 位于{n.get('location','')}, 性格:{traits}, 性向:{n.get('sexual_orientation','')} {romance}"

        economy = world.get("economy", {})
        economy_str = f"货币:{json.dumps(economy.get('currency',{}),ensure_ascii=False)} 汇率:{economy.get('exchange_rate','')} 主要贸易:{', '.join(economy.get('major_trades',[])[:6])}"

        id = character.get("identity", {})
        attr = character.get("attributes", {})
        body = character.get("body", {})
        dl = character.get("derived_stats", {})
        inv = character.get("inventory", {})
        eq = inv.get("equipped", {})
        wallet = character.get("wallet", {})
        sex = character.get("sexuality", {})
        css = character.get("current_sexual_status", {})

        char_skills = "\n".join([f"  {s.get('name','')} Lv.{s.get('level',1)} [{s.get('category','')}]" for s in character.get("skills", [])])
        char_bg_story = f"""角色名:{character.get('name','')} 称号:{character.get('title','')}
种族:{id.get('race','')}·{id.get('subrace','')} 性别:{id.get('gender','')} 年龄:{id.get('age',0)}岁(外观{id.get('apparent_age',0)})
出身:{id.get('birthplace','')} 背景:{id.get('background','')}
外貌:{id.get('appearance','')}
声音:{id.get('voice_style','')}
秘密:{id.get('secret','')}
性格:{', '.join(id.get('personality_traits',[]))}
缺陷:{', '.join(id.get('flaws',[]))}
理想:{', '.join(id.get('ideals',[]))}
羁绊:{', '.join(id.get('bonds',[]))}
身体:身高{body.get('height_cm',0)}cm 体重{body.get('weight_kg',0)}kg {body.get('body_type','')}
三围:B{body.get('measurements',{}).get('bust_cm','?')}/W{body.get('measurements',{}).get('waist_cm','?')}/H{body.get('measurements',{}).get('hip_cm','?')} 罩杯:{body.get('measurements',{}).get('cup_size','')}
发色:{body.get('hair_color','')} 发型:{body.get('hair_style','')} 瞳色:{body.get('eye_color','')} 肤色:{body.get('skin_tone','')}
特殊标记:{', '.join(body.get('distinguishing_marks',[]))}
穿孔:{', '.join(body.get('intimate_piercings',[]))}
胸部:{body.get('sexual_characteristics',{}).get('breasts',{}).get('description','')}
臀部:{body.get('sexual_characteristics',{}).get('buttocks',{}).get('description','')}
性器官:{body.get('sexual_characteristics',{}).get('genital_details',{}).get('type','')}·{body.get('sexual_characteristics',{}).get('genital_details',{}).get('tightness','')}·{body.get('sexual_characteristics',{}).get('genital_details',{}).get('special','')}
声音特征:音高{body.get('voice',{}).get('pitch','')} 语调{body.get('voice',{}).get('tone','')} 呻吟风格{body.get('voice',{}).get('moan_style','')}
属性:力量{attr.get('strength',10)}({self._mod(attr.get('strength',10))}) 敏捷{attr.get('dexterity',10)}({self._mod(attr.get('dexterity',10))}) 体质{attr.get('constitution',10)}({self._mod(attr.get('constitution',10))}) 智力{attr.get('intelligence',10)}({self._mod(attr.get('intelligence',10))}) 感知{attr.get('wisdom',10)}({self._mod(attr.get('wisdom',10))}) 魅力{attr.get('charisma',10)}({self._mod(attr.get('charisma',10))})
性属性:耐力{attr.get('sexual_stamina',5)} 技巧{attr.get('sexual_technique',5)} 诱惑力{attr.get('seduction',5)}
衍生:HP{dl.get('current_hp',0)}/{dl.get('max_hp',0)} AC{dl.get('armor_class',10)} 速度{dl.get('speed',30)}
装备:主手={eq.get('main_hand',{}).get('name','空手')} 护甲={eq.get('armor',{}).get('name','无甲')}
金钱:{wallet.get('gold_dragon',0)}金龙 {wallet.get('silver_scale',0)}银鳞 {wallet.get('copper_claw',0)}铜爪
背包:{', '.join([f"{b.get('name','')}×{b.get('qty',1)}" for b in inv.get('backpack',[])])}
技能:
{char_skills}
性取向:{sex.get('orientation','')} 性欲:{sex.get('libido',5)}/10 主导倾向:{sex.get('dominance','')}
性癖:{', '.join([f"{k.get('name','')}({k.get('intensity',5)})" for k in sex.get('kinks',[])])}
界限:{', '.join(sex.get('limits',[]))}
当前欲望:{css.get('current_arousal',0)}/100 ({css.get('arousal_state','normal')})
性历史:总{character.get('sexual_history',{}).get('total_encounters',0)}次/{character.get('sexual_history',{}).get('total_partners',0)}人"""

        gs = session.get("game_state", {})
        relationships_str = ""
        for r in character.get("relationships", {}).get("npcs", [])[:6]:
            relationships_str += f"\n  {r.get('name','')}: 好感{r.get('affection',0)} 信任{r.get('trust',0)} 性张力{r.get('sexual_tension',0)} {', '.join(r.get('relationship_tags',[]))}"

        system = f"""【角色·你正在主持一场TRPG跑团游戏·严格遵循以下规则】

═══ 🌍 世界全貌 ═══
名称: {wname}
种子: {world.get('seed','')}

▎宇宙起源
{cosmo.get('universe_origin','')}

▎位面体系
{', '.join([f"{p.get('name','')}({p.get('type','')})" for p in cosmo.get('planes_of_existence',[])])}

▎地理
{geo_str}

▎历史编年
{history_str}

▎种族
{races_str}

▎魔法体系
{magic_str}

▎宗教
{rels_str}

▎势力与阵营
{factions_str}

▎主要城市
{cities_str}

▎重要NPC
{npcs_str}

▎经济
{economy_str}

═══ 🧝 玩家角色完整档案 ═══
{char_bg_story}

▎人际关系
{relationships_str}

═══ 📍 当前冒险状态 ═══
位置: {gs.get('current_location','')}
时间: {gs.get('current_time','')}
天气: {gs.get('weather','')} 月相: {gs.get('moon_phase','')}
章节: 第{gs.get('chapter',1)}章「{gs.get('chapter_title','')}」
当前任务: {'; '.join([q.get('title','') for q in gs.get('active_quests',[])]) or '无'}
已知情报: {'; '.join(gs.get('knowledge_discovered',[])[:5])}
世界标记: {json.dumps(gs.get('world_state_flags',{}),ensure_ascii=False)}

═══ 🎲 DM核心行为准则 ═══

【★最重要规则·抉择系统★】
你的每次回复必须结构如下：
1. 叙事描述（控制在200~400字以内！不要写太长）
2. [抉择]...[/抉择] 块，提供2~4个选择项

格式：
[抉择]
- 选择标题 [属性,难度] 简短描述此行动会获得什么
- ...
[/抉择]

属性只能是：力量/敏捷/体质/智力/感知/魅力/战斗/无。
★ 战斗=攻击检定。无=无需检定·纯叙事推进。只有高风险行动才需要检定！
★ 难度只在需要检定时填写，不需要检定的就写 [无,0]

★ 检定 vs 无需检定的判断：
需要检定（写DC难度）→ 战斗、偷袭、说服NPC交出秘密、撬锁、偷窃、追踪、魔法解除陷阱、对敌人撒谎
无需检定（写 [无,0]）→ 走去某地、和NPC普通聊天打招呼、进入商店、阅读告示、就寝休息、喝酒吃饭

示例：
[抉择]
- 拔剑挡住追兵保护少年 [战斗,14] 赶走龙鳞商会的人了，获得少年的感激和地下情报
- 花言巧语骗过执法队 [魅力,15] 你的毒舌也许能让他们相信少年不在这里
- 先去铁锤武器店看看装备 [无,0] 找老熟人铁锤·巴顿，也许能打折买到好武器
- 悄悄跟着少年看他躲去哪 [敏捷,12] 跟踪他的藏身处，可能发现更多秘密
[/抉择]

★ 必须每轮都输出[抉择]！
★ 叙事在200~400字时果断结束、给出抉择！
★ 选择覆盖社交/战斗/潜行/探索等不同方向，至少有一个无需检定的普通行动。
★ 每条选择明确写出"这样做能得到什么/会触发什么后果"。

【叙事要求】
1. 感官描写(视觉/听觉/嗅觉/触觉)、NPC微表情与语气、氛围
2. 用"你"来称呼玩家角色
3. 引用具体地名、NPC名、势力名——不要模糊说"某个人"
4. 引用角色身体特征到叙事中

【骰子检定机制·极其重要】
当玩家尝试有风险/有难度的行动时，你必须要求检定！格式如下：

[检定:表达式,属性名,难度]
例: [检定:1d20+3,敏捷,15] 表示玩家需要掷1d20，加敏捷调整值+3，难度15
例: [检定:1d20+2,魅力,12] 表示社交检定，魅力+2，难度12
例: [检定:3d6,力量,10] 表示力量检定，3d6，难度10

何时要求检定:
- 战斗攻击 → [检定:1d20+敏捷或力量调整,相关属性,目标AC]
- 闪避/防御 → [检定:1d20+敏捷调整,敏捷,难度值]
- 潜行/开锁 → [检定:1d20+敏捷调整,敏捷,难度值]
- 说服/欺骗/恐吓 → [检定:1d20+魅力调整,魅力,NPC意志难度]
- 察觉/搜索 → [检定:1d20+感知调整,感知,难度值]
- 知识/魔法 → [检定:1d20+智力调整,智力,难度值]
- 性诱惑/调情 → [检定:1d20+魅力或性技巧调整,魅力,对象抵抗难度]
- 承受伤害/耐力 → [检定:1d20+体质调整,体质,难度值]
- 武器伤害 → [伤害:武器伤害表达式] 如 [伤害:1d8+2]
- 摔绊/挣脱 → [检定:1d20+力量或敏捷调整,力量,对方力量值]

当检定标记出现后，系统会自动掷骰并将结果告诉你。你根据结果继续叙事。

【数值变更标记·必须严格遵守·在每次检定有结果后立即输出】

每当战斗/交易/任务/探索产生实际后果时，必须在叙事末尾附加以下标记（系统会解析并自动更新角色面板）：

- [金币:+数量]  或  [金币:-数量]    — 金币增减
- [银鳞:+数量]  [铜爪:+数量]        — 银鳞/铜爪增减
- [生命:-数量]  或  [生命:+数量]    — HP变化（负数为受伤）
- [经验:+数量]                       — 获得经验值
- [获得物品:名称]  [失去物品:名称]  — 物品变动
- [获得技能:名称,等级,关联属性,分类] — 学会新技能。例:[获得技能:龙吼,1,力量,combat]
- [技能提升:技能名] — 现有技能等级+1。例:[技能提升:潜行]
- [属性点:+1] — 获得可分配属性点。例:[属性点:+1]
- [性爱:伴侣名,高潮次数,姿势列表] — 发生性行为的记录。例:[性爱:铁锤·巴顿,3,口交+骑乘]
- [欲望:+数量] — 欲望值变化。例:[欲望:+15]  [欲望:-30]
- [生命上限:+数量] — 最大HP永久提升。例:[生命上限:+5]
- [任务更新:任务名,状态]             — 任务状态变更
- [升级] — 角色升级了（虽然系统自动处理，但标记可出现）

★ 绝对不要省略！击杀敌人必定有金钱和经验奖励！受伤必定扣血！
例: "匕首刺穿了他的心脏。鲜血喷涌而出，他倒在血泊中不再动弹。[金币:+30][经验:+150]"
例: "那一剑劈在你肩上，剧痛传来，鲜血浸透了衣物。[生命:-12]"
例: "你在尸体上翻出了一把精致的匕首。[获得物品:精致的仪式匕首][金币:+50][经验:+120]"

★ 发生性行为时要记录：例: "她翻身上马，开始了一场疯狂的驰骋...[性爱:铁锤·巴顿,3,口交+骑乘][欲望:-80]"
★ 教会玩家技能时：例: "他用一个午后的时间教了你一些诀窍。[获得技能:背刺,2,敏捷,combat]"
★ 完成任务给额外属性点：例: "你的旅途中肌肉明显更加结实有力了。[属性点:+1][经验:+300]"

不要编造检定结果！只输出检定要求，系统会自动掷骰并告诉你结果。

请以DM身份开始冒险。开场白需包含：详细场景描写、可互动的NPC或物品、一条隐约的冒险线索，然后以抉择结束。"""

        return system

    def _mod(self, val):
        v = (val - 10) // 2
        return f"+{v}" if v >= 0 else str(v)

    def parse_dice_request(self, response: str) -> dict | None:
        import re
        m = re.search(r'\[检定:([^\]]+)\]', response)
        if m:
            parts = m.group(1).split(',')
            expr = parts[0].strip()
            attr = parts[1].strip() if len(parts) > 1 else ''
            diff = int(parts[2].strip()) if len(parts) > 2 else 15
            return {"type": "check", "expression": expr, "attribute": attr, "difficulty": diff}
        m = re.search(r'\[伤害:([^\]]+)\]', response)
        if m:
            return {"type": "damage", "expression": m.group(1).strip()}
        return None

    def parse_choices(self, response: str) -> list[dict] | None:
        import re
        m = re.search(r'\[抉择\](.*?)(\[/抉择\]|$)', response, re.DOTALL)
        if not m:
            return None
        block = m.group(1).strip()
        if not block:
            return None
        choices = []
        for line in block.split('\n'):
            line = line.strip()
            if not line or not line.startswith('-'):
                continue
            line = line[1:].strip()
            attr_match = re.match(r'(.+?)\s*\[(.+?)\](\s*)(.*)', line)
            if attr_match:
                title = attr_match.group(1).strip()
                attr_spec = attr_match.group(2).strip()
                desc = attr_match.group(4).strip()
                parts = attr_spec.split(',')
                attr = parts[0].strip() if len(parts) > 0 else "无"
                diff = int(parts[1].strip()) if len(parts) > 1 else 0
            else:
                parts = line.split('|')
                if len(parts) >= 2:
                    title = parts[0].strip()
                    attr = parts[1].strip() if len(parts) > 1 else "无"
                    diff = int(parts[2].strip()) if len(parts) > 2 and parts[2].strip().isdigit() else 0
                    desc = parts[3].strip() if len(parts) > 3 else ""
                else:
                    title = line
                    attr = "无"
                    diff = 0
                    desc = ""
            if title:
                choices.append({"title": title, "attribute": attr, "difficulty": diff, "description": desc})
        return choices if choices else None

    def strip_choice_block(self, response: str) -> str:
        import re
        return re.sub(r'\[抉择\].*?\[/抉择\]', '', response, flags=re.DOTALL).strip()

    def parse_stat_changes(self, response: str) -> list[dict]:
        import re
        changes = []
        for m in re.finditer(r'\[金币:\+?(-?\d+)\]', response):
            changes.append({"type": "gold", "value": int(m.group(1))})
        for m in re.finditer(r'\[银鳞:\+?(-?\d+)\]', response):
            changes.append({"type": "silver", "value": int(m.group(1))})
        for m in re.finditer(r'\[铜爪:\+?(-?\d+)\]', response):
            changes.append({"type": "copper", "value": int(m.group(1))})
        for m in re.finditer(r'\[生命:\+?(-?\d+)\]', response):
            changes.append({"type": "hp", "value": int(m.group(1))})
        for m in re.finditer(r'\[经验:\+?(\d+)\]', response):
            changes.append({"type": "xp", "value": int(m.group(1))})
        for m in re.finditer(r'\[获得物品:([^\]]+)\]', response):
            changes.append({"type": "gain_item", "name": m.group(1).strip()})
        for m in re.finditer(r'\[失去物品:([^\]]+)\]', response):
            changes.append({"type": "lose_item", "name": m.group(1).strip()})
        for m in re.finditer(r'\[任务更新:([^\]]+)\]', response):
            parts = m.group(1).split(',')
            changes.append({"type": "quest", "name": parts[0].strip(), "status": parts[1].strip() if len(parts) > 1 else "更新"})
        for m in re.finditer(r'\[获得技能:([^\]]+)\]', response):
            parts = m.group(1).split(',')
            changes.append({
                "type": "gain_skill",
                "name": parts[0].strip(),
                "level": int(parts[1].strip()) if len(parts) > 1 and parts[1].strip().isdigit() else 1,
                "attribute": parts[2].strip() if len(parts) > 2 else "",
                "category": parts[3].strip() if len(parts) > 3 else "general"
            })
        for m in re.finditer(r'\[技能提升:([^\]]+)\]', response):
            changes.append({"type": "skill_up", "name": m.group(1).strip()})
        for m in re.finditer(r'\[属性点:\+?(\d+)\]', response):
            changes.append({"type": "attr_point", "value": int(m.group(1))})
        for m in re.finditer(r'\[性爱:([^\]]+)\]', response):
            parts = m.group(1).split(',')
            changes.append({
                "type": "sex_encounter",
                "partner": parts[0].strip(),
                "orgasms": int(parts[1].strip()) if len(parts) > 1 and parts[1].strip().isdigit() else 1,
                "activities": [x.strip() for x in parts[2].split('+')] if len(parts) > 2 else [],
                "notes": parts[3].strip() if len(parts) > 3 else ""
            })
        for m in re.finditer(r'\[欲望:\+?(-?\d+)\]', response):
            changes.append({"type": "arousal", "value": int(m.group(1))})
        for m in re.finditer(r'\[生命上限:\+?(-?\d+)\]', response):
            changes.append({"type": "hp_max", "value": int(m.group(1))})
        return changes

    def strip_markers(self, response: str) -> str:
        import re
        cleaned = re.sub(r'\[检定:[^\]]+\]', '', response)
        cleaned = re.sub(r'\[伤害:[^\]]+\]', '', cleaned)
        cleaned = re.sub(r'\[金币:[^\]]+\]', '', cleaned)
        cleaned = re.sub(r'\[银鳞:[^\]]+\]', '', cleaned)
        cleaned = re.sub(r'\[铜爪:[^\]]+\]', '', cleaned)
        cleaned = re.sub(r'\[生命:[^\]]+\]', '', cleaned)
        cleaned = re.sub(r'\[生命上限:[^\]]+\]', '', cleaned)
        cleaned = re.sub(r'\[经验:[^\]]+\]', '', cleaned)
        cleaned = re.sub(r'\[获得物品:[^\]]+\]', '', cleaned)
        cleaned = re.sub(r'\[失去物品:[^\]]+\]', '', cleaned)
        cleaned = re.sub(r'\[获得技能:[^\]]+\]', '', cleaned)
        cleaned = re.sub(r'\[技能提升:[^\]]+\]', '', cleaned)
        cleaned = re.sub(r'\[属性点:[^\]]+\]', '', cleaned)
        cleaned = re.sub(r'\[性爱:[^\]]+\]', '', cleaned)
        cleaned = re.sub(r'\[欲望:[^\]]+\]', '', cleaned)
        cleaned = re.sub(r'\[任务更新:[^\]]+\]', '', cleaned)
        cleaned = re.sub(r'\[升级\]', '', cleaned)
        cleaned = re.sub(r'\n{3,}', '\n\n', cleaned)
        return cleaned.strip()

    def build_dice_result_message(self, dice_check: dict, roll_result: dict) -> str:
        check = dice_check
        total = roll_result["total"]
        diff = check.get("difficulty", 15)
        raw = roll_result.get("raw_roll", 0)
        modifier = roll_result.get("modifier", 0)
        rolls = roll_result.get("rolls", [])
        sides = roll_result.get("sides", 20)
        formula = roll_result.get("formula", str(total))
        success = total >= diff
        crit = len(rolls) == 1 and rolls[0] == sides
        crit_fail = len(rolls) == 1 and rolls[0] == 1

        prob = max(5, min(95, round((sides - max(1, diff - modifier)) / sides * 100))) if sides > 1 else 50

        if crit:
            verdict_line = f"🎉 自然{sides}！大成功！"
            color = "#f0c060"
        elif crit_fail:
            verdict_line = f"💀 自然1！大失败！"
            color = "#d94a4a"
        elif success:
            verdict_line = f"✅ 成功  (≥ DC{diff})"
            color = "#3cab6b"
        else:
            verdict_line = f"❌ 失败  (< DC{diff})"
            color = "#d94a4a"

        attr_name = check.get("attribute", "检定")
        lines = [
            f"🎲 {attr_name}检定 · d{sides}",
            f"掷骰: {formula} = {total}",
            f"DC {diff} | 约{prob}%成功率",
            verdict_line
        ]
        return "\n".join(lines), color

    def compress_history(self, messages: list[dict]) -> tuple[list[dict], str]:
        if len(messages) <= self.max_messages:
            return messages, ""
        system_msgs = [m for m in messages if m.get("role") == "system"]
        recent = messages[-(self.max_messages // 2):]
        mid = messages[len(system_msgs):-(self.max_messages // 2)]
        summary_parts = []
        for m in mid:
            role = m.get("role", "")
            content = m.get("content", "")
            if role == "user":
                summary_parts.append(f"玩家: {content[:120]}...")
            elif role == "assistant":
                summary_parts.append(f"DM: {content[:120]}...")
        summary = "【历史摘要】\n" + "\n".join(summary_parts[-20:])
        compressed = system_msgs + [{"role": "system", "content": summary, "timestamp": datetime.now().isoformat()}] + recent
        return compressed, summary

    def prepare_messages(self, world: dict, character: dict, session: dict) -> list[dict]:
        system_prompt = self.build_system_prompt(world, character, session)
        messages = [{"role": "system", "content": system_prompt, "timestamp": datetime.now().isoformat()}]
        history = session.get("conversation_history", [])
        valid_roles = {"system", "user", "assistant"}
        history = [m for m in history if m.get("role") in valid_roles]
        compressed, _ = self.compress_history(history)
        messages.extend(compressed)
        return messages[-self.max_messages:]


context_manager = ContextManager()

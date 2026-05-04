import random
from datetime import datetime
from app.services.seed_service import seed_service
from app.utils.id_generator import generate_id, deterministic_random, deterministic_choice, deterministic_shuffle


class CharacterGenerator:
    def generate(self, params: dict) -> dict:
        seed_word = params.get("seed_word", "")
        if not seed_word:
            import random as rnd
            import string
            seed_word = ''.join(rnd.choices(string.ascii_uppercase + string.digits, k=12))
        seed = seed_word
        world_id = params.get("world_id", "")
        race = params.get("race", "random")
        gender = params.get("gender", "random")
        gen_style = params.get("generation_style", "balanced")

        char_id = generate_id("ch_")
        now = datetime.now().isoformat()

        identity = self._gen_identity(seed, race, gender)
        body = self._gen_body(seed, identity["gender"], identity["race"])
        sexuality = self._gen_sexuality(seed, identity["gender"])
        sexual_history = self._gen_sexual_history(seed, identity["age"])
        current_sexual_status = self._gen_current_sexual_status(seed)
        attributes = self._gen_attributes(seed, gen_style)
        derived = self._gen_derived_stats(attributes)
        skills = self._gen_skills(seed, identity, gen_style, attributes)
        talents = self._gen_talents(seed, identity)
        inventory = self._gen_inventory(seed, identity)
        wallet = self._gen_wallet(seed)
        companions = self._gen_companions(seed, identity)
        progression = self._gen_progression(seed)
        achievements = self._gen_achievements(seed)
        relationships = self._gen_initial_relationships(seed)

        character = {
            "id": char_id, "name": identity["name"], "title": identity["title"],
            "portrait_seed": seed, "created_at": now, "updated_at": now,
            "world_id": world_id,
            "identity": identity, "body": body, "sexuality": sexuality,
            "sexual_history": sexual_history, "current_sexual_status": current_sexual_status,
            "attributes": attributes, "derived_stats": derived,
            "skills": skills, "talents": talents,
            "inventory": inventory, "wallet": wallet,
            "relationships": relationships, "companions": companions,
            "progression": progression, "achievements": achievements,
            "status_effects": [], "conditions": [],
            "generation_params": params
        }
        return character

    def _gen_identity(self, seed, race, gender):
        all_races = ["人类","影族","龙裔","高精灵","矮人","兽人","半身人","魅魔","吸血鬼","狼人","机关人","海族","妖精","不死族","天使"]
        if race == "random":
            race = deterministic_choice(seed, "race", all_races)
        subraces = {
            "人类": ["北境人","平原人","沙漠之子","岛民","帝国人"],
            "影族": ["暗影精灵","月影族","深渊影族"],
            "龙裔": ["火鳞龙裔","冰鳞龙裔","雷鳞龙裔","毒鳞龙裔"],
            "精灵": ["高精灵","木精灵","暗夜精灵","日精灵"],
            "矮人": ["山矮人","火矮人","冰矮人"],
            "兽人": ["灰兽人","血兽人","蓝兽人"],
            "魅魔": ["欢愉魅魔","战斗梦魔","暗影魅魔"],
            "吸血鬼": ["血族贵族","暗夜猎手","血魔法师"],
            "海族": ["人鱼","海妖","深海族"],
        }
        subrace = deterministic_choice(seed, "subrace", subraces.get(race, [race]))

        if gender == "random":
            gender = deterministic_choice(seed, "gender", ["male","female","futanari","none"])
        age_ranges = {"人类":(16,80),"影族":(50,500),"龙裔":(20,200),"精灵":(80,800),"矮人":(40,300),"兽人":(15,60),"半身人":(20,150),"魅魔":(100,2000),"吸血鬼":(50,5000),"狼人":(18,120),"机关人":(0,500),"海族":(15,200),"妖精":(30,500),"不死族":(50,5000),"天使":(100,10000)}
        age = deterministic_random(seed, "age", *age_ranges.get(race, (16,80)))
        apparent_age = min(age, deterministic_random(seed, "app_age", 18, 35))

        background = deterministic_choice(seed, "bg", seed_service.get_table("backgrounds"))
        traits = deterministic_shuffle(seed, "traits", seed_service.get_table("personality_traits"))
        trait_count = deterministic_random(seed, "tc", 3, 6)
        flaws = deterministic_shuffle(seed, "flaws", seed_service.get_table("flaws"))
        flaw_count = deterministic_random(seed, "fc", 1, 3)
        ideals = deterministic_shuffle(seed, "ideals", seed_service.get_table("ideals"))
        bonds = deterministic_shuffle(seed, "bonds", seed_service.get_table("bonds"))
        secrets = deterministic_shuffle(seed, "secrets", seed_service.get_table("secrets"))
        secret_count = deterministic_random(seed, "sc", 0, 2)

        birthplace = deterministic_choice(seed, "bplace", seed_service.get_table("city_names"))
        appearance_desc = self._build_appearance_desc(seed, gender, race)
        voice = deterministic_choice(seed, "voice", seed_service.get_table("voice_styles"))

        all_names = ["艾莉丝·暗影行者","索林·铁拳","泽尔·暗刃","艾丝琳·霜语","金鳞·马尔科","梵恩·影织","雷牙·风暴","月影·幽步","铁壁·哈根","玫瑰·血吻","白牙·追风","霜翼·冰歌","幽月·暗织","狂龙·赤焰","深海·珍珠吟"]
        name = deterministic_choice(seed, "name", all_names)
        title = deterministic_choice(seed, "title", [f"{deterministic_choice(seed, 'tp', ['月下魅影','暗夜行者','碎星者','影舞者','龙之子','血玫瑰','冰与火'])}", ""])

        return {
            "race": race, "subrace": subrace, "gender": gender,
            "age": age, "apparent_age": apparent_age,
            "birthplace": birthplace, "background": background,
            "personality_traits": traits[:trait_count],
            "flaws": flaws[:flaw_count],
            "ideals": ideals[:2], "bonds": bonds[:2],
            "appearance": appearance_desc, "voice_style": voice,
            "secret": secrets[0] if secret_count >= 1 and secrets else "",
            "title": title,
            "name": name
        }

    def _build_appearance_desc(self, seed, gender, race):
        hair = deterministic_choice(seed, "hair", seed_service.get_table("hair_colors"))
        eyes = deterministic_choice(seed, "eyes", seed_service.get_table("eye_colors"))
        skin = deterministic_choice(seed, "skin", seed_service.get_table("skin_tones"))
        body_type = deterministic_choice(seed, "btype", seed_service.get_table("body_types"))
        return f"{hair}长发，{eyes}眼眸，{skin}肌肤，{body_type}身形"

    def _gen_body(self, seed, gender, race):
        descs = seed_service.get_table("body_descriptors")
        height_base = {"male":175,"female":165,"futanari":170,"none":170}
        weight_base = {"male":70,"female":55,"futanari":60,"none":60}
        h = height_base.get(gender, 170) + deterministic_random(seed, "hdelta", -15, 20)
        w = weight_base.get(gender, 60) + deterministic_random(seed, "wdelta", -10, 25)

        bust = deterministic_random(seed, "bust", 75, 110) if gender in ("female","futanari") else 0
        waist = deterministic_random(seed, "waist", 50, 80)
        hip = deterministic_random(seed, "hip", 78, 110)
        cup_sizes = ["A","B","C","D","E","F"]
        cup = deterministic_choice(seed, "cup", cup_sizes) if gender in ("female","futanari") else ""

        body_type = deterministic_choice(seed, "bt", seed_service.get_table("body_types"))
        breast_shape = deterministic_choice(seed, "bs", descs.get("breast_shapes",["自然"]))
        butt_shape = deterministic_choice(seed, "buts", descs.get("buttock_shapes",["自然"]))
        waist_desc = deterministic_choice(seed, "waistd", descs.get("waist_descriptions",["匀称"]))
        genital_type = deterministic_choice(seed, "gt", descs.get("genital_types",["natural_female"]))

        marks = deterministic_shuffle(seed, "marks", ["左颊刀疤","右臂烧伤","背脊鞭痕","颈部咬痕","胸口星形胎记","左眼下方泪痣","腰侧剑伤","手腕烙印"])
        mark_count = deterministic_random(seed, "mc", 0, 3)
        piercing_count = deterministic_random(seed, "pc", 0, 3)
        piercings = deterministic_shuffle(seed, "pierc", ["左乳头银环","右乳头金环","肚脐宝石钉","阴蒂环","舌钉","鼻环","耳骨环","乳链"])
        tattoo_count = deterministic_random(seed, "tatc", 0, 3)
        tattoo_designs = seed_service.get_table("tattoo_designs")
        tattoos = []
        for i in range(tattoo_count):
            tattoos.append({
                "location": deterministic_choice(seed, f"tatloc_{i}", ["后腰","左大腿内侧","右手臂","锁骨","后背","颈部后方","小腹","左胸","脚踝"]),
                "design": deterministic_choice(seed, f"tatdes_{i}", tattoo_designs),
                "meaning": ""
            })

        voice = {
            "pitch": deterministic_choice(seed, "vpitch", ["低音","中低音","中音","中高音","高音"]),
            "tone": deterministic_choice(seed, "vtone", seed_service.get_table("voice_styles")),
            "moan_style": deterministic_choice(seed, "vmoan", ["压抑的喘息逐渐失控","高亢的媚叫","低沉的呢喃","哭腔呻吟","咬唇忍声","放声淫叫","紊乱的喘息"]),
            "dirty_talk_skill": deterministic_random(seed, "vdt", 1, 10)
        }

        sexual_chars = {
            "breasts": {"size": cup, "shape": breast_shape, "sensitivity": deterministic_random(seed, "brsens", 5, 10)},
            "buttocks": {"shape": butt_shape, "firmness": deterministic_random(seed, "bfirm", 3, 10)},
            "genital_details": {
                "type": genital_type,
                "tightness": deterministic_choice(seed, "tight", ["紧致名器","适中有弹性","宽松多汁","极品蜜壶"]),
                "sensitivity": deterministic_random(seed, "gsens", 5, 10),
                "special": deterministic_choice(seed, "gspec", ["高潮时龙魂共鸣发出紫光","分泌有轻微催情效果的爱液","高潮时短暂控制周围暗影","爱液味道甘甜","天生名器，对伴侣刺激加倍","高潮时身体短暂隐形"])
            }
        }
        if gender in ("male","futanari"):
            sexual_chars["penile_details"] = {
                "length_cm": deterministic_random(seed, "plen", 12, 22),
                "girth": deterministic_choice(seed, "pgirth", ["适中有力","粗壮惊人","修长灵活","巨根"]),
                "special": deterministic_choice(seed, "pspec", ["射精量极大","精液有微弱治疗作用","可自由控制射精时机","高潮时释放催情信息素"]),
            }

        return {
            "height_cm": h, "weight_kg": w,
            "measurements": {"bust_cm": bust, "waist_cm": waist, "hip_cm": hip, "cup_size": cup, "description": f"B{bust if bust else '-'} W{waist} H{hip}"},
            "body_type": body_type, "skin_tone": deterministic_choice(seed, "skin", seed_service.get_table("skin_tones")),
            "hair_color": deterministic_choice(seed, "hair", seed_service.get_table("hair_colors")),
            "hair_style": deterministic_choice(seed, "hstyle", ["及腰直发","及肩短发","高马尾","双马尾","波浪卷","齐耳短发","编发盘发","中分长直"]),
            "eye_color": deterministic_choice(seed, "eye", seed_service.get_table("eye_colors")),
            "distinguishing_marks": marks[:mark_count],
            "intimate_piercings": piercings[:piercing_count],
            "tattoos": tattoos,
            "grooming": {
                "pubic_style": deterministic_choice(seed, "pub", ["自然","精心修剪","全剃光","造型修剪","天然稀疏"]),
                "scent": deterministic_choice(seed, "scent", ["暗夜茉莉","龙血麝香","玫瑰与铁锈","海洋与汗","檀木与香草","信息素的原始味道","机油与薄荷"])
            },
            "voice": voice,
            "sexual_characteristics": sexual_chars
        }

    def _gen_sexuality(self, seed, gender):
        orientations = ["heterosexual","homosexual","bisexual","pansexual","asexual"]
        orientation = deterministic_choice(seed, "orient", orientations)
        libido = deterministic_random(seed, "libido", 3, 10)
        dominance = deterministic_choice(seed, "dom", ["dom","sub","switch","dom_lean","sub_lean"])
        kinks = seed_service.get_table("kinks_pool")
        kink_count = deterministic_random(seed, "kinkc", 3, 8)
        selected_kinks = deterministic_shuffle(seed, "kinks", kinks)[:kink_count]
        kink_list = []
        for k in selected_kinks:
            intensity = deterministic_random(seed, f"kint_{k['name']}", k.get("intensity_range", [3,7])[0], k.get("intensity_range", [3,7])[1])
            kink_list.append({"name": k["name"], "role": deterministic_choice(seed, f"krole_{k['name']}", ["active","passive","switch"]), "intensity": intensity})

        limits = deterministic_shuffle(seed, "limits", ["永久身体伤害","排泄物","切断肢体","怀孕(当前)","呕吐","窒息至昏迷","真实强迫","未成年"])[:deterministic_random(seed, "lc", 2, 5)]
        fetishes = deterministic_shuffle(seed, "fetish", ["颈部","手指","腰窝","足踝","锁骨","声音","气味","后背","手腕","眼神","眼泪"])[:deterministic_random(seed, "fc2", 2, 5)]

        orgasm = {
            "average_per_session": deterministic_random(seed, "oavg", 1, 5),
            "max_recorded": deterministic_random(seed, "omax", 2, 10),
            "refractory_period": deterministic_choice(seed, "oref", ["极短","短","中等","较长","极长"]),
            "squirting": deterministic_random(seed, "osq", 0, 1) == 1,
            "trigger_points": deterministic_shuffle(seed, "otrig", ["颈部吻痕","耳朵吹气","后腰纹身","G点","乳头","大腿内侧","脚踝","手腕内侧"])[:deterministic_random(seed, "otc", 2, 4)],
        }

        return {
            "orientation": orientation,
            "orientation_details": "",
            "libido": libido,
            "dominance": dominance,
            "experience_level": deterministic_choice(seed, "exp", ["生涩","有些经验","有经验","非常老练","大师级","传奇级"]),
            "kinks": kink_list, "limits": limits, "fetishes": fetishes,
            "orgasm_characteristics": orgasm
        }

    def _gen_sexual_history(self, seed, age):
        partner_count = max(0, deterministic_random(seed, "pcnt", 0, min(100, age // 3)))
        encounter_count = max(partner_count, deterministic_random(seed, "ecnt", partner_count, partner_count * 10 + 10))
        virginity = partner_count == 0
        first_age = deterministic_random(seed, "first_age", 14, min(30, age))
        encounter_log = []
        log_count = min(5, deterministic_random(seed, "logc", 0, 5))
        for i in range(log_count):
            encounter_log.append({
                "date": f"过去某日",
                "partner": deterministic_choice(seed, f"ep_{i}", ["酒馆女侍","路过的旅人","同门师兄弟","贵族夫人","佣兵","舞娘","妓女","神秘陌生人"]),
                "location": deterministic_choice(seed, f"eloc_{i}", ["旅馆客房","野外","训练场密室","贵族卧室","马厩","船上","地下密室"]),
                "type": deterministic_choice(seed, f"etype_{i}", ["casual","one_night","training","paid","romantic","rough"]),
                "player_orgasms": deterministic_random(seed, f"eo_{i}", 0, 5),
                "partner_orgasms": deterministic_random(seed, f"epo_{i}", 0, 5),
                "activities": deterministic_shuffle(seed, f"eact_{i}", ["口交","传统性交","后背式","69式","相互手淫"])[:2],
                "mood": deterministic_choice(seed, f"emood_{i}", ["轻松愉快","狂野放纵","羞怯紧张","痛苦与快感交织","浪漫温情","机械发泄"]),
                "notes": ""
            })
        return {
            "total_encounters": encounter_count,
            "total_partners": partner_count,
            "encounter_log": encounter_log,
            "virginity_details": {"is_virgin": virginity, "age": first_age if not virginity else None},
            "longest_dry_spell_days": deterministic_random(seed, "dry", 0, 365)
        }

    def _gen_current_sexual_status(self, seed):
        return {
            "last_orgasm": "",
            "current_arousal": deterministic_random(seed, "arouse", 0, 30),
            "arousal_state": "normal",
            "pregnancy_status": {"pregnant": False},
            "birth_control": deterministic_choice(seed, "bc", ["无","暗影草药","魔法避孕","避孕药水","安全期计算"]),
            "std_status": "clean"
        }

    def _gen_attributes(self, seed, style):
        if style == "combat":
            weights = {"strength":3,"dexterity":2,"constitution":3,"intelligence":1,"wisdom":1,"charisma":1}
        elif style == "social":
            weights = {"strength":1,"dexterity":1,"constitution":1,"intelligence":2,"wisdom":2,"charisma":3}
        elif style == "erotic":
            weights = {"strength":1,"dexterity":2,"constitution":1,"intelligence":2,"wisdom":2,"charisma":3}
        else:
            weights = {"strength":2,"dexterity":2,"constitution":2,"intelligence":2,"wisdom":2,"charisma":2}

        base = {}
        for attr in ["strength","dexterity","constitution","intelligence","wisdom","charisma","luck"]:
            w = weights.get(attr, 2)
            base[attr] = deterministic_random(seed, f"attr_{attr}", 8, 12) + deterministic_random(seed, f"wattr_{attr}", 0, w * 2)
        base["sexual_stamina"] = deterministic_random(seed, "sstam", 3, 10)
        base["sexual_technique"] = deterministic_random(seed, "stech", 2, 8)
        base["seduction"] = deterministic_random(seed, "sed", 2, 8)
        return base

    def _gen_derived_stats(self, attrs):
        con = attrs.get("constitution", 10)
        dex = attrs.get("dexterity", 10)
        max_hp = 10 + (con - 10) * 2 + deterministic_random("derived", "hp", 0, 5)
        return {
            "max_hp": max_hp, "current_hp": max_hp,
            "armor_class": 10 + max(0, (dex - 10) // 2),
            "initiative": max(0, (dex - 10) // 2),
            "speed": 30, "carry_capacity": attrs.get("strength", 10) * 5,
            "sanity": {"current": 100, "max": 100},
            "corruption": {"current": 0, "max": 100},
            "arousal_max": 100,
            "arousal_thresholds": {"mild": 20, "moderate": 40, "high": 60, "desperate": 80, "peak": 100}
        }

    def _gen_skills(self, seed, identity, style, attrs):
        all_skills = [
            {"name":"潜行","attr":"dexterity","cat":"stealth"},
            {"name":"暗杀","attr":"dexterity","cat":"combat"},
            {"name":"近战","attr":"strength","cat":"combat"},
            {"name":"弓箭","attr":"dexterity","cat":"combat"},
            {"name":"开锁","attr":"dexterity","cat":"thievery"},
            {"name":"说服","attr":"charisma","cat":"social"},
            {"name":"恐吓","attr":"charisma","cat":"social"},
            {"name":"龙语魔法","attr":"intelligence","cat":"magic"},
            {"name":"炼金术","attr":"intelligence","cat":"crafting"},
            {"name":"察觉","attr":"wisdom","cat":"perception"},
            {"name":"诱惑/色诱","attr":"charisma","cat":"sexual_social"},
            {"name":"床技·口交","attr":"sexual_technique","cat":"sexual"},
            {"name":"床技·骑乘","attr":"sexual_technique","cat":"sexual"},
            {"name":"床技·被支配","attr":"sexual_technique","cat":"sexual"},
            {"name":"性暗示/调情","attr":"charisma","cat":"sexual_social"},
            {"name":"束缚技巧","attr":"dexterity","cat":"sexual"},
            {"name":"暗影触手魔法(性)","attr":"intelligence","cat":"sexual_magic"},
            {"name":"床技·手交","attr":"sexual_technique","cat":"sexual"},
            {"name":"床技·后庭","attr":"sexual_technique","cat":"sexual"},
        ]
        count = deterministic_random(seed, "sc", 5, 12)
        selected = deterministic_shuffle(seed, "skills", all_skills)[:count]
        skills = []
        for s in selected:
            attr_val = attrs.get(s["attr"], 10)
            level = deterministic_random(seed, f"slvl_{s['name']}", 1, min(5, max(1, (attr_val - 10) // 2 + 2)))
            skills.append({"name": s["name"], "level": level, "attribute": s["attr"], "category": s["cat"]})
        return skills

    def _gen_talents(self, seed, identity):
        all_talents = [
            {"name":"暗影步","desc":"战斗中可瞬移至阴影处","tier":"epic"},
            {"name":"致命一击","desc":"潜行攻击伤害翻倍","tier":"rare"},
            {"name":"魅惑之眼","desc":"社交检定中对目标获得优势","tier":"uncommon"},
            {"name":"龙血狂怒","desc":"生命低于一半时攻击力翻倍","tier":"epic"},
            {"name":"床上妖姬","desc":"性爱中对方高潮检定-5","tier":"rare"},
            {"name":"钢铁意志","desc":"抵抗精神控制+3","tier":"uncommon"},
            {"name":"快感汲取","desc":"高潮时恢复生命值","tier":"epic"},
            {"name":"舌灿莲花","desc":"口交时对方无法行动","tier":"rare"},
        ]
        count = deterministic_random(seed, "tc", 1, 3)
        return deterministic_shuffle(seed, "talents", all_talents)[:count]

    def _gen_inventory(self, seed, identity):
        weapons = ["短剑","匕首","长剑","短弓","手弩","手斧","长矛","法杖"]
        armor = ["皮甲","链甲","板甲","法袍","布衣"]
        equipped = {
            "main_hand": {"name": deterministic_choice(seed, "wep", weapons), "type": "weapon", "damage": f"1d{deterministic_random(seed, 'wd', 3, 8)}+{deterministic_random(seed, 'wm', 0, 3)}"},
            "armor": {"name": deterministic_choice(seed, "arm", armor), "type": "armor", "ac_bonus": deterministic_random(seed, "acb", 1, 5)},
        }
        items = []
        item_count = deterministic_random(seed, "ic", 3, 8)
        item_pool = [
            {"name":"治疗药水","type":"consumable","qty":deterministic_random(seed,"hpq",1,3),"effect":"恢复2d4+2生命"},
            {"name":"开锁工具","type":"tool","qty":1},
            {"name":"催情香水","type":"consumable","qty":1,"effect":"诱惑检定+3"},
            {"name":"春药·暗夜迷情","type":"consumable","qty":deterministic_random(seed,"apq",0,2),"effect":"服用者性欲+30"},
            {"name":"润滑油","type":"consumable","qty":1},
            {"name":"丝绸束缚带","type":"tool","qty":1},
            {"name":"避孕草药","type":"consumable","qty":deterministic_random(seed,"bcq",5,30)},
            {"name":"性感内衣","type":"clothing","qty":1},
            {"name":"假阳具·暗影水晶","type":"toy","qty":deterministic_random(seed,"tq",0,1),"effect":"可注入魔力遥控振动"},
            {"name":"火把","type":"tool","qty":deterministic_random(seed,"fq",1,5)},
            {"name":"干粮","type":"food","qty":deterministic_random(seed,"fq2",3,10)},
            {"name":"绳索(15米)","type":"tool","qty":1},
        ]
        shuffled_items = deterministic_shuffle(seed, "items", item_pool)
        return {"equipped": equipped, "backpack": shuffled_items[:item_count]}

    def _gen_wallet(self, seed):
        return {
            "gold_dragon": deterministic_random(seed, "gold", 5, 100),
            "silver_scale": deterministic_random(seed, "sil", 0, 500),
            "copper_claw": deterministic_random(seed, "cop", 0, 200)
        }

    def _gen_companions(self, seed, identity):
        if deterministic_random(seed, "hascomp", 0, 2) == 0:
            return []
        pets = [
            {"name":"白牙","species":"冰原狼","stats":{"hp":35,"ac":14,"attack":"1d8+3"},"abilities":["追踪","夜视"]},
            {"name":"暗羽","species":"影鸦","stats":{"hp":15,"ac":16,"attack":"1d4"},"abilities":["侦查","传信"]},
            {"name":"银鬃","species":"独角兽","stats":{"hp":45,"ac":12,"attack":"1d10"},"abilities":["骑乘","治愈"]},
            {"name":"小魅","species":"小魅魔","stats":{"hp":20,"ac":14,"attack":"魅惑"},"abilities":["魅惑","精力汲取"]},
        ]
        pet = deterministic_choice(seed, "pet", pets)
        return [{
            "npc_id": generate_id("pet_"),
            "name": pet["name"], "type": "animal_companion", "species": pet["species"],
            "bond_level": deterministic_random(seed, "bond", 1, 5),
            "stats": pet["stats"], "abilities": pet["abilities"]
        }]

    def _gen_progression(self, seed):
        return {
            "level": deterministic_random(seed, "lvl", 1, 5),
            "experience": deterministic_random(seed, "xp", 0, 5000),
            "xp_to_next": 1000,
            "total_play_time_hours": 0,
            "sexual_milestones": []
        }

    def _gen_achievements(self, seed):
        return [{"id": generate_id("ach_"), "name": "初出茅庐", "unlocked_at": datetime.now().isoformat()}]

    def _gen_initial_relationships(self, seed):
        return {"npcs": [], "factions": [], "sexual_reputation": []}


character_generator = CharacterGenerator()

import json
from datetime import datetime
from app.services.seed_service import seed_service
from app.services.ai_service import ai_service
from app.utils.id_generator import generate_id, deterministic_random, deterministic_choice, deterministic_shuffle


class WorldGenerator:
    def generate(self, params: dict) -> dict:
        seed_word = params.get("seed_word", "random")
        if not seed_word or seed_word == "random":
            import random, string
            seed_word = ''.join(random.choices(string.ascii_uppercase + string.digits, k=12))

        genre = params.get("genre", "high_fantasy")
        sub_genre = params.get("sub_genre", "dark_fantasy")
        sliders = params.get("sliders", {})
        toggle_flags = params.get("toggle_flags", {})

        seed = seed_word
        world_id = generate_id("w_")
        now = datetime.now().isoformat()

        world = {
            "id": world_id,
            "seed": seed,
            "name": self._gen_name(seed, genre),
            "created_at": now,
            "updated_at": now,
            "cosmology": self._gen_cosmology(seed, genre, sliders),
            "geography": self._gen_geography(seed, sliders),
            "history_timeline": self._gen_history(seed, genre),
            "cultures": self._gen_cultures(seed, sliders),
            "races": self._gen_races(seed, genre, sliders),
            "magic_system": self._gen_magic(seed, genre, sliders),
            "religions": self._gen_religions(seed, sliders),
            "factions": self._gen_factions(seed, sliders),
            "economy": self._gen_economy(seed),
            "cities": self._gen_cities(seed, sliders),
            "npcs": self._gen_npcs(seed, sliders),
            "world_seed_params": {
                "continent_count": deterministic_random(seed, "cc", max(1, int(sliders.get("world_scale", 5) * 0.5)), max(2, int(sliders.get("world_scale", 5) * 0.9))),
                "magic_density": self._level_name(sliders.get("magic_density", 5)),
                "technology_level": self._tech_name(sliders.get("technology_level", 5)),
                "conflict_level": self._level_name(sliders.get("conflict_intensity", 5)),
                "mystery_density": self._level_name(sliders.get("mystery_depth", 5)),
                "moral_ambiguity": "grey" if sliders.get("moral_complexity", 5) > 5 else "clear"
            },
            "generation_params": params,
            "story_events": [],
            "world_state": {},
            "ai_narrative": ""
        }
        return world

    def _gen_name(self, seed, genre):
        prefix = deterministic_choice(seed, "name_pre", seed_service.get_table("world_prefixes"))
        suffix = deterministic_choice(seed, "name_suf", seed_service.get_table("world_suffixes"))
        return f"{prefix}{suffix}"

    def _level_name(self, val):
        v = int(val) if val else 5
        if v <= 2: return "very_low"
        if v <= 4: return "low"
        if v <= 6: return "medium"
        if v <= 8: return "high"
        return "very_high"

    def _tech_name(self, val):
        v = int(val) if val else 5
        if v <= 2: return "primitive"
        if v <= 4: return "medieval"
        if v <= 6: return "steampunk_medieval"
        if v <= 8: return "industrial"
        return "futuristic"

    def _gen_cosmology(self, seed, genre, sliders):
        origin = deterministic_choice(seed, "cosmo_origin", seed_service.get_table("cosmic_origins"))
        plane_count = deterministic_random(seed, "plane_count", 2, 6)
        all_planes = seed_service.get_table("plane_types")
        selected = deterministic_shuffle(seed, "planes", all_planes)
        planes = []
        for i in range(min(plane_count, len(selected))):
            p = selected[i]
            planes.append({
                "name": p["name"] if isinstance(p, dict) else p,
                "type": p.get("type", "material") if isinstance(p, dict) else "unknown",
                "description": f"{p['name']}位面" if isinstance(p, dict) else f"{p}位面"
            })
        return {"universe_origin": origin, "planes_of_existence": planes}

    def _gen_geography(self, seed, sliders):
        continent_count = max(1, deterministic_random(seed, "cont_count", 1, 4))
        continents = []
        cont_names = deterministic_shuffle(seed, "cont_names", seed_service.get_table("continent_names"))
        all_biomes = seed_service.get_table("biomes")
        all_features = seed_service.get_table("special_features")
        all_climates = seed_service.get_table("climate_zones")
        all_cities = seed_service.get_table("city_names")
        all_districts = seed_service.get_table("district_names")

        for i in range(continent_count):
            cname = cont_names[i] if i < len(cont_names) else f"大陆{i+1}"
            region_count = deterministic_random(seed, f"reg_{i}", 2, 5)
            regions = []
            for j in range(region_count):
                ruler = deterministic_choice(seed, f"ruler_{i}_{j}", ["冰霜女王", "铁腕公爵", "龙血之王", "商人议会", "大祭司", "军阀", "海盗王", "女巫议会", "妖精女王", "亡灵君主", "人工智能核心", "基因改造执政官"])
                city_count = deterministic_random(seed, f"citycnt_{i}_{j}", 1, 3)
                cities = []
                city_names_pool = deterministic_shuffle(seed, f"city_{i}_{j}", all_cities)
                for k in range(city_count):
                    cn = city_names_pool[k] if k < len(city_names_pool) else f"城市{k+1}"
                    dist_count = deterministic_random(seed, f"dist_{i}_{j}_{k}", 3, 7)
                    dists = deterministic_shuffle(seed, f"dists_{i}_{j}_{k}", all_districts)[:dist_count]
                    districts = []
                    for d in dists:
                        districts.append({"name": d, "description": f"{d}", "notable_locations": []})
                    cities.append({
                        "name": cn, "size": deterministic_choice(seed, f"size_{i}_{j}_{k}", ["大型城市","中型城市","小型城市","巨型都市"]),
                        "description": "", "population": f"{deterministic_random(seed, f'pop_{i}_{j}_{k}', 1, 10)}万",
                        "districts": districts
                    })
                regions.append({
                    "name": deterministic_choice(seed, f"rname_{i}_{j}", ["北境冰封王国","铁冠帝国","翡翠联邦","暗影领地","龙火共和国","深海城邦","游牧大草原","沙漠诸国","东岛王朝"]),
                    "ruler": ruler, "population": f"约{deterministic_random(seed, f'rpop_{i}_{j}', 10, 200)}万",
                    "cities": cities
                })

            biome_list = deterministic_shuffle(seed, f"biomes_{i}", all_biomes)[:deterministic_random(seed, f"bc_{i}", 3, 7)]
            feature_list = deterministic_shuffle(seed, f"feat_{i}", all_features)[:deterministic_random(seed, f"fc_{i}", 1, 3)]
            climate_list = deterministic_shuffle(seed, f"cli_{i}", all_climates)[:deterministic_random(seed, f"cc_{i}", 2, 5)]
            continents.append({
                "name": cname, "climate_zones": climate_list, "biomes": biome_list,
                "special_features": feature_list, "regions": regions
            })
        return {"continents": continents}

    def _gen_history(self, seed, genre):
        eras = deterministic_shuffle(seed, "eras", seed_service.get_table("era_names"))
        count = deterministic_random(seed, "era_count", 3, 7)
        timeline = []
        for i in range(min(count, len(eras))):
            era = eras[i]
            event_count = deterministic_random(seed, f"event_{i}", 1, 4)
            events = deterministic_shuffle(seed, f"evts_{i}", [
                "龙神陨落","众神诞生","凡界成形","第一魔法学院建立","龙语魔法体系成型",
                "众神隐退","凡人帝国崛起","大分裂战争","虚空裂隙第一次开启","暗影瘟疫席卷大陆",
                "英雄联盟封印裂隙","城市重建","科技与魔法融合","龙裔血脉觉醒","世界树枯萎",
                "天使坠落","第一个死灵法师诞生","人类与精灵的千年战争","第一次魔导革命",
                "古老封印被打破","星辰从天空中坠落","大海沸腾","时间出现了裂缝"
            ])[:event_count]
            timeline.append({"era": era["era"] if isinstance(era, dict) else str(era), "year": era.get("span", "") if isinstance(era, dict) else "", "events": events})
        return timeline

    def _gen_cultures(self, seed, sliders):
        count = deterministic_random(seed, "cult_count", 2, 5)
        values = seed_service.get_table("cultural_values")
        customs = seed_service.get_table("customs")
        taboos = seed_service.get_table("taboos")
        languages = seed_service.get_table("languages")
        arts = seed_service.get_table("art_styles")
        cultures = []
        culture_names = ["北境人","帝国人","东方遗民","草原牧民","沙漠之子","海岛人","高精灵","暗夜精灵","矮人","兽人","龙裔","机械族","影族","海族"]
        shuffled = deterministic_shuffle(seed, "culture_names", culture_names)
        for i in range(count):
            cname = shuffled[i] if i < len(shuffled) else f"文化{i}"
            cultures.append({
                "name": cname, "values": deterministic_shuffle(seed, f"val_{i}", values)[:4],
                "customs": deterministic_shuffle(seed, f"cus_{i}", customs)[:3],
                "taboos": deterministic_shuffle(seed, f"tab_{i}", taboos)[:2],
                "language": deterministic_choice(seed, f"lang_{i}", languages),
                "art_style": deterministic_choice(seed, f"art_{i}", arts)
            })
        return cultures

    def _gen_races(self, seed, genre, sliders):
        all_races = [
            {"name":"人类","subraces":["北境人","平原人","沙漠之子","岛民","帝国人"],"lifespan":"60-80年","traits":["适应性","野心","生育力强"],"ratio":"40%"},
            {"name":"龙裔","subraces":["火鳞","冰鳞","雷鳞","毒鳞","虚空鳞"],"lifespan":"150-200年","traits":["龙息","鳞甲","高傲"],"ratio":"5%"},
            {"name":"影族","subraces":["暗影精灵","月影族","深渊影族"],"lifespan":"300-500年","traits":["暗影行走","夜视","情感淡漠"],"ratio":"3%"},
            {"name":"高精灵","subraces":["日精灵","月精灵","星精灵","野精灵"],"lifespan":"500-800年","traits":["长生","魔法亲和","傲慢"],"ratio":"5%"},
            {"name":"矮人","subraces":["山矮人","火矮人","冰矮人"],"lifespan":"200-300年","traits":["锻造","坚韧","顽固"],"ratio":"10%"},
            {"name":"兽人","subraces":["灰兽人","血兽人","蓝兽人"],"lifespan":"40-60年","traits":["狂暴","力量","荣誉感"],"ratio":"8%"},
            {"name":"半身人","subraces":["河半身人","丘陵半身人"],"lifespan":"100-150年","traits":["幸运","敏捷","乐天"],"ratio":"5%"},
            {"name":"魅魔/梦魔","subraces":["欢愉魅魔","战斗梦魔","暗影魅魔"],"lifespan":"1000-2000年","traits":["魅惑","精力汲取","性魔法天赋"],"ratio":"1%"},
            {"name":"狼人/兽化人","subraces":["月狼","熊人","虎人"],"lifespan":"80-120年","traits":["变身","再生","兽性"],"ratio":"2%"},
            {"name":"吸血鬼","subraces":["血族贵族","暗夜猎手","血魔法师"],"lifespan":"永生","traits":["吸血","永生","惧光"],"ratio":"1%"},
            {"name":"机关人/机械族","subraces":["战斗构装","服务构装","情感构装"],"lifespan":"理论上无限","traits":["逻辑","无痛","可升级"],"ratio":"2%"},
            {"name":"海族","subraces":["人鱼","海妖","深海族"],"lifespan":"70-200年","traits":["水栖","歌声","深海抗压"],"ratio":"3%"},
            {"name":"妖精","subraces":["花妖精","暗妖精","蝶妖精"],"lifespan":"200-500年","traits":["飞行","恶作剧","自然魔法"],"ratio":"2%"},
            {"name":"不死族","subraces":["骷髅","僵尸","死灵法师"],"lifespan":"理论上无限","traits":["不死","无痛","缓慢"],"ratio":"3%"},
            {"name":"天使/堕天使","subraces":["守护天使","审判天使","堕天使"],"lifespan":"永生","traits":["飞行","圣/暗之力","跨位面"],"ratio":"1%"},
        ]
        count = max(3, deterministic_random(seed, f"race_count_{genre}", 4, 10))
        shuffled = deterministic_shuffle(seed, f"races_{genre}", all_races)
        selected = shuffled[:count]
        remaining_ratio = 100
        min_per_race = 2
        for i, r in enumerate(selected[:-1]):
            max_val = max(min_per_race, remaining_ratio - min_per_race * (len(selected) - i - 1) - 1)
            min_val = min_per_race
            if max_val < min_val:
                max_val = min_val + 1
            ratio = deterministic_random(seed, f'ratio_{i}_{genre}', min_val, max_val)
            r["population_ratio"] = f"{ratio}%"
            remaining_ratio -= ratio
        selected[-1]["population_ratio"] = f"{max(1, remaining_ratio)}%"
        return selected

    def _gen_magic(self, seed, genre, sliders):
        system_name = deterministic_choice(seed, "msys", seed_service.get_table("magic_system_names"))
        magic_types = seed_service.get_table("magic_types")
        count = deterministic_random(seed, "mtype_cnt", 3, min(8, len(magic_types)))
        selected = deterministic_shuffle(seed, "mtypes", magic_types)[:count]
        mana_systems = ["龙晶石能量","灵魂之力","星能","元素共鸣","血之代价","信仰之力","科技电池","梦境能量","生命源力","虚空能量"]
        schools = deterministic_shuffle(seed, "schools", ["冬堡魔法学院","暗影议会","龙语修道院","元素神殿","炼金术士协会","欢愉魔法学院","星象塔","禁忌图书馆","战斗法师军团","深海魔法院"])
        school_count = deterministic_random(seed, "sch_cnt", 1, 4)
        return {
            "name": system_name,
            "types": selected,
            "mana_system": deterministic_choice(seed, "mana", mana_systems),
            "schools": schools[:school_count]
        }

    def _gen_religions(self, seed, sliders):
        count = deterministic_random(seed, "rel_count", 2, 5)
        religions = []
        rel_names = ["龙神正教","万灵信仰","元素之神教","暗影之主教会","机械神教","祖先英灵殿","混沌教团","欢愉女神教","死亡之神教","生命母神教","知识之塔","双子女神","星辰教","虚空真理","自我成神派"]
        shuffled = deterministic_shuffle(seed, "religions", rel_names)
        for i in range(count):
            rname = shuffled[i] if i < len(shuffled) else f"宗教{i}"
            religions.append({
                "name": rname, "type": deterministic_choice(seed, f"reltype_{i}", ["monotheistic","polytheistic","animistic","cult","atheistic"]),
                "deity": deterministic_choice(seed, f"deity_{i}", ["太初龙神","元素之主","暗影之神","机械之神","欢愉女神","虚空之主","双子女神","知识古神","混沌之源"]),
                "beliefs": deterministic_shuffle(seed, f"bel_{i}", ["神将在末日归来","万物有灵","祖灵庇佑","科技即宗教","快感即神圣","死亡不是终点","知识就是力量","混乱才是本质"])[:3],
                "hierarchy": ["大祭司","主教","修士"],
                "power_level": deterministic_choice(seed, f"relp_{i}", ["dominant","influential","minority","underground","persecuted"])
            })
        return religions

    def _gen_factions(self, seed, sliders):
        count = deterministic_random(seed, "fac_count", 4, 10)
        faction_types = seed_service.get_table("faction_types")
        factions = []
        fac_names = ["龙鳞商会","暗影兄弟会","玫瑰之触","铁拳佣兵团","银月骑士团","虚空教团","盗贼议会","红袍法师会","自由之翼","黑帆海盗","钢铁兄弟会","欢愉姐妹会","猎魔人公会","皇家密探","地下角斗士联盟"]
        shuffled = deterministic_shuffle(seed, "faction_names", fac_names)
        shuffled_types = deterministic_shuffle(seed, "fac_types", faction_types)
        for i in range(count):
            fname = shuffled[i] if i < len(shuffled) else f"势力{i}"
            ftype = shuffled_types[i % len(shuffled_types)] if shuffled_types else {"type": "guild", "name": "公会"}
            power = deterministic_random(seed, f"fac_pow_{i}", 2, 10)
            factions.append({
                "id": generate_id("fac_"),
                "name": fname,
                "type": ftype.get("type", "guild") if isinstance(ftype, dict) else str(ftype),
                "power_level": power,
                "territory": deterministic_shuffle(seed, f"fac_terr_{i}", seed_service.get_table("city_names"))[:deterministic_random(seed, f"fac_tc_{i}", 1, 4)],
                "leader": deterministic_choice(seed, f"fac_ldr_{i}", ["金鳞·马尔科","铁锤·巴顿","玫瑰夫人·维奥莱特","暗影大师·泽尔","血牙·戈尔巴","智者·艾林","船长·黑胡子","女伯爵·伊丽莎白","大祭司·黎明","军阀·铁臂"]),
                "goals": deterministic_shuffle(seed, f"fac_goal_{i}", ["垄断资源贸易","推翻王权","研究禁忌魔法","保护平民","解放奴隶","召唤古神","控制地下世界","复仇","建立新秩序"])[:2],
                "description": "",
                "joinable": True,
                "perks": deterministic_shuffle(seed, f"fac_perk_{i}", ["情报获取+30%","武器折扣","安全庇护所","魔法学习加速","暗杀免单","性服务优惠","政治庇护"])[:2]
            })
        return factions

    def _gen_economy(self, seed):
        return {
            "currency": {"gold_dragon":"金龙币","silver_scale":"银鳞币","copper_claw":"铜爪币"},
            "exchange_rate":"1金龙=100银鳞=10000铜爪",
            "major_trades": deterministic_shuffle(seed, "trades", seed_service.get_table("trade_goods"))[:deterministic_random(seed, "trade_cnt", 4, 10)],
            "guilds": deterministic_shuffle(seed, "guilds", seed_service.get_table("guild_types"))[:deterministic_random(seed, "guild_cnt", 3, 8)]
        }

    def _gen_cities(self, seed, sliders):
        city_names_pool = deterministic_shuffle(seed, "all_cities", seed_service.get_table("city_names"))
        district_pool = seed_service.get_table("district_names")
        tavern_pool = seed_service.get_table("tavern_names")
        count = deterministic_random(seed, "city_count", 3, 12)
        cities = []
        for i in range(count):
            cname = city_names_pool[i] if i < len(city_names_pool) else f"城市{i}"
            dist_count = deterministic_random(seed, f"cdist_{i}", 3, 7)
            dists = deterministic_shuffle(seed, f"cdists_{i}", district_pool)[:dist_count]
            districts = []
            for d in dists:
                tcount = deterministic_random(seed, f"tav_{i}_{d}", 0, 3)
                tavs = deterministic_shuffle(seed, f"tavs_{i}_{d}", tavern_pool)[:tcount]
                locations = [{"name": t, "type": "酒馆"} for t in tavs]
                if "欢愉红灯区" in d or "奴隶市场" in d:
                    locations.append({"name": deterministic_choice(seed, f"bro_{i}", ["玫瑰庄园","暗巷温柔","高级会所·翡翠阁","奴隶拍卖大厅"]), "type": "成人场所"})
                districts.append({"name": d, "description": "", "notable_locations": locations})
            cities.append({
                "name": cname,
                "size": deterministic_choice(seed, f"csize_{i}", ["大型城市","中型城市","小型城市","巨型都市"]),
                "description": "",
                "population": f"{deterministic_random(seed, f'cpop_{i}', 1, 50)}万",
                "districts": districts
            })
        return cities

    def _gen_npcs(self, seed, sliders):
        count = deterministic_random(seed, "npc_count", 5, 15)
        roles = seed_service.get_table("npc_roles")
        traits = seed_service.get_table("npc_traits")
        names_pool = deterministic_shuffle(seed, "npc_names", [
            "铁锤·巴顿","泽尔莉丝","冰霜女王·艾斯琳","金鳞·马尔科","暗影大师·泽尔",
            "白鸦·伊森","玫瑰夫人·维奥莱特","黑刃·卡尔","智者·艾林","血牙·戈尔巴",
            "女伯爵·伊丽莎白","银舌·费恩","幽灵·无名","铁臂·哈根","商人·萨米尔",
            "祭司·月影","炼金师·格林","舞娘·莉娜","乞丐王·独眼","船医·锯骨"
        ])
        npcs = []
        for i in range(count):
            npc_name = names_pool[i] if i < len(names_pool) else f"NPC{i}"
            npcs.append({
                "id": generate_id("npc_"),
                "name": npc_name,
                "role": deterministic_choice(seed, f"npc_role_{i}", roles),
                "race": deterministic_choice(seed, f"npc_race_{i}", ["人类","影族","龙裔","矮人","兽人","高精灵","魅魔","吸血鬼","机械族"]),
                "location": deterministic_choice(seed, f"npc_loc_{i}", seed_service.get_table("city_names")),
                "traits": deterministic_shuffle(seed, f"npc_trait_{i}", traits)[:deterministic_random(seed, f"npc_tc_{i}", 2, 5)],
                "personality": "",
                "goals": "",
                "secrets": "",
                "status": "alive",
                "gender": deterministic_choice(seed, f"npc_gen_{i}", ["male","female","futanari","none"]),
                "age": deterministic_random(seed, f"npc_age_{i}", 20, 500),
                "appearance": "",
                "faction": "",
                "relationships": {},
                "romance_available": deterministic_random(seed, f"npc_rom_{i}", 0, 1) == 1,
                "sexual_orientation": deterministic_choice(seed, f"npc_so_{i}", ["heterosexual","homosexual","bisexual","pansexual"]),
                "sexual_openness": deterministic_choice(seed, f"npc_sopen_{i}", ["保守","普通","开放","非常开放","性瘾倾向","以性为武器","性冷淡","只为特定对象"])
            })
        return npcs

    def ai_enhance(self, world: dict) -> str:
        genre = world.get("generation_params", {}).get("genre", "high_fantasy")
        prompt = {
            "cosmology": world.get("cosmology", {}),
            "geography_summary": [{"name": c["name"], "regions": len(c.get("regions", []))} for c in world.get("geography", {}).get("continents", [])],
            "races": [r["name"] for r in world.get("races", [])],
            "factions": [f["name"] for f in world.get("factions", [])],
            "major_cities": [c["name"] for c in world.get("cities", [])[:5]],
            "magic_system": world.get("magic_system", {}).get("name", ""),
        }
        narrative = ai_service.generate_world_flavor(json.dumps(prompt, ensure_ascii=False), genre)
        return narrative


world_generator = WorldGenerator()

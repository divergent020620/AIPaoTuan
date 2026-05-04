import json
import os
import httpx
from config import DEEPSEEK_API_KEY, DEEPSEEK_BASE_URL, CONFIG_FILE


class AIService:
    def __init__(self):
        self.api_key = DEEPSEEK_API_KEY
        self.base_url = DEEPSEEK_BASE_URL
        self.client = httpx.Client(timeout=180.0)

    def _load_config(self):
        if os.path.exists(CONFIG_FILE):
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        return {"deepseek": {"model": "deepseek-v4-flash", "max_tokens": 32768, "temperature": 0.8}}

    def _call(self, messages: list[dict], model: str = None,
              max_tokens: int = None, temperature: float = None) -> str:
        if not self.api_key or self.api_key == "your_deepseek_api_key_here":
            return "[AI未配置] 请在 .env 文件中设置 DEEPSEEK_API_KEY"

        cfg = self._load_config().get("deepseek", {})
        model = model or cfg.get("model", "deepseek-v4-flash")
        max_tokens = max_tokens or cfg.get("max_tokens", 32768)
        temperature = temperature if temperature is not None else cfg.get("temperature", 0.8)
        temperature = max(0.0, min(2.0, float(temperature)))

        url = f"{self.base_url}/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        body = {
            "model": model,
            "messages": messages,
            "max_tokens": int(max_tokens),
            "temperature": temperature
        }
        prompt_chars = sum(len(m.get("content", "")) for m in messages)
        if prompt_chars > 500000:
            body["max_tokens"] = min(int(max_tokens), 20000)
        try:
            response = self.client.post(url, headers=headers, json=body)
            if response.status_code != 200:
                detail = response.text[:500]
                return f"[AI错误] HTTP {response.status_code}: {detail}"
            data = response.json()
            return data["choices"][0]["message"]["content"]
        except Exception as e:
            return f"[AI错误] {str(e)}"

    def chat(self, messages: list[dict], temperature: float = 0.8) -> str:
        return self._call(messages, temperature=temperature)

    def generate_json(self, prompt: str, temperature: float = 0.7) -> dict:
        messages = [
            {"role": "system", "content": "你是一个数据生成助手。请严格按照JSON格式输出，不要有其他文字。"},
            {"role": "user", "content": prompt}
        ]
        response = self._call(messages, temperature=temperature)
        try:
            if "```json" in response:
                response = response.split("```json")[1].split("```")[0]
            elif "```" in response:
                response = response.split("```")[1].split("```")[0]
            cleaned = response.strip()
            if "{" in cleaned and "}" in cleaned:
                start = cleaned.index("{")
                end = cleaned.rindex("}") + 1
                cleaned = cleaned[start:end]
            return json.loads(cleaned)
        except (json.JSONDecodeError, IndexError):
            return {"error": "AI返回解析失败", "raw": response}

    def generate_narrative(self, context: str, temperature: float = 0.85) -> str:
        messages = [
            {"role": "system", "content": "你是一位富有创意的跑团游戏主持人(DM)。请用生动、沉浸式的语言叙述。擅长描写环境、氛围、人物微表情和对话。"},
            {"role": "user", "content": context}
        ]
        return self._call(messages, temperature=temperature)

    def generate_world_flavor(self, structured_data: str, genre: str) -> str:
        prompt = f"""基于以下结构化世界设定，请补充生动的叙事描写，包括：
1. 每个大陆和重要城市的具体氛围和视觉印象
2. 关键历史事件的戏剧性叙述
3. 主要势力的内部运作方式和隐藏的张力
4. 当前世界的流言和传说的具体内容

跑团类型: {genre}
世界数据: {structured_data}

请用富有感染力的中文描写，像一本奇幻小说的导览章节。直接输出叙事文本，不要JSON。"""
        return self.generate_narrative(prompt, temperature=0.9)

    def generate_character_flavor(self, char_data: str, genre: str) -> str:
        prompt = f"""基于以下角色数据，请补充一段文学性的角色介绍，包括：
1. 角色的外貌描写（如小说中人物出场般的画面感）
2. 一段能体现角色性格的独白或对话片段
3. 角色背景故事中最动人的一个瞬间或秘密

跑团类型: {genre}
角色数据: {char_data}

请用富有感染力的中文描写。直接输出叙事文本，不要JSON。"""
        return self.generate_narrative(prompt, temperature=0.9)


ai_service = AIService()

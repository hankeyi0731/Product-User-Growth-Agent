import os
import requests
import json
from pathlib import Path
from typing import Dict, List

def _load_env():
    env_path = Path(__file__).parent / ".env"
    if env_path.exists():
        with open(env_path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                key, _, val = line.partition("=")
                os.environ.setdefault(key.strip(), val.strip())

_load_env()

MODEL_PRIMARY = "qwen3.7-plus"
MODEL_FALLBACK = "qwen3.7-plus"
BASE_URL = os.getenv("BASE_URL", "https://dashscope.aliyuncs.com/compatible-mode/v1/responses")

VOICES = {
    "bingtang": {"name": "冰糖", "gender": "女", "style": "甜美亲切", "provider": "MiMo"},
    "yunxi": {"name": "云汐", "gender": "女", "style": "温柔知性", "provider": "MiMo"},
    "chenfeng": {"name": "晨风", "gender": "男", "style": "沉稳专业", "provider": "MiMo"},
    "haoyu": {"name": "浩宇", "gender": "男", "style": "阳光活力", "provider": "MiMo"},
    "xiaowen": {"name": "小文", "gender": "女", "style": "俏皮可爱", "provider": "MiMo"},
}

EMOTION_MODES = {
    "excited": {"name": "兴奋", "description": "适合促销、新品发布场景"},
    "calm": {"name": "平静", "description": "适合知识讲解、产品介绍场景"},
    "playful": {"name": "俏皮", "description": "适合娱乐、互动场景"},
    "professional": {"name": "专业", "description": "适合商务、企业宣传场景"},
}

class KnowledgeBase:
    def __init__(self, product_info: dict):
        self.product_info = product_info
        self.knowledge = self._build_knowledge()
    
    def _build_knowledge(self) -> List[str]:
        """构建产品知识库"""
        return [
            f"产品名：{self.product_info.get('name', '')}",
            f"Slogan：{self.product_info.get('slogan', '')}",
            f"核心价值：{self.product_info.get('core_value', '')}",
            f"目标用户：{self.product_info.get('target', '')}",
            f"定价：{self.product_info.get('price', '')}",
            f"核心功能：{', '.join(self.product_info.get('features', []))}",
            f"用户痛点：{', '.join(self.product_info.get('pain_points', []))}",
        ]
    
    def get_context(self, query: str) -> str:
        """根据查询获取相关知识上下文"""
        return "\n".join(self.knowledge)

class LiveBuddy:
    def __init__(self, product_info: dict):
        self.knowledge_base = KnowledgeBase(product_info)
        self.current_voice = "bingtang"
        self.current_emotion = "calm"
        self.conversation_history: List[Dict] = []
        self.recent_responses: List[str] = []
    
    def set_voice(self, voice_id: str):
        if voice_id in VOICES:
            self.current_voice = voice_id
    
    def set_emotion(self, emotion_id: str):
        if emotion_id in EMOTION_MODES:
            self.current_emotion = emotion_id
    
    def _call_model(self, prompt: str) -> str:
        api_key = os.getenv("DASHSCOPE_API_KEY")
        if not api_key:
            return "[错误] 未配置 DASHSCOPE_API_KEY"
        
        base_url = BASE_URL
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        
        models = [MODEL_PRIMARY, MODEL_FALLBACK]
        for model in models:
            payload = {"model": model, "input": prompt, "stream": False}
            try:
                response = requests.post(base_url, headers=headers, json=payload)
                response.raise_for_status()
                data = response.json()
                
                content = None
                if "output" in data and isinstance(data["output"], list) and len(data["output"]) > 0:
                    for output_item in data["output"]:
                        if output_item.get("role") == "assistant" and "content" in output_item:
                            if isinstance(output_item["content"], list):
                                for item in output_item["content"]:
                                    if "text" in item:
                                        content = item["text"]
                                        break
                            elif isinstance(output_item["content"], str):
                                content = output_item["content"]
                            if content:
                                break
                    if content is None:
                        output_item = data["output"][0]
                        if "summary" in output_item and isinstance(output_item["summary"], list):
                            for item in output_item["summary"]:
                                if "text" in item:
                                    content = item["text"]
                                    break
                        elif "content" in output_item and isinstance(output_item["content"], list):
                            for item in output_item["content"]:
                                if "text" in item:
                                    content = item["text"]
                                    break
                elif "output" in data and "text" in data["output"]:
                    content = data["output"]["text"]
                
                if content:
                    return content
            except Exception:
                if model == MODEL_PRIMARY:
                    continue
                return "[错误] 模型调用失败"
        
        return "[错误] 未获取到响应"
    
    def _build_chat_prompt(self, user_message: str) -> str:
        emotion_mode = EMOTION_MODES[self.current_emotion]
        voice_info = VOICES[self.current_voice]
        
        history_str = "\n".join([
            f"用户：{h['user']}\n助手：{h['assistant']}"
            for h in self.conversation_history[-5:]
        ])
        
        knowledge_context = self.knowledge_base.get_context(user_message)
        
        prompt = f"""你是一位专业的直播助手，正在为产品"{self.knowledge_base.product_info.get('name', '')}"进行直播互动。

【当前人设】
音色：{voice_info['name']}（{voice_info['gender']}）
风格：{voice_info['style']}
情绪模式：{emotion_mode['name']}（{emotion_mode['description']}）

【产品知识库】
{knowledge_context}

【对话历史】
{history_str}

【任务】
请以直播助手的身份，用{voice_info['style']}的风格，{emotion_mode['name']}的情绪，回复用户的问题。

要求：
1. 回复要符合当前情绪模式
2. 引用产品知识库中的信息
3. 保持口语化、直播感强
4. 避免重复最近的回复
5. 回答要自然、有亲和力
6. 直接输出回复内容，不要输出分析过程

用户提问：{user_message}"""
        
        return prompt
    
    def chat(self, user_message: str) -> Dict:
        prompt = self._build_chat_prompt(user_message)
        response = self._call_model(prompt)
        
        self.conversation_history.append({
            "user": user_message,
            "assistant": response
        })
        if len(self.conversation_history) > 20:
            self.conversation_history = self.conversation_history[-20:]
        
        self.recent_responses.append(response)
        if len(self.recent_responses) > 10:
            self.recent_responses = self.recent_responses[-10:]
        
        return {
            "response": response,
            "voice": VOICES[self.current_voice],
            "emotion": EMOTION_MODES[self.current_emotion],
            "is_repeated": any(response in r for r in self.recent_responses[:-1])
        }
    
    def generate_intro(self) -> Dict:
        """生成直播开场介绍"""
        voice_info = VOICES[self.current_voice]
        emotion_mode = EMOTION_MODES[self.current_emotion]
        
        prompt = f"""你是一位专业的直播助手，请为产品"{self.knowledge_base.product_info.get('name', '')}"生成一段直播开场介绍。

【产品信息】
产品名：{self.knowledge_base.product_info.get('name', '')}
Slogan：{self.knowledge_base.product_info.get('slogan', '')}
核心价值：{self.knowledge_base.product_info.get('core_value', '')}
核心功能：{', '.join(self.knowledge_base.product_info.get('features', []))}
定价：{self.knowledge_base.product_info.get('price', '')}

【当前人设】
音色：{voice_info['name']}（{voice_info['gender']}）
风格：{voice_info['style']}
情绪模式：{emotion_mode['name']}

【任务】
生成一段60-80秒的直播开场介绍，要求：
1. 热情洋溢，有吸引力
2. 介绍产品核心价值和亮点功能
3. 引导用户关注和互动
4. 符合当前情绪模式
5. 口语化，适合口播
6. 直接输出文案内容"""
        
        response = self._call_model(prompt)
        
        return {
            "intro": response,
            "voice": voice_info,
            "emotion": emotion_mode,
            "duration": "60-80秒"
        }
    
    def generate_product_script(self, feature_name: str = "") -> Dict:
        """生成产品讲解脚本"""
        voice_info = VOICES[self.current_voice]
        emotion_mode = EMOTION_MODES[self.current_emotion]
        product_info = self.knowledge_base.product_info
        
        prompt = f"""你是一位专业的直播助手，请为产品"{product_info.get('name', '')}"生成一段产品讲解脚本。

【产品信息】
产品名：{product_info.get('name', '')}
核心价值：{product_info.get('core_value', '')}
核心功能：{', '.join(product_info.get('features', []))}
用户痛点：{', '.join(product_info.get('pain_points', []))}

【讲解重点】
{feature_name if feature_name else '全部核心功能'}

【当前人设】
音色：{voice_info['name']}（{voice_info['gender']}）
风格：{voice_info['style']}
情绪模式：{emotion_mode['name']}

【任务】
生成一段90-120秒的产品讲解脚本，要求：
1. 先讲用户痛点，再讲解决方案
2. 突出产品核心优势
3. 有互动感，引导观众评论
4. 符合当前情绪模式
5. 口语化，适合口播
6. 直接输出文案内容"""
        
        response = self._call_model(prompt)
        
        return {
            "script": response,
            "feature": feature_name,
            "voice": voice_info,
            "emotion": emotion_mode,
            "duration": "90-120秒"
        }
    
    def get_status(self) -> Dict:
        """获取当前状态"""
        return {
            "voice": VOICES[self.current_voice],
            "emotion": EMOTION_MODES[self.current_emotion],
            "conversation_count": len(self.conversation_history),
            "available_voices": VOICES,
            "available_emotions": EMOTION_MODES
        }

def create_live_buddy(product_info: dict) -> LiveBuddy:
    """创建直播伴侣实例"""
    return LiveBuddy(product_info)
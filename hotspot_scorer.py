import os
import requests
from pathlib import Path
from typing import Dict, List, Tuple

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

def _call_model(input_text: str) -> str:
    api_key = os.getenv("DASHSCOPE_API_KEY")
    if not api_key:
        raise ValueError("DASHSCOPE_API_KEY 未定义")
    
    base_url = BASE_URL
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    models = [MODEL_PRIMARY, MODEL_FALLBACK]
    for model in models:
        payload = {
            "model": model,
            "input": input_text,
            "stream": False
        }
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
        except Exception as e:
            if model == MODEL_PRIMARY:
                continue
            raise RuntimeError(f"API请求失败: {e}")
    
    raise RuntimeError("未获取到模型响应")

SCORE_DIMENSIONS = [
    {"name": "共鸣", "weight": 0.18, "description": "能否引起目标用户的情感共鸣"},
    {"name": "争议", "weight": 0.14, "description": "能否引发讨论和传播"},
    {"name": "实用", "weight": 0.16, "description": "内容对用户是否有实际价值"},
    {"name": "娱乐", "weight": 0.12, "description": "内容是否有趣、有吸引力"},
    {"name": "情感", "weight": 0.16, "description": "能否触动用户深层情感"},
    {"name": "信息密度", "weight": 0.12, "description": "内容包含的信息量"},
    {"name": "可执行", "weight": 0.12, "description": "用户能否根据内容采取行动"},
]

def build_scoring_prompt(keyword: str, product_info: dict) -> str:
    prompt = f"""你是一位资深新媒体运营专家和AI内容分析师。请对热点关键词进行7维度评分。

【热点关键词】
{keyword}

【产品信息】
产品名：{product_info.get("name", "")}
核心价值：{product_info.get("core_value", "")}
目标用户：{product_info.get("target", "")}
用户痛点：{', '.join(product_info.get("pain_points", []))}
核心功能：{', '.join(product_info.get("features", []))}

【评分维度】
1. 共鸣（权重18%）：能否引起目标用户的情感共鸣
2. 争议（权重14%）：能否引发讨论和传播
3. 实用（权重16%）：内容对用户是否有实际价值
4. 娱乐（权重12%）：内容是否有趣、有吸引力
5. 情感（权重16%）：能否触动用户深层情感
6. 信息密度（权重12%）：内容包含的信息量
7. 可执行（权重12%）：用户能否根据内容采取行动

【任务】
请输出JSON格式的评分结果，包含：
- scores：各维度得分（0-10分）
- predictions：播放量预测和转化率预测
- suggestions：优化建议

示例输出格式：
{{
  "scores": {{
    "共鸣": 8.5,
    "争议": 7.2,
    "实用": 9.0,
    "娱乐": 6.8,
    "情感": 8.2,
    "信息密度": 7.5,
    "可执行": 8.8
  }},
  "total_score": 8.2,
  "predictions": {{
    "play_count": "1.5万-3万",
    "conversion_rate": "8%-12%"
  }},
  "suggestions": [
    "建议加强争议性话题设计",
    "可以增加更多实用技巧"
  ]
}}

请直接输出JSON，不要输出其他内容。"""
    return prompt

def parse_score_response(response_text: str) -> Dict:
    import json
    try:
        start = response_text.find("{")
        end = response_text.rfind("}") + 1
        if start >= 0 and end > start:
            json_str = response_text[start:end]
            return json.loads(json_str)
    except Exception:
        pass
    
    return {
        "scores": {d["name"]: 0 for d in SCORE_DIMENSIONS},
        "total_score": 0,
        "predictions": {"play_count": "未知", "conversion_rate": "未知"},
        "suggestions": []
    }

def score_hotspot(keyword: str, product_info: dict) -> Dict:
    prompt = build_scoring_prompt(keyword, product_info)
    response = _call_model(prompt)
    result = parse_score_response(response)
    
    scores = result.get("scores", {})
    weighted_sum = sum(
        scores.get(d["name"], 0) * d["weight"]
        for d in SCORE_DIMENSIONS
    )
    result["total_score"] = round(weighted_sum, 1)
    
    return result

def batch_score_hotspots(keywords: List[str], product_info: dict) -> List[Dict]:
    results = []
    for kw in keywords:
        try:
            score = score_hotspot(kw, product_info)
            results.append({
                "keyword": kw,
                **score
            })
        except Exception as e:
            results.append({
                "keyword": kw,
                "scores": {},
                "total_score": 0,
                "predictions": {"play_count": "评分失败", "conversion_rate": "评分失败"},
                "suggestions": [f"评分失败: {str(e)}"]
            })
    
    results.sort(key=lambda x: x["total_score"], reverse=True)
    return results
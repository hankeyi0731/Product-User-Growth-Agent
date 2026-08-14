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

EVAL_DIMENSIONS = [
    {"name": "内容质量", "weight": 0.20, "description": "内容是否有价值、有深度"},
    {"name": "平台适配", "weight": 0.18, "description": "是否符合目标平台的规则和调性"},
    {"name": "吸引力", "weight": 0.18, "description": "能否吸引用户点击和阅读"},
    {"name": "转化力", "weight": 0.16, "description": "能否引导用户采取行动"},
    {"name": "原创性", "weight": 0.14, "description": "内容是否有独特观点"},
    {"name": "情感共鸣", "weight": 0.14, "description": "能否引起用户情感共鸣"},
]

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
        payload = {"model": model, "input": input_text, "stream": False}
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
            raise RuntimeError("模型调用失败")
    
    raise RuntimeError("未获取到响应")

def build_eval_prompt(content: str, platform: str, product_info: dict) -> str:
    prompt = f"""你是一位资深的内容评测专家，请对以下营销文案进行全面评测。

【评测内容】
{content}

【发布平台】
{platform}

【产品信息】
产品名：{product_info.get("name", "")}
核心价值：{product_info.get("core_value", "")}
目标用户：{product_info.get("target", "")}
用户痛点：{', '.join(product_info.get("pain_points", []))}

【评测维度】
1. 内容质量（权重20%）：内容是否有价值、有深度、逻辑清晰
2. 平台适配（权重18%）：是否符合{platform}的规则和调性
3. 吸引力（权重18%）：能否吸引用户点击和阅读，开头是否有吸引力
4. 转化力（权重16%）：能否引导用户采取行动，CTA是否明确
5. 原创性（权重14%）：内容是否有独特观点，不是简单的信息搬运
6. 情感共鸣（权重14%）：能否引起用户情感共鸣

【任务】
请输出JSON格式的评测结果，包含：
- scores：各维度得分（0-10分）
- total_score：加权总分
- strengths：内容亮点
- weaknesses：内容不足
- suggestions：具体的优化建议

示例输出格式：
{{
  "scores": {{
    "内容质量": 8.5,
    "平台适配": 7.8,
    "吸引力": 8.2,
    "转化力": 7.5,
    "原创性": 8.0,
    "情感共鸣": 8.3
  }},
  "total_score": 8.1,
  "strengths": ["开头有吸引力", "逻辑清晰"],
  "weaknesses": ["CTA不够明确", "缺少用户案例"],
  "suggestions": ["建议增加具体的用户案例", "结尾增加明确的行动指引"]
}}

请直接输出JSON，不要输出其他内容。"""
    return prompt

def parse_eval_response(response_text: str) -> Dict:
    try:
        start = response_text.find("{")
        end = response_text.rfind("}") + 1
        if start >= 0 and end > start:
            json_str = response_text[start:end]
            return json.loads(json_str)
    except Exception:
        pass
    
    return {
        "scores": {d["name"]: 0 for d in EVAL_DIMENSIONS},
        "total_score": 0,
        "strengths": [],
        "weaknesses": [],
        "suggestions": [],
    }

def evaluate_content(content: str, platform: str, product_info: dict) -> Dict:
    """评测内容质量"""
    prompt = build_eval_prompt(content, platform, product_info)
    response = _call_model(prompt)
    result = parse_eval_response(response)
    
    scores = result.get("scores", {})
    weighted_sum = sum(
        scores.get(d["name"], 0) * d["weight"]
        for d in EVAL_DIMENSIONS
    )
    result["total_score"] = round(weighted_sum, 1)
    
    return result

def build_optimize_prompt(content: str, eval_result: Dict, platform: str, product_info: dict) -> str:
    weaknesses = eval_result.get("weaknesses", [])
    suggestions = eval_result.get("suggestions", [])
    
    prompt = f"""你是一位资深的营销文案优化专家，请根据评测结果优化以下文案。

【原文案】
{content}

【评测结果】
总分：{eval_result.get("total_score", 0)}分
不足：{', '.join(weaknesses) if weaknesses else '暂无'}
建议：{', '.join(suggestions) if suggestions else '暂无'}

【发布平台】
{platform}

【产品信息】
产品名：{product_info.get("name", "")}
核心价值：{product_info.get("core_value", "")}
目标用户：{product_info.get("target", "")}
用户痛点：{', '.join(product_info.get("pain_points", []))}
核心功能：{', '.join(product_info.get("features", []))}

【任务】
请优化原文案，使其更好地解决上述不足。

要求：
1. 保留原文案的核心信息和结构
2. 针对性地解决评测指出的问题
3. 符合{platform}平台的规则和调性
4. 增强吸引力和转化力
5. 保持口语化、自然流畅
6. 直接输出优化后的文案，不要输出分析过程"""
    
    return prompt

def optimize_content(content: str, eval_result: Dict, platform: str, product_info: dict) -> Dict:
    """根据评测结果优化内容"""
    prompt = build_optimize_prompt(content, eval_result, platform, product_info)
    optimized = _call_model(prompt)
    
    return {
        "original": content,
        "optimized": optimized,
        "original_score": eval_result.get("total_score", 0),
        "optimization_notes": eval_result.get("suggestions", []),
    }

def auto_iterate_content(content: str, platform: str, product_info: dict, max_iterations: int = 3) -> Dict:
    """自动迭代优化内容"""
    iterations = []
    current_content = content
    current_score = 0
    
    for i in range(max_iterations):
        eval_result = evaluate_content(current_content, platform, product_info)
        current_score = eval_result.get("total_score", 0)
        
        iterations.append({
            "iteration": i + 1,
            "score": current_score,
            "eval_result": eval_result,
        })
        
        if current_score >= 9.0:
            break
        
        optimization = optimize_content(current_content, eval_result, platform, product_info)
        current_content = optimization.get("optimized", current_content)
    
    final_eval = evaluate_content(current_content, platform, product_info)
    
    return {
        "original": content,
        "final": current_content,
        "original_score": iterations[0]["score"] if iterations else 0,
        "final_score": final_eval.get("total_score", 0),
        "improvement": round(final_eval.get("total_score", 0) - (iterations[0]["score"] if iterations else 0), 1),
        "iterations": iterations,
        "final_eval": final_eval,
    }
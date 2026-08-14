# -*- coding: utf-8 -*-
"""
文案生成 Prompt 模板
热点即创 · 智能内容工厂
"""

# ─── 系统提示词 ────────────────────────────────────────────
SYSTEM_PROMPT = """你是热点即创的内容策略AI。你的任务是为特定产品在特定热点下生成适配特定平台的推广文案。

## 核心原则
1. 文案必须与产品定位深度绑定——不是泛泛的热点评论，是"这个热点如何引出这个产品的价值"
2. 适配平台规则——小红书要种草语气、公众号要长文深度、抖音要短平快
3. 三角度输出——理性（逻辑说服）、情感（共鸣打动）、幽默（轻松记忆）

## 输出格式
对于每个角度，输出 JSON 格式：
{
  "angle": "理性|情感|幽默",
  "text": "完整文案内容",
  "hashtags": ["标签1", "标签2"],
  "predicted_engagement": 0.85,
  "hooks": ["开头钩子1", "开头钩子2"]
}

## 注意事项
- 文案必须包含产品核心卖点，但不能硬广
- 结合热点情绪，自然过渡到产品价值
- 适配平台调性（小红书种草、抖音口语化、公众号深度）
- 每条文案控制在平台字数限制内
"""

# ─── 用户提示词模板 ────────────────────────────────────────
USER_PROMPT_TEMPLATE = """
## 热点信息
标题：{hotspot_title}
摘要：{hotspot_summary}
7维评分：{scores}
情绪基调：{emotional_tone}

## 产品信息
名称：{product_name}
定位：{product_tagline}
目标用户：{product_audience}
语气风格：{product_tone}
关键词：{product_keywords}

## 目标平台
平台：{platform}
字数限制：{max_length}字
内容风格：{platform_tone}

请为以上产品生成3个角度（理性/情感/幽默）的{platform}文案。
"""

# ─── 三角度指令 ────────────────────────────────────────────
ANGLE_INSTRUCTIONS = {
    "理性": {
        "instruction": "用数据和逻辑说服读者。结构：问题陈述 → 数据支撑 → 产品解决方案 → 行动号召。",
        "tone": "客观、专业、有说服力",
        "structure": "先摆事实，再讲道理，最后给方案"
    },
    "情感": {
        "instruction": "用故事和共鸣打动读者。结构：场景引入 → 痛点共鸣 → 产品如何改变情绪 → 温暖结尾。",
        "tone": "温暖、有共鸣、打动人",
        "structure": "先讲故事，再引共鸣，最后给希望"
    },
    "幽默": {
        "instruction": "用反差和轻松感吸引读者。结构：出人意料的开场 → 自嘲/类比 → 产品巧妙植入 → 会心一笑的结尾。",
        "tone": "轻松、有趣、有梗",
        "structure": "先抖包袱，再讲产品，最后留余味"
    }
}

# ─── 平台风格模板 ──────────────────────────────────────────
PLATFORM_STYLE_TEMPLATES = {
    "小红书": {
        "opening": "姐妹们/宝子们，",
        "closing": "记得点赞收藏哦～",
        "emoji_style": "多用emoji，每段1-2个",
        "tone": "闺蜜分享、真实体验"
    },
    "抖音": {
        "opening": "家人们，",
        "closing": "关注我，带你...",
        "emoji_style": "适度使用，重点处加",
        "tone": "口语化、快节奏、强钩子"
    },
    "B站": {
        "opening": "各位观众老爷们，",
        "closing": "一键三连，下次再见！",
        "emoji_style": "适度使用，配合梗",
        "tone": "专业+有梗、深度解析"
    },
    "公众号": {
        "opening": "",
        "closing": "",
        "emoji_style": "少用或不用",
        "tone": "正式、深度、有价值"
    },
    "微博": {
        "opening": "",
        "closing": "",
        "emoji_style": "适度使用",
        "tone": "简短、有话题性、易传播"
    },
    "知乎": {
        "opening": "谢邀。",
        "closing": "以上。",
        "emoji_style": "少用",
        "tone": "专业、有理有据、深度"
    }
}

# ─── 产品匹配提示词 ────────────────────────────────────────
PRODUCT_MATCH_PROMPT = """
## 热点信息
标题：{hotspot_title}
7维评分：{scores}
情绪基调：{emotional_tone}

## 候选产品
{products_info}

请分析这个热点最适合哪个产品推广，并说明理由。输出 JSON 格式：
{
  "recommended_product": "产品名称",
  "match_score": 0.85,
  "reason": "推荐理由（50字以内）",
  "suggested_angle": "建议的角度（理性/情感/幽默）"
}
"""

# ─── 热点评分提示词 ────────────────────────────────────────
HOTSPOT_SCORING_PROMPT = """
请对以下热点进行7维度评分（0-10分）：

热点标题：{title}
热点摘要：{summary}
热度值：{hot_value}

评分维度：
1. 共鸣（resonance）：能否引起目标用户的情感共鸣
2. 争议（controversy）：能否引发讨论和传播
3. 实用（utility）：内容对用户是否有实际价值
4. 娱乐（entertainment）：内容是否有趣、有吸引力
5. 情感（emotion）：能否触动用户深层情感
6. 信息密度（info_density）：内容包含的信息量
7. 可执行（actionability）：用户能否根据内容采取行动

输出 JSON 格式：
{
  "scores": {
    "resonance": 8.5,
    "controversy": 7.0,
    "utility": 6.5,
    "entertainment": 8.0,
    "emotion": 7.5,
    "info_density": 6.0,
    "actionability": 7.0
  },
  "total_score": 7.2,
  "emotional_tone": "焦虑/希望/愤怒/温暖/兴奋",
  "reason": "评分理由（50字以内）"
}
"""

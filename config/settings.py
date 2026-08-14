# -*- coding: utf-8 -*-
"""
全局配置文件
热点即创 · 智能内容工厂
"""

import os
from pathlib import Path

# ─── API 配置 ─────────────────────────────────────────────
DASHSCOPE_API_KEY = os.getenv("DASHSCOPE_API_KEY", "")
MODEL_PRIMARY = "qwen3.7-plus"
MODEL_FALLBACK = "qwen3.7-plus"
BASE_URL = os.getenv("BASE_URL", "https://dashscope.aliyuncs.com/compatible-mode/v1/responses")

# ─── 三款产品画像 ──────────────────────────────────────────
PRODUCTS = {
    "jielingqi": {
        "name": "解铃契",
        "tagline": "AI心理契约管理工具",
        "target_audience": "25-40岁职场人",
        "tone": "专业、温暖、有深度",
        "keywords": ["关系修复", "认知行为", "自我成长", "心理契约"],
        "category": "心理健康/自我提升",
        "slogan": "修复关系，从看见开始",
        "features": ["AI心理评估", "关系修复方案", "成长路径规划"],
        "pain_points": ["职场关系紧张", "自我认知模糊", "成长路径不清"]
    },
    "maoshangyouqian": {
        "name": "猫上有钱",
        "tagline": "萌宠+理财的游戏化App",
        "target_audience": "18-30岁年轻女性",
        "tone": "活泼、治愈、轻松",
        "keywords": ["理财入门", "萌宠养成", "积少成多", "游戏化"],
        "category": "生活方式/金融教育",
        "slogan": "养猫也能攒钱",
        "features": ["萌宠养成系统", "智能记账", "理财小游戏"],
        "pain_points": ["存不下钱", "理财太复杂", "生活压力大"]
    },
    "qingyuhongmao": {
        "name": "轻于鸿毛",
        "tagline": "数字遗产与生命回顾工具",
        "target_audience": "30-55岁成熟用户",
        "tone": "深沉、哲思、温暖",
        "keywords": ["生命意义", "数字记忆", "家庭传承", "数字遗产"],
        "category": "社会服务/生命教育",
        "slogan": "让爱留下，让记忆永存",
        "features": ["生命故事记录", "数字遗产管理", "家庭传承计划"],
        "pain_points": ["生命意义迷茫", "数字资产混乱", "家庭传承缺失"]
    }
}

# ─── 热点评分权重（7维）────────────────────────────────────
SCORING_WEIGHTS = {
    "resonance": 0.18,      # 共鸣
    "controversy": 0.14,    # 争议
    "utility": 0.16,        # 实用
    "entertainment": 0.12,   # 娱乐
    "emotion": 0.16,        # 情感
    "info_density": 0.12,   # 信息密度
    "actionability": 0.12   # 可执行
}

# ─── 6大平台配置 ──────────────────────────────────────────
PLATFORMS = {
    "小红书": {
        "max_length": 1000,
        "hashtag_limit": 10,
        "tone": "种草分享",
        "style": "真实体验+干货分享",
        "emoji": "🌸"
    },
    "抖音": {
        "max_length": 500,
        "hashtag_limit": 5,
        "tone": "快节奏口语",
        "style": "短平快+强钩子",
        "emoji": "🎵"
    },
    "B站": {
        "max_length": 2000,
        "hashtag_limit": 8,
        "tone": "深度解析",
        "style": "专业+有梗",
        "emoji": "📺"
    },
    "公众号": {
        "max_length": 3000,
        "hashtag_limit": 0,
        "tone": "正式长文",
        "style": "深度+价值",
        "emoji": "📱"
    },
    "微博": {
        "max_length": 140,
        "hashtag_limit": 3,
        "tone": "话题引爆",
        "style": "简短+有话题性",
        "emoji": "🔥"
    },
    "知乎": {
        "max_length": 5000,
        "hashtag_limit": 0,
        "tone": "专业问答",
        "style": "专业+有理有据",
        "emoji": "💡"
    }
}

# ─── 三角度文案配置 ────────────────────────────────────────
ANGLES = {
    "理性": {
        "description": "用数据和逻辑说服读者",
        "structure": "问题陈述 → 数据支撑 → 产品解决方案 → 行动号召",
        "tone": "客观、专业、有说服力"
    },
    "情感": {
        "description": "用故事和共鸣打动读者",
        "structure": "场景引入 → 痛点共鸣 → 产品如何改变情绪 → 温暖结尾",
        "tone": "温暖、有共鸣、打动人"
    },
    "幽默": {
        "description": "用反差和轻松感吸引读者",
        "structure": "出人意料的开场 → 自嘲/类比 → 产品巧妙植入 → 会心一笑的结尾",
        "tone": "轻松、有趣、有梗"
    }
}

# ─── 缓存配置 ──────────────────────────────────────────────
CACHE_TTL_HOTSPOTS = 300  # 热点数据缓存5分钟
CACHE_TTL_COPY = 60       # 文案生成缓存1分钟

# ─── 项目路径 ──────────────────────────────────────────────
PROJECT_ROOT = Path(__file__).parent.parent
CONFIG_DIR = PROJECT_ROOT / "config"
PROMPTS_DIR = PROJECT_ROOT / "prompts"
PAGES_DIR = PROJECT_ROOT / "pages"

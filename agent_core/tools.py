# -*- coding: utf-8 -*-
"""
Agent工具集模块
将现有的crawler/matcher/copywriter/ai_self_eval/publisher函数
包装为LangGraph @tool装饰器格式，供LLM自主调用
每个tool的docstring会作为工具描述传给LLM，LLM根据描述决定何时调用
"""
from langchain_core.tools import tool                    # LangChain工具装饰器
from crawler import fetch_all_hotspots                   # 热点爬取
from matcher import match_hotspot_to_products            # 热点-产品匹配
from hotspot_scorer import score_hotspot                 # 热点7维评分
from copywriter import generate_all_copies               # 文案生成
from ai_self_eval import evaluate_content, optimize_content  # 自评+优化
from publisher import publish_post                       # 发布
from .config_manager import get_products                 # 产品配置


@tool
def fetch_hotspots() -> dict:
    """抓取今日全平台热点榜单，返回微博/知乎/百度/抖音/头条的热点词列表，每次调用获取最新20条"""
    raw = fetch_all_hotspots()                           # 调用爬虫获取全平台热点
    items = raw.get("items", [])[:20]                    # 截取前20条
    return {"items": items, "total": len(items)}         # 返回热点列表


@tool
def match_products(hotspot_keyword: str) -> dict:
    """将热点词与所有产品做匹配度计算，返回各产品的匹配分数和命中关键词，用于决定热点属于哪个产品"""
    return match_hotspot_to_products(hotspot_keyword)    # 调用匹配函数


@tool
def score_hotspot_tool(hotspot_keyword: str, product_id: str) -> dict:
    """对热点词进行7维评分（共鸣/争议/实用/娱乐/情感/信息密度/可执行），返回总分和各维度分数，分数>60才值得追"""
    products = get_products()                            # 获取当前产品配置
    product = products.get(product_id, {})               # 取目标产品画像
    return score_hotspot(hotspot_keyword, product)       # 调用评分函数


@tool
def generate_copy(hotspot_keyword: str, product_id: str, platform_id: str, hot_value: int = 0) -> dict:
    """基于热点词+产品画像+平台调性，生成符合平台规范的推广文案，需指定热点词、产品ID和平台ID"""
    copies = generate_all_copies(hotspot_keyword, product_id, hot_value, [platform_id])  # 生成文案
    return copies                                        # 返回文案结果


@tool
def evaluate_content_tool(content: str, platform_id: str, product_id: str) -> dict:
    """对生成文案进行6维自评（内容质量/平台适配/吸引力/转化力/原创性/情感共鸣），返回总分和各维度评分及改进建议"""
    products = get_products()                            # 获取产品配置
    product = products.get(product_id, {})               # 取产品画像
    # 平台ID到中文名映射
    platform_map = {
        "xiaohongshu": "小红书", "douyin": "抖音", "weibo": "微博",
        "zhihu": "知乎", "wechat_mp": "微信公众号", "jichuang": "即创平台",
    }
    platform_name = platform_map.get(platform_id, platform_id)  # 转中文名
    return evaluate_content(content, platform_name, product)    # 调用自评函数


@tool
def optimize_content_tool(content: str, eval_result: dict, platform_id: str, product_id: str) -> dict:
    """根据自评结果优化文案，补足薄弱维度，返回优化后的新文案"""
    products = get_products()                            # 获取产品配置
    product = products.get(product_id, {})               # 取产品画像
    platform_map = {
        "xiaohongshu": "小红书", "douyin": "抖音", "weibo": "微博",
        "zhihu": "知乎", "wechat_mp": "微信公众号", "jichuang": "即创平台",
    }
    platform_name = platform_map.get(platform_id, platform_id)  # 转中文名
    return optimize_content(content, eval_result, platform_name, product)  # 调用优化函数


@tool
def publish_content(content: str, platform_id: str, title: str = "") -> dict:
    """将文案发布到指定平台，需已登录该平台（复用cookie），返回发布结果。发布前请确认文案已通过自评"""
    post = {"content": content, "platform_id": platform_id, "title": title}  # 构造发布参数
    return publish_post(post)                            # 调用发布函数


# 所有工具列表，供graph.py中bind_tools使用
ALL_TOOLS = [
    fetch_hotspots,                                      # 热点抓取
    match_products,                                      # 产品匹配
    score_hotspot_tool,                                  # 热点评分
    generate_copy,                                       # 文案生成
    evaluate_content_tool,                               # 文案自评
    optimize_content_tool,                               # 文案优化
    publish_content,                                     # 内容发布
]

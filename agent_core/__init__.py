# -*- coding: utf-8 -*-
"""
agent_core包入口
对外暴露核心函数：构建Agent图、运行Agent、配置管理
"""
from .graph import build_agent_graph, run_agent, run_agent_stream  # Agent图构建和运行
from .config_manager import (                            # 配置管理
    load_config, save_config,                            # 加载/保存配置
    get_products, get_product,                           # 获取产品
    add_product, update_product, delete_product,         # 产品增删改
    get_api_key, get_model, get_base_url,                # API配置
    update_api_config, get_config_summary,               # 配置更新和摘要
)

__all__ = [
    "build_agent_graph", "run_agent", "run_agent_stream",  # Agent运行
    "load_config", "save_config",                        # 配置文件
    "get_products", "get_product",                       # 产品读取
    "add_product", "update_product", "delete_product",   # 产品管理
    "get_api_key", "get_model", "get_base_url",          # API配置
    "update_api_config", "get_config_summary",           # 配置更新
]

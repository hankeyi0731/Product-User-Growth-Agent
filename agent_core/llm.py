# -*- coding: utf-8 -*-
"""
LLM统一入口模块
使用ChatOpenAI连接DashScope OpenAI兼容端点
支持function calling（tool_use），供LangGraph Agent使用
"""
from langchain_openai import ChatOpenAI                  # LangChain的OpenAI兼容客户端
from .config_manager import get_api_key, get_base_url, get_model, get_temperature  # 配置读取


def get_llm(temperature: float = None) -> ChatOpenAI:
    """
    创建并返回ChatOpenAI实例
    配置从config_manager读取（用户可在/agent/settings页面修改）
    - model: 当前模型（默认qwen3.5-ocr，用户可切换）
    - api_key: 从配置文件或.env读取
    - base_url: DashScope OpenAI兼容端点
    - streaming: 启用流式输出，前端可实时展示Agent思考过程
    """
    llm = ChatOpenAI(
        model=get_model(),                               # 模型名称
        api_key=get_api_key(),                           # API密钥
        base_url=get_base_url(),                         # OpenAI兼容端点URL
        temperature=temperature or get_temperature(),    # 温度参数
        streaming=True,                                  # 启用流式输出
    )
    return llm                                           # 返回LLM实例

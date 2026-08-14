# -*- coding: utf-8 -*-
"""
Agent状态定义模块
使用TypedDict定义AgentState，贯穿整个LangGraph工作流
messages字段使用add_messages reducer，自动累加消息历史
"""
from typing import TypedDict, List, Dict, Any, Annotated  # 类型注解
from langgraph.graph.message import add_messages          # 消息累加reducer


class AgentState(TypedDict):
    """
    Agent状态定义
    每个字段在LangGraph节点间传递和更新
    """
    messages: Annotated[List, add_messages]              # 消息历史（自动累加，含Human/AI/Tool消息）
    user_goal: str                                       # 用户任务目标（自然语言）
    product_id: str                                      # 目标产品ID（如jielingqi）
    platform_ids: List[str]                              # 目标平台列表（如["xiaohongshu","douyin"]）
    plan: List[str]                                      # 任务规划步骤（LLM拆解的子任务）
    current_step: int                                    # 当前执行步骤索引
    intermediate_results: List[Dict[str, Any]]           # 中间结果（每步工具调用的返回）
    final_result: Dict[str, Any]                         # 最终结果（文案+评分+发布状态）
    iteration: int                                       # 当前迭代次数
    max_iterations: int                                  # 最大迭代次数（防止无限循环）

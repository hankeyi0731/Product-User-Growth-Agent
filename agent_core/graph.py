# -*- coding: utf-8 -*-
"""
LangGraph Agent编排模块
使用StateGraph构建ReAct循环：LLM决策 → 执行工具 → 观察结果 → 再决策
满足参赛手册8.2 Agent应用闭环要求：
1.任务输入 2.意图理解 3.任务规划 4.能力调用 5.结果交付 6.验证反馈 7.安全边界
"""
import json                                              # JSON处理
from langgraph.graph import StateGraph, END              # 状态图和结束节点
from langgraph.prebuilt import ToolNode                  # 预置工具执行节点
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage  # 消息类型
from .state import AgentState                            # Agent状态定义
from .llm import get_llm                                 # LLM工厂函数
from .tools import ALL_TOOLS                             # 工具列表
from .config_manager import get_products, get_max_iterations  # 配置


def _build_system_prompt() -> str:
    """构建Agent系统提示词，包含产品信息、工作流程和合规边界"""
    products = get_products()                            # 获取所有产品
    # 构建产品列表描述
    product_lines = []                                   # 产品描述行列表
    for pid, p in products.items():                      # 遍历产品
        name = p.get("name", pid)                        # 产品名
        tagline = p.get("tagline", p.get("core_value", ""))  # 标语
        audience = p.get("target_audience", p.get("target", ""))  # 目标用户
        product_lines.append(f"- {name}（ID: {pid}）: {tagline}，目标用户: {audience}")  # 拼接描述
    product_list = "\n".join(product_lines)              # 合并为字符串

    return f"""你是「产品用户增长Agent」，一个基于LangGraph的智能体，负责为App产品自动化完成用户增长任务。

【可用产品】
{product_list}

【核心工作流程（ReAct循环）】
1. 调用 fetch_hotspots 抓取今日全平台热点
2. 对热点调用 match_products 匹配产品，挑选匹配度最高的组合
3. 调用 score_hotspot_tool 对热点评分，筛选分数>60的
4. 调用 generate_copy 生成文案（需指定热点词、产品ID、平台ID）
5. 调用 evaluate_content_tool 自评文案质量（6维评分）
6. 若自评分数<80，调用 optimize_content_tool 优化文案
7. 确认质量达标后调用 publish_content 发布到目标平台

【平台ID对照】
- xiaohongshu: 小红书
- douyin: 抖音
- weibo: 微博
- zhihu: 知乎
- wechat_mp: 微信公众号

【合规边界（重要——参赛手册9.3要求）】
- 涉及金融/理财/资产传承内容时，必须在文案末尾附加风险提示："⚠️ 本内容不构成投资建议或法律意见，仅供参考"
- 涉及心理健康内容时，必须附加："如有需要请寻求专业心理咨询师帮助"
- 不得替代专业机构、教师、金融机构或主管部门的最终判断
- 所有内容须遵守各平台发布规范，避免违规内容
- 发布前必须有自评分数作为质量依据

【工作规则】
- 每步只调一个工具，观察结果后再决定下一步（ReAct模式）
- 优先处理匹配度高、评分高的热点
- 生成文案后必须自评，自评分数<80必须优化
- 发布前确认文案质量达标（自评分数≥80）
- 最终输出应包含：热点词、匹配产品、文案内容、自评分数、发布状态
"""


def build_agent_graph():
    """构建并编译LangGraph Agent工作流，返回可执行的compiled graph"""
    llm = get_llm()                                      # 创建LLM实例
    llm_with_tools = llm.bind_tools(ALL_TOOLS)           # 绑定工具（让LLM能自主选择调用）
    tool_node = ToolNode(ALL_TOOLS)                      # 创建工具执行节点

    def agent_node(state: AgentState):
        """Agent主节点：调用LLM进行推理和工具选择"""
        messages = state["messages"]                     # 获取消息历史
        # 确保有系统提示词（只在首次调用时添加）
        if not any(isinstance(m, SystemMessage) for m in messages):
            messages = [SystemMessage(content=_build_system_prompt())] + messages
        # 调用LLM（LLM会决定是否调用工具）
        response = llm_with_tools.invoke(messages)
        return {"messages": [response]}                  # 返回新消息（自动累加到messages）

    def should_continue(state: AgentState):
        """条件路由：判断LLM是否要调用工具，还是已经完成任务"""
        last_message = state["messages"][-1]             # 取最后一条消息
        # 如果LLM返回了tool_calls，则路由到工具节点
        if isinstance(last_message, AIMessage) and last_message.tool_calls:
            return "tools"                               # 去执行工具
        return END                                       # 否则结束（LLM给出最终答复）

    # ── 构建状态图 ──
    workflow = StateGraph(AgentState)                    # 创建状态图
    workflow.add_node("agent", agent_node)               # 添加Agent节点
    workflow.add_node("tools", tool_node)                # 添加工具节点
    workflow.set_entry_point("agent")                    # 设置入口为agent节点
    # 条件边：agent节点根据should_continue决定去tools还是END
    workflow.add_conditional_edges("agent", should_continue, {"tools": "tools", END: END})
    # 工具执行完毕后回到agent节点（ReAct循环）
    workflow.add_edge("tools", "agent")

    return workflow.compile()                            # 编译并返回可执行图


def run_agent(user_goal: str, product_id: str = "", platform_ids: list = None) -> dict:
    """
    运行Agent（同步模式）
    参数：
    - user_goal: 用户自然语言任务目标（如"帮解铃契做一次小红书推广"）
    - product_id: 指定产品ID（可选，LLM也可自行判断）
    - platform_ids: 指定平台列表（可选）
    返回：包含messages和final_result的完整状态
    """
    app = build_agent_graph()                            # 构建Agent图
    initial_state = {
        "messages": [HumanMessage(content=user_goal)],   # 用户输入作为首条消息
        "user_goal": user_goal,                          # 任务目标
        "product_id": product_id,                        # 产品ID
        "platform_ids": platform_ids or [],              # 平台列表
        "plan": [],                                      # 任务规划（LLM自行生成）
        "current_step": 0,                               # 当前步骤
        "intermediate_results": [],                      # 中间结果
        "final_result": {},                              # 最终结果
        "iteration": 0,                                  # 迭代计数
        "max_iterations": get_max_iterations(),          # 最大迭代次数
    }
    return app.invoke(initial_state)                     # 执行并返回结果


def run_agent_stream(user_goal: str, product_id: str = "", platform_ids: list = None):
    """
    运行Agent（流式模式）
    每个节点的输出会逐步yield，前端可实时展示Agent思考过程
    满足参赛手册8.3"输出内容应能解释依据、来源或处理逻辑"
    """
    app = build_agent_graph()                            # 构建Agent图
    initial_state = {
        "messages": [HumanMessage(content=user_goal)],   # 用户输入
        "user_goal": user_goal,                          # 任务目标
        "product_id": product_id,                        # 产品ID
        "platform_ids": platform_ids or [],              # 平台列表
        "plan": [],                                      # 任务规划
        "current_step": 0,                               # 当前步骤
        "intermediate_results": [],                      # 中间结果
        "final_result": {},                              # 最终结果
        "iteration": 0,                                  # 迭代计数
        "max_iterations": get_max_iterations(),          # 最大迭代
    }
    # stream模式：每个节点执行完毕后yield当前状态
    for output in app.stream(initial_state):             # 逐步输出
        yield output                                     # yield每个步骤的结果

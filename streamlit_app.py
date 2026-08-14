"""
热点即创 · 智能内容工厂
Streamlit Demo 主入口
"""

import streamlit as st
from config.settings import PRODUCTS

# 页面配置
st.set_page_config(
    page_title="热点即创 · 智能内容工厂",
    page_icon="🔥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 侧边栏 - 产品选择
st.sidebar.title("⚡ 热点即创")
st.sidebar.caption("热点×产品的智能内容工厂")

# 产品选择器
product_names = {v["name"]: k for k, v in PRODUCTS.items()}
selected_product_name = st.sidebar.selectbox(
    "选择你要推广的产品",
    options=list(product_names.keys()),
    index=0
)
selected_product_key = product_names[selected_product_name]

# 存入 session_state
st.session_state["selected_product"] = selected_product_name
st.session_state["product_key"] = selected_product_key
st.session_state["product_info"] = PRODUCTS[selected_product_key]

# 页面路由
page = st.sidebar.radio(
    "功能导航",
    ["🔥 热点排行榜", "📊 热点详情", "📝 文案生成", "📅 内容日历"],
    label_visibility="collapsed"
)

# 路由到对应页面
if page == "🔥 热点排行榜":
    exec(open("pages/1_home.py").read())
elif page == "📊 热点详情":
    exec(open("pages/2_detail.py").read())
elif page == "📝 文案生成":
    exec(open("pages/3_copywriting.py").read())
elif page == "📅 内容日历":
    exec(open("pages/4_calendar.py").read())

# 底部信息
st.sidebar.divider()
st.sidebar.caption("v1.0.0 | 初赛 Demo")
st.sidebar.caption("🎯 定位：热点×产品的智能内容工厂")

"""
热点排行榜页面
展示实时热点数据，支持点击查看7维评分
"""

import streamlit as st
import pandas as pd
from datetime import datetime
from crawler import fetch_all_hotspots
from matcher import analyze_hotspots

st.title("🔥 今日热点排行榜")
st.caption(f"更新时间：{datetime.now().strftime('%Y-%m-%d %H:%M')}")

# 获取热点数据
@st.cache_data(ttl=300)
def load_hotspots():
    """加载热点数据，5分钟缓存"""
    try:
        raw_data = fetch_all_hotspots()
        items = raw_data.get("items", [])
        analyzed = analyze_hotspots(items)
        return analyzed
    except Exception as e:
        st.error(f"加载热点数据失败：{e}")
        return []

# 加载数据
with st.spinner("正在加载热点数据..."):
    hotspots = load_hotspots()

if not hotspots:
    st.warning("暂无热点数据，请稍后刷新")
    st.stop()

# 数据框转换
df = pd.DataFrame(hotspots)

# 按热度排序
if "hot_value" in df.columns:
    df = df.sort_values("hot_value", ascending=False)

# 添加排名
df.insert(0, "rank", range(1, len(df) + 1))

# 显示统计
col1, col2, col3 = st.columns(3)
with col1:
    st.metric("热点总数", len(df))
with col2:
    st.metric("平台数量", df["platform"].nunique() if "platform" in df.columns else 0)
with col3:
    avg_score = df["match_score"].mean() if "match_score" in df.columns else 0
    st.metric("平均匹配度", f"{avg_score:.1f}")

st.divider()

# 热点列表
st.subheader("📊 热点详情")

# 选择热点
hotspot_options = [f"{row['rank']}. {row['keyword']} ({row['platform']})" for _, row in df.iterrows()]
selected_idx = st.selectbox(
    "选择热点查看7维评分",
    options=range(len(hotspot_options)),
    format_func=lambda x: hotspot_options[x]
)

if selected_idx is not None:
    selected_hotspot = df.iloc[selected_idx].to_dict()
    st.session_state["selected_hotspot"] = selected_hotspot
    
    # 显示热点信息
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown(f"### {selected_hotspot['keyword']}")
        st.markdown(f"**平台**：{selected_hotspot.get('platform', '未知')}")
        if "hot_value" in selected_hotspot:
            st.markdown(f"**热度值**：{selected_hotspot['hot_value']:,}")
        if "category" in selected_hotspot:
            st.markdown(f"**分类**：{selected_hotspot['category']}")
    
    with col2:
        if "match_score" in selected_hotspot:
            st.metric("产品匹配度", f"{selected_hotspot['match_score']:.1f}")
        if "best_match_product" in selected_hotspot:
            st.markdown(f"**最佳匹配**：{selected_hotspot['best_match_product']}")
    
    # 跳转到详情页
    if st.button("📊 查看7维评分详情", type="primary"):
        st.switch_page("pages/2_detail.py")

# 刷新按钮
if st.button("🔄 刷新热点数据"):
    st.cache_data.clear()
    st.rerun()

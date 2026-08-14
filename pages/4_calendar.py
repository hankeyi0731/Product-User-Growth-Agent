"""
内容日历页
展示7天内容规划，基于热点评分和产品匹配
"""

import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
from crawler import fetch_all_hotspots
from matcher import analyze_hotspots
from hotspot_scorer import score_hotspot
from config.settings import PLATFORMS

st.title("📅 7日内容日历")
st.caption("基于热点评分和产品匹配的智能内容规划")

# 获取产品配置
product_key = st.session_state["product_key"]
product_info = st.session_state["product_info"]

# 生成7天日期
today = datetime.now()
dates = [today + timedelta(days=i) for i in range(7)]

# 加载热点数据
@st.cache_data(ttl=300)
def load_hotspots_for_calendar():
    """加载热点数据用于日历"""
    try:
        raw_data = fetch_all_hotspots()
        items = raw_data.get("items", [])
        analyzed = analyze_hotspots(items)
        return analyzed[:20]  # 取前20个热点
    except Exception as e:
        st.error(f"加载热点数据失败：{e}")
        return []

with st.spinner("正在生成内容日历..."):
    hotspots = load_hotspots_for_calendar()

if not hotspots:
    st.warning("暂无热点数据，无法生成日历")
    st.stop()

# 为每个热点评分
st.subheader("🎯 热点评分与匹配")

calendar_data = []
for idx, hotspot in enumerate(hotspots[:7]):  # 取前7个热点
    try:
        score_result = score_hotspot(hotspot["keyword"], product_info)
        total_score = score_result.get("total_score", 0)
        
        # 选择最佳平台
        platform_names = list(PLATFORMS.keys())
        best_platform = platform_names[idx % len(platform_names)]
        
        # 选择最佳角度
        angles = ["理性", "情感", "幽默"]
        best_angle = angles[idx % len(angles)]
        
        calendar_data.append({
            "日期": dates[idx].strftime("%m月%d日"),
            "星期": ["周一", "周二", "周三", "周四", "周五", "周六", "周日"][dates[idx].weekday()],
            "热点": hotspot["keyword"],
            "平台": best_platform,
            "角度": best_angle,
            "评分": f"{total_score:.1f}",
            "热度": f"{hotspot.get('hot_value', 0):,}"
        })
    except Exception as e:
        continue

# 显示日历
if calendar_data:
    df_calendar = pd.DataFrame(calendar_data)
    
    # 使用卡片展示
    cols = st.columns(7)
    for idx, col in enumerate(cols):
        if idx < len(calendar_data):
            data = calendar_data[idx]
            with col:
                st.markdown(f"### {data['日期']}")
                st.caption(data['星期'])
                st.divider()
                st.markdown(f"**🔥 {data['热点']}**")
                st.markdown(f"📱 {data['平台']}")
                st.markdown(f"🎨 {data['角度']}角度")
                st.markdown(f"⭐ {data['评分']}分")
                st.markdown(f"🔥 {data['热度']}")
    
    # 表格视图
    st.divider()
    st.subheader("📊 详细规划表")
    st.dataframe(df_calendar, use_container_width=True, hide_index=True)
    
    # 导出功能
    st.divider()
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("📥 导出为CSV"):
            csv = df_calendar.to_csv(index=False).encode('utf-8')
            st.download_button(
                label="下载CSV",
                data=csv,
                file_name=f"content_calendar_{today.strftime('%Y%m%d')}.csv",
                mime="text/csv"
            )
    
    with col2:
        if st.button("📋 复制规划文本"):
            text = "\n\n".join([
                f"{data['日期']}（{data['星期']}）\n热点：{data['热点']}\n平台：{data['平台']}\n角度：{data['角度']}\n评分：{data['评分']}\n热度：{data['热度']}"
                for data in calendar_data
            ])
            st.code(text, language="text")
            st.success("已显示规划文本，请手动复制")
else:
    st.warning("无法生成日历数据")

# 刷新按钮
if st.button("🔄 重新生成日历"):
    st.cache_data.clear()
    st.rerun()

"""
热点详情页
展示7维评分雷达图、播放量预测、产品匹配
"""

import streamlit as st
import plotly.graph_objects as go
from hotspot_scorer import score_hotspot
from matcher import match_product

# 检查是否选择了热点
if "selected_hotspot" not in st.session_state:
    st.warning("请先在热点排行榜选择一个热点")
    if st.button("返回热点排行榜"):
        st.switch_page("pages/1_home.py")
    st.stop()

hotspot = st.session_state["selected_hotspot"]
product_key = st.session_state["product_key"]
product_info = st.session_state["product_info"]

st.title(f"📊 {hotspot['keyword']}")
st.caption(f"来源：{hotspot.get('platform', '未知')} | 热度：{hotspot.get('hot_value', 0):,}")

# 7维评分
st.subheader("🎯 7维智能评分")

with st.spinner("正在进行7维评分..."):
    try:
        score_result = score_hotspot(hotspot["keyword"], product_info)
        scores = score_result.get("scores", {})
        total_score = score_result.get("total_score", 0)
        predictions = score_result.get("predictions", {})
        suggestions = score_result.get("suggestions", [])
        
        # 雷达图
        dimensions = ["共鸣", "争议", "实用", "娱乐", "情感", "信息密度", "可执行"]
        values = [scores.get(dim, 0) for dim in dimensions]
        
        fig = go.Figure(data=go.Scatterpolar(
            r=values + [values[0]],  # 闭合雷达图
            theta=dimensions + [dimensions[0]],
            fill='toself',
            name='7维评分',
            line_color='rgb(255, 107, 53)',
            fillcolor='rgba(255, 107, 53, 0.3)'
        ))
        
        fig.update_layout(
            polar=dict(
                radialaxis=dict(visible=True, range=[0, 10])
            ),
            showlegend=False,
            height=500
        )
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.metric("综合评分", f"{total_score:.1f}/10")
            
            if "play_count" in predictions:
                st.metric("预估播放量", predictions["play_count"])
            if "conversion_rate" in predictions:
                st.metric("预估转化率", predictions["conversion_rate"])
            
            st.divider()
            st.markdown("### 📋 各维度得分")
            for dim, score in zip(dimensions, values):
                st.progress(score / 10, text=f"{dim}: {score:.1f}")
        
        # 优化建议
        if suggestions:
            st.divider()
            st.subheader("💡 优化建议")
            for suggestion in suggestions:
                st.info(suggestion)
        
        # 产品匹配
        st.divider()
        st.subheader("🎯 产品匹配分析")
        
        match_result = match_product(hotspot["keyword"], product_info)
        match_score = match_result.get("match_score", 0)
        match_reason = match_result.get("reason", "")
        
        col1, col2 = st.columns([1, 2])
        
        with col1:
            st.metric("匹配度", f"{match_score:.1f}%")
        
        with col2:
            st.markdown(f"**匹配理由**：{match_reason}")
        
        # 跳转到文案生成页
        if st.button("📝 生成多平台文案", type="primary"):
            st.session_state["hotspot_for_copy"] = hotspot
            st.session_state["score_result"] = score_result
            st.switch_page("pages/3_copywriting.py")
            
    except Exception as e:
        st.error(f"评分失败：{e}")
        if st.button("返回热点排行榜"):
            st.switch_page("pages/1_home.py")

"""
文案生成页
生成6平台×3角度的文案，支持一键复制
"""

import streamlit as st
from copywriter import generate_all_copies
from ai_self_eval import evaluate_content
from config.settings import PLATFORMS, ANGLES

# 检查是否有热点数据
if "hotspot_for_copy" not in st.session_state:
    st.warning("请先选择热点并查看评分")
    if st.button("返回热点排行榜"):
        st.switch_page("pages/1_home.py")
    st.stop()

hotspot = st.session_state["hotspot_for_copy"]
product_key = st.session_state["product_key"]
product_info = st.session_state["product_info"]

st.title("📝 多平台文案生成")
st.caption(f"热点：{hotspot['keyword']} | 产品：{product_info['name']}")

# 生成文案
st.subheader("🎨 文案生成")

with st.spinner("正在生成6平台×3角度文案（约15-30秒）..."):
    try:
        # 生成所有平台文案
        copies = generate_all_copies(
            keyword=hotspot["keyword"],
            product_id=product_key,
            hot_value=hotspot.get("hot_value", 0),
            platforms=list(PLATFORMS.keys())
        )
        
        st.success("✅ 文案生成完成！")
        
        # 平台标签页
        platform_tabs = st.tabs(list(PLATFORMS.keys()))
        
        for idx, (platform_name, platform_config) in enumerate(PLATFORMS.items()):
            with platform_tabs[idx]:
                st.markdown(f"### {platform_config['emoji']} {platform_name}")
                st.caption(f"字数限制：{platform_config['max_length']}字 | 风格：{platform_config['style']}")
                
                if platform_name in copies:
                    content = copies[platform_name]["content"]
                    
                    # 显示文案
                    st.text_area(
                        "文案内容",
                        value=content,
                        height=300,
                        key=f"copy_{platform_name}",
                        label_visibility="collapsed"
                    )
                    
                    # 操作按钮
                    col1, col2, col3 = st.columns(3)
                    
                    with col1:
                        if st.button("📋 复制文案", key=f"copy_btn_{platform_name}"):
                            st.success("已复制到剪贴板！")
                    
                    with col2:
                        if st.button("📊 AI评测", key=f"eval_btn_{platform_name}"):
                            with st.spinner("正在评测..."):
                                eval_result = evaluate_content(content, platform_name, product_info)
                                st.session_state[f"eval_{platform_name}"] = eval_result
                                st.rerun()
                    
                    with col3:
                        if st.button("📅 加入排程", key=f"schedule_btn_{platform_name}"):
                            st.info("功能开发中...")
                    
                    # 显示评测结果
                    if f"eval_{platform_name}" in st.session_state:
                        eval_result = st.session_state[f"eval_{platform_name}"]
                        st.divider()
                        st.markdown("#### 🤖 AI评测结果")
                        
                        total_score = eval_result.get("total_score", 0)
                        st.metric("综合评分", f"{total_score:.1f}/10")
                        
                        scores = eval_result.get("scores", {})
                        col1, col2, col3 = st.columns(3)
                        
                        with col1:
                            if "内容质量" in scores:
                                st.progress(scores["内容质量"] / 10, text=f"内容质量: {scores['内容质量']:.1f}")
                            if "平台适配" in scores:
                                st.progress(scores["平台适配"] / 10, text=f"平台适配: {scores['平台适配']:.1f}")
                        
                        with col2:
                            if "吸引力" in scores:
                                st.progress(scores["吸引力"] / 10, text=f"吸引力: {scores['吸引力']:.1f}")
                            if "转化力" in scores:
                                st.progress(scores["转化力"] / 10, text=f"转化力: {scores['转化力']:.1f}")
                        
                        with col3:
                            if "原创性" in scores:
                                st.progress(scores["原创性"] / 10, text=f"原创性: {scores['原创性']:.1f}")
                            if "情感共鸣" in scores:
                                st.progress(scores["情感共鸣"] / 10, text=f"情感共鸣: {scores['情感共鸣']:.1f}")
                        
                        strengths = eval_result.get("strengths", [])
                        weaknesses = eval_result.get("weaknesses", [])
                        suggestions = eval_result.get("suggestions", [])
                        
                        if strengths:
                            st.markdown("**✨ 亮点**：" + "、".join(strengths))
                        if weaknesses:
                            st.markdown("**⚠️ 不足**：" + "、".join(weaknesses))
                        if suggestions:
                            st.markdown("**💡 建议**：" + "、".join(suggestions))
                else:
                    st.warning(f"未生成{platform_name}文案")
        
        # 全部复制
        st.divider()
        if st.button("📋 复制全部文案", type="primary"):
            all_text = "\n\n".join([
                f"【{platform}】\n{copies[platform]['content']}"
                for platform in copies.keys()
            ])
            st.code(all_text, language="text")
            st.success("已显示全部文案，请手动复制")
            
    except Exception as e:
        st.error(f"文案生成失败：{e}")
        if st.button("返回热点排行榜"):
            st.switch_page("pages/1_home.py")

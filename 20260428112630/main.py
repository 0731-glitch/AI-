# AI求职与职业发展助手 - Streamlit主应用
"""
主应用入口文件
基于Streamlit构建的可交互求职辅助系统

功能模块：
1. 简历上传与解析
2. 岗位知识库与匹配
3. 简历优化建议
4. 模拟面试题生成
5. 职业发展路线规划
"""

import streamlit as st
import json
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from config import StreamlitConfig
from engine.agent import agent
from engine.llm_client import LLMClient
from skills.resume_parser import resume_parser, extract_resume_text
from skills.skill_matcher import skill_matcher, load_jobs_database, get_default_jobs
from skills.resume_optimizer import resume_optimizer
from skills.interview_preparer import interview_preparer
from skills.career_planner import career_planner

# 页面配置
st.set_page_config(
    page_title=StreamlitConfig.PAGE_TITLE,
    page_icon=StreamlitConfig.PAGE_ICON,
    layout=StreamlitConfig.LAYOUT
)

# 自定义CSS样式
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        padding: 1rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        text-align: center;
        margin-bottom: 2rem;
    }
    .skill-card {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
        margin: 0.5rem 0;
    }
    .result-box {
        background-color: #e8f4f8;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 1rem 0;
    }
    .highlight {
        color: #1f77b4;
        font-weight: bold;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 24px;
    }
    .stTabs [data-baseweb="tab"] {
        padding: 10px 20px;
    }
</style>
""", unsafe_allow_html=True)


def init_session_state():
    """初始化会话状态"""
    if 'resume_info' not in st.session_state:
        st.session_state.resume_info = None
    if 'selected_job' not in st.session_state:
        st.session_state.selected_job = None
    if 'match_results' not in st.session_state:
        st.session_state.match_results = None


def render_header():
    """渲染页面头部"""
    st.markdown('<h1 class="main-header">🎯 AI求职与职业发展助手</h1>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">围绕"岗位分析-简历优化-人岗匹配-职业规划"的完整求职流程闭环</p>', unsafe_allow_html=True)


def render_sidebar():
    """渲染侧边栏"""
    with st.sidebar:
        st.header("📋 功能导航")
        
        # 功能选择
        selected_function = st.radio(
            "选择功能模块",
            [
                "📄 简历上传与解析",
                "🔍 岗位匹配分析",
                "✨ 简历优化建议",
                "🎯 模拟面试准备",
                "📈 职业发展规划",
                "ℹ️ 关于系统"
            ],
            index=0
        )
        
        st.divider()
        
        # 状态显示
        st.subheader("📊 当前状态")
        if st.session_state.resume_info:
            st.success(f"✅ 简历已解析: {st.session_state.resume_info.get('name', '未知')}")
            st.info(f"技能数量: {len(st.session_state.resume_info.get('skills', []))}")
        else:
            st.info("📝 尚未上传简历")
        
        if st.session_state.selected_job:
            st.success(f"✅ 已选岗位: {st.session_state.selected_job.get('title', '未知')}")
        else:
            st.info("🎯 尚未选择岗位")
        
        st.divider()
        
        # API状态检查
        st.subheader("🔧 系统状态")
        if st.button("检查API连接"):
            llm = LLMClient()
            status = llm.check_connection()
            if status['status'] == 'success':
                st.success(status['message'])
            else:
                st.error(status['message'])
        
        return selected_function


def upload_and_parse_resume():
    """简历上传与解析功能"""
    st.header("📄 简历上传与解析")
    
    # 文件上传
    uploaded_file = st.file_uploader(
        "上传简历文件",
        type=['txt', 'pdf'],
        help="支持TXT和PDF格式的简历文件"
    )
    
    # 文本输入备选
    st.markdown("**或者直接粘贴简历内容：**")
    resume_text = st.text_area(
        "粘贴简历文本",
        height=200,
        placeholder="请在此粘贴您的简历内容..."
    )
    
    if st.button("🔍 解析简历", type="primary"):
        with st.spinner("正在解析简历..."):
            try:
                if uploaded_file:
                    file_type = uploaded_file.name.split('.')[-1]
                    file_content = uploaded_file.read()
                    result = resume_parser(file_content=file_content, file_type=file_type)
                elif resume_text:
                    result = resume_parser(resume_text=resume_text)
                else:
                    st.warning("请上传文件或粘贴简历内容")
                    return
                
                if result.get('success', False):
                    st.session_state.resume_info = result
                    st.success("简历解析成功！")
                else:
                    st.warning("简历解析完成（部分信息可能不完整）")
                    st.session_state.resume_info = result
                
                # 显示解析结果
                display_resume_info(result)
                
            except Exception as e:
                st.error(f"解析失败: {str(e)}")


def display_resume_info(info: dict):
    """显示简历解析结果"""
    st.markdown("---")
    st.subheader("📋 解析结果")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown(f"**姓名:** {info.get('name', '未识别')}")
        st.markdown(f"**邮箱:** {info.get('email', '未识别')}")
    
    with col2:
        st.markdown(f"**电话:** {info.get('phone', '未识别')}")
        education = info.get('education', [])
        if education:
            st.markdown(f"**学历:** {education[0].get('degree', '未识别')}")
    
    with col3:
        st.markdown(f"**技能数:** {len(info.get('skills', []))}")
        st.markdown(f"**项目数:** {len(info.get('projects', []))}")
    
    # 技能标签
    if info.get('skills'):
        st.markdown("**🛠️ 技能列表:**")
        skills_html = " ".join([f"`{s}`" for s in info.get('skills', [])])
        st.markdown(skills_html)
    
    # 教育背景
    if info.get('education'):
        st.markdown("**🎓 教育背景:**")
        for edu in info.get('education', []):
            st.markdown(f"- {edu.get('school', '')} | {edu.get('major', '')} | {edu.get('degree', '')}")
    
    # 项目经历
    if info.get('projects'):
        st.markdown("**💼 项目经历:**")
        for proj in info.get('projects', [])[:3]:
            st.markdown(f"- **{proj.get('name', '未命名项目')}**: {proj.get('description', '')[:100]}...")
    
    # 原始文本预览
    with st.expander("📜 查看原始简历文本"):
        st.text(info.get('raw_text', '')[:1000])


def job_matching():
    """岗位匹配分析功能"""
    st.header("🔍 人岗匹配分析")
    
    # 检查是否有简历
    if not st.session_state.resume_info:
        st.warning("⚠️ 请先上传并解析简历")
        return
    
    # 加载岗位库
    jobs = load_jobs_database()
    
    # 选择目标岗位
    job_options = [f"{j['title']} - {j['company']} ({j['location']})" for j in jobs]
    job_options.insert(0, "在全部岗位中搜索最佳匹配")
    
    selected_option = st.selectbox("选择目标岗位", job_options)
    
    if selected_option == "在全部岗位中搜索最佳匹配":
        # 自动匹配
        if st.button("🔍 开始匹配", type="primary"):
            with st.spinner("正在分析匹配度..."):
                try:
                    result = skill_matcher(st.session_state.resume_info)
                    
                    if result.get('success'):
                        st.session_state.match_results = result
                        display_match_results(result)
                    else:
                        st.error(result.get('error', '匹配失败'))
                        
                except Exception as e:
                    st.error(f"匹配失败: {str(e)}")
    else:
        # 指定岗位匹配
        selected_idx = job_options.index(selected_option) - 1
        target_job = jobs[selected_idx]
        st.session_state.selected_job = target_job
        
        if st.button("🔍 分析匹配度", type="primary"):
            with st.spinner("正在分析..."):
                try:
                    result = skill_matcher(st.session_state.resume_info, target_job)
                    
                    if result.get('success'):
                        display_single_match_result(result, target_job)
                    else:
                        st.error("匹配失败")
                        
                except Exception as e:
                    st.error(f"分析失败: {str(e)}")
        
        # 显示选中岗位信息
        display_job_info(target_job)


def display_job_info(job: dict):
    """显示岗位详细信息"""
    st.markdown("---")
    st.subheader(f"📋 {job.get('title')}")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown(f"**公司:** {job.get('company')}")
    with col2:
        st.markdown(f"**薪资:** {job.get('salary')}")
    with col3:
        st.markdown(f"**地点:** {job.get('location')}")
    
    requirements = job.get('requirements', {})
    st.markdown(f"**📝 岗位描述:** {job.get('description', '')}")
    st.markdown(f"**🛠️ 技能要求:** {', '.join(requirements.get('skills', []))}")
    st.markdown(f"**📊 经验要求:** {requirements.get('experience', '')} | **🎓 学历要求:** {requirements.get('education', '')}")


def display_match_results(result: dict):
    """显示匹配结果"""
    st.markdown("---")
    st.subheader("🎯 匹配结果")
    
    st.markdown(f"📊 {result.get('summary', '')}")
    
    # 显示最佳匹配
    matches = result.get('best_matches', [])
    
    for i, match in enumerate(matches):
        job = match.get('job', {})
        score = match.get('overall_score', 0)
        
        with st.expander(f"#{i+1} {job.get('title')} - {job.get('company')} (匹配度: {score}%)"):
            col1, col2 = st.columns([3, 1])
            
            with col1:
                st.markdown(f"**地点:** {job.get('location')} | **薪资:** {job.get('salary')}")
                requirements = job.get('requirements', {})
                st.markdown(f"**技能要求:** {', '.join(requirements.get('skills', []))}")
                
                skill_match = match.get('skill_match', {})
                st.markdown(f"**✅ 已匹配:** {', '.join(skill_match.get('matched_skills', []))}")
                st.markdown(f"**❌ 缺失技能:** {', '.join(skill_match.get('missing_skills', []))}")
            
            with col2:
                if st.button(f"选择此岗位", key=f"select_{i}"):
                    st.session_state.selected_job = job
                    st.rerun()
    
    # 技能差距汇总
    skill_gaps = result.get('skill_gaps', [])
    if skill_gaps:
        st.markdown("---")
        st.subheader("📈 技能差距分析")
        st.markdown("**建议补充以下技能:**")
        gaps_html = " ".join([f"`{s}`" for s in skill_gaps])
        st.markdown(gaps_html)


def display_single_match_result(result: dict, job: dict):
    """显示单个岗位匹配结果"""
    st.markdown("---")
    st.subheader("📊 匹配分析结果")
    
    score = result.get('overall_score', 0)
    
    # 进度条显示
    st.progress(score / 100, text=f"匹配度: {score}%")
    
    col1, col2 = st.columns(2)
    
    with col1:
        skill_match = result.get('skill_match', {})
        st.markdown("**✅ 已匹配技能:**")
        for skill in skill_match.get('matched_skills', []):
            st.markdown(f"  - {skill}")
    
    with col2:
        st.markdown("**❌ 缺失技能:**")
        for skill in skill_match.get('missing_skills', []):
            st.markdown(f"  - {skill}")
    
    # 建议
    recommendations = result.get('recommendations', [])
    if recommendations:
        st.markdown("---")
        st.subheader("💡 提升建议")
        for rec in recommendations:
            st.markdown(rec)


def resume_optimization():
    """简历优化建议功能"""
    st.header("✨ 简历优化建议")
    
    if not st.session_state.resume_info:
        st.warning("⚠️ 请先上传并解析简历")
        return
    
    # 获取可选岗位
    jobs = load_jobs_database()
    job_options = [f"{j['title']} - {j['company']}" for j in jobs]
    job_options.insert(0, "通用优化建议（不针对特定岗位）")
    
    selected_option = st.selectbox("选择目标岗位（可选）", job_options)
    
    target_job = None
    if selected_option != "通用优化建议（不针对特定岗位）":
        selected_idx = job_options.index(selected_option) - 1
        target_job = jobs[selected_idx]
        st.session_state.selected_job = target_job
    
    if st.button("🚀 生成优化建议", type="primary"):
        with st.spinner("正在生成优化建议..."):
            try:
                result = resume_optimizer(st.session_state.resume_info, target_job)
                display_optimization_result(result, target_job)
            except Exception as e:
                st.error(f"生成失败: {str(e)}")


def display_optimization_result(result: dict, target_job=None):
    """显示简历优化结果"""
    st.markdown("---")
    
    if target_job:
        st.subheader(f"📋 针对 {target_job.get('title')} 的优化建议")
    else:
        st.subheader("📋 简历优化建议")
    
    # 当前评分
    if 'overall_score' in result:
        score = result['overall_score']
        st.progress(score / 100, text=f"当前简历与岗位匹配度: {score}%")
    
    # 关键词建议
    if 'keyword_suggestions' in result:
        st.markdown("### 🔑 关键词优化")
        kw_suggestions = result['keyword_suggestions']
        
        if kw_suggestions.get('to_add'):
            st.markdown("**建议添加的技能词:**")
            skills_html = " ".join([f"`{s}`" for s in kw_suggestions.get('to_add', [])])
            st.markdown(skills_html)
    
    # 项目优化
    if 'project_improvements' in result:
        st.markdown("### 💼 项目经验优化")
        for proj in result['project_improvements']:
            if isinstance(proj, dict):
                st.markdown(f"**{proj.get('type', '项目')}:** {proj.get('project_name', '')}")
                for suggestion in proj.get('suggestions', []):
                    st.markdown(f"  - {suggestion}")
            else:
                st.markdown(f"- {proj}")
    
    # 详细建议
    suggestions = result.get('optimization_suggestions') or result.get('general_suggestions', [])
    if suggestions:
        st.markdown("### 📝 详细优化建议")
        for i, suggestion in enumerate(suggestions[:8]):
            if isinstance(suggestion, dict):
                priority_color = {"高": "🔴", "中": "🟡", "低": "🟢"}.get(suggestion.get('priority', '中'), "🟡")
                st.markdown(f"{priority_color} **{suggestion.get('category', '建议')}** ({suggestion.get('priority', '中')}优先级)")
                st.markdown(f"   {suggestion.get('content', '')}")
            else:
                st.markdown(f"- {suggestion}")


def interview_preparation():
    """模拟面试准备功能"""
    st.header("🎯 模拟面试准备")
    
    if not st.session_state.resume_info:
        st.warning("⚠️ 请先上传并解析简历")
        return
    
    # 获取可选岗位
    jobs = load_jobs_database()
    job_options = [f"{j['title']} - {j['company']}" for j in jobs]
    job_options.insert(0, "通用面试题（不针对特定岗位）")
    
    selected_option = st.selectbox("选择目标岗位", job_options)
    
    target_job = None
    if selected_option != "通用面试题（不针对特定岗位）":
        selected_idx = job_options.index(selected_option) - 1
        target_job = jobs[selected_idx]
    
    if st.button("📝 生成面试题", type="primary"):
        with st.spinner("正在生成面试题..."):
            try:
                result = interview_preparer(st.session_state.resume_info, target_job)
                display_interview_result(result, target_job)
            except Exception as e:
                st.error(f"生成失败: {str(e)}")


def display_interview_result(result: dict, target_job=None):
    """显示面试准备结果"""
    st.markdown("---")
    
    if target_job:
        st.subheader(f"📋 {target_job.get('title')} 面试准备")
    else:
        st.subheader("📋 面试题库")
    
    # 技术面试题
    tech_questions = result.get('technical_questions', [])
    if tech_questions:
        st.markdown("### 💻 技术面试题")
        for i, q in enumerate(tech_questions[:8], 1):
            topic = q.get('topic', '技术')
            question = q.get('question', '')
            answer = q.get('answer', '')
            
            with st.expander(f"Q{i}: {question}"):
                st.markdown(f"**考察点:** {topic}")
                st.markdown(f"**回答要点:**\n{answer}")
    
    # 行为面试题
    beh_questions = result.get('behavioral_questions', [])
    if beh_questions:
        st.markdown("### 🗣️ 行为面试题")
        for i, q in enumerate(beh_questions[:5], 1):
            topic = q.get('topic', '软技能')
            question = q.get('question', '')
            answer = q.get('answer', '')
            
            with st.expander(f"Q{i}: {question}"):
                st.markdown(f"**考察点:** {topic}")
                st.markdown(f"**回答要点:**\n{answer}")
    
    # 岗位特定面试题
    job_questions = result.get('job_specific_questions', [])
    if job_questions:
        st.markdown("### 🎯 岗位特定面试题")
        for i, q in enumerate(job_questions[:3], 1):
            topic = q.get('topic', '')
            question = q.get('question', '')
            answer = q.get('answer', '')
            
            with st.expander(f"Q{i}: {question}"):
                st.markdown(f"**考察点:** {topic}")
                st.markdown(f"**回答要点:**\n{answer}")
    
    # 准备建议
    tips = result.get('preparation_tips', [])
    if tips:
        st.markdown("### 📚 面试准备建议")
        for tip in tips:
            st.markdown(f"- {tip}")


def career_planning():
    """职业发展规划功能"""
    st.header("📈 职业发展规划")
    
    # 获取可选岗位
    jobs = load_jobs_database()
    job_options = [f"{j['title']} - {j['company']}" for j in jobs]
    job_options.insert(0, "通用职业规划")
    
    selected_option = st.selectbox("选择目标岗位", job_options)
    
    target_job = None
    if selected_option != "通用职业规划":
        selected_idx = job_options.index(selected_option) - 1
        target_job = jobs[selected_idx]
    
    if st.button("🗺️ 生成发展路线", type="primary"):
        with st.spinner("正在生成职业发展路线..."):
            try:
                result = career_planner(target_job, st.session_state.resume_info)
                display_career_result(result, target_job)
            except Exception as e:
                st.error(f"生成失败: {str(e)}")


def display_career_result(result: dict, target_job=None):
    """显示职业规划结果"""
    st.markdown("---")
    
    if target_job:
        st.subheader(f"📋 {target_job.get('title')} 职业发展路径")
    else:
        st.subheader("📋 通用职业发展路径")
    
    # 发展阶段
    stages = result.get('career_stages', [])
    if stages:
        for i, stage in enumerate(stages):
            with st.expander(f"📍 {stage.get('stage', f'阶段{i+1}')} ({stage.get('duration', '')})"):
                st.markdown(f"**🎯 阶段目标:** {stage.get('goal', '')}")
                
                skills_to_learn = stage.get('skills_to_learn', [])
                if skills_to_learn:
                    st.markdown(f"**🛠️ 学习技能:** {', '.join(skills_to_learn)}")
                
                actions = stage.get('actions', [])
                if actions:
                    st.markdown("**📝 行动计划:**")
                    for action in actions:
                        st.markdown(f"  - {action}")
                
                indicators = stage.get('key_indicators', '')
                if indicators:
                    st.markdown(f"**✅ 关键指标:** {indicators}")
    
    # 里程碑检查清单
    milestones = result.get('milestones', [])
    if milestones:
        st.markdown("---")
        st.subheader("🏆 里程碑检查清单")
        for milestone in milestones:
            st.markdown(f"**{milestone.get('stage', '')} ({milestone.get('timeframe', '')})**")
            for checkpoint in milestone.get('checkpoints', []):
                st.checkbox(checkpoint, value=False, key=f"milestone_{checkpoint}")
    
    # 学习资源
    resources = result.get('learning_resources', {})
    if resources:
        st.markdown("---")
        st.subheader("📚 学习资源推荐")
        for skill, resource_list in list(resources.items())[:5]:
            with st.expander(f"📖 {skill}"):
                for resource in resource_list:
                    st.markdown(f"- {resource}")
    
    # 行业趋势
    trends = result.get('industry_trends', {})
    if trends:
        st.markdown("---")
        st.subheader("📊 行业趋势")
        trend_summary = trends.get('summary', '')
        trend_advice = trends.get('advice', '')
        
        st.markdown(f"**{trend_summary}**")
        
        trend_list = trends.get('trends', [])
        for trend in trend_list:
            st.markdown(f"- {trend}")
        
        if trend_advice:
            st.info(f"💡 {trend_advice}")


def about_system():
    """系统说明"""
    st.header("ℹ️ 关于系统")
    
    st.markdown("""
    ## 🎯 AI求职与职业发展助手
    
    本系统是一个基于人工智能技术的智能求职辅助工具，围绕 **"岗位分析-简历优化-人岗匹配-职业规划"** 构建完整的求职流程闭环。
    
    ### ✨ 核心功能
    
    | 功能 | 说明 |
    |------|------|
    | 📄 简历解析 | 支持TXT/PDF简历上传，智能提取教育背景、技能、项目经历 |
    | 🔍 人岗匹配 | 基于TF-IDF文本相似度计算简历与岗位的匹配度 |
    | ✨ 简历优化 | 结合岗位需求生成结构化的简历修改建议 |
    | 🎯 模拟面试 | 基于简历和目标岗位生成针对性面试题与回答要点 |
    | 📈 职业规划 | 结合岗位趋势生成入门-进阶的职业发展路线 |
    
    ### 🔧 技术实现
    
    - **前端框架**: Streamlit
    - **LLM调用**: 通义千问 / OpenAI API
    - **NLP技术**: TF-IDF向量化、余弦相似度计算
    - **Skills架构**: 模块化技能封装
    - **Agent调度**: 意图识别 + 自动化任务调度
    
    ### 📚 NLP任务
    
    1. **信息抽取**: 从非结构化简历文本中提取关键信息
    2. **文本匹配**: 基于TF-IDF的简历与岗位语义相似度计算
    3. **文本生成**: LLM驱动的简历优化建议、面试题、职业规划生成
    
    ### 🎓 课程要求对照
    
    ✅ 技术栈：Python + Streamlit  
    ✅ 核心技术：大模型调用、轻量化RAG、Skills封装、Agent调度  
    ✅ NLP任务：信息抽取、文本匹配、文本生成  
    ✅ 区别于Chatbot：具备明确业务流程和结构化输出  
    """)
    
    st.markdown("---")
    st.markdown("**💡 使用提示:** 请先上传并解析您的简历，然后逐步使用各个功能模块。")


def main():
    """主函数"""
    # 初始化会话状态
    init_session_state()
    
    # 渲染页面头部
    render_header()
    
    # 渲染侧边栏并获取功能选择
    selected_function = render_sidebar()
    
    # 根据选择的功能渲染对应页面
    if selected_function == "📄 简历上传与解析":
        upload_and_parse_resume()
    elif selected_function == "🔍 岗位匹配分析":
        job_matching()
    elif selected_function == "✨ 简历优化建议":
        resume_optimization()
    elif selected_function == "🎯 模拟面试准备":
        interview_preparation()
    elif selected_function == "📈 职业发展规划":
        career_planning()
    elif selected_function == "ℹ️ 关于系统":
        about_system()


if __name__ == "__main__":
    main()

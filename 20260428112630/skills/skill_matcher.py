# 人岗匹配工具 - Skill 2
# 功能：基于文本相似度计算简历与岗位的匹配度，输出差距分析

import json
import os
from typing import Dict, Any, List, Optional
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from config import PathConfig
from utils.text_utils import clean_text


def load_jobs_database() -> List[Dict[str, Any]]:
    """
    加载岗位知识库
    
    Returns:
        岗位列表
    """
    db_path = PathConfig.JOBS_DATABASE_PATH
    
    if not os.path.exists(db_path):
        # 返回默认岗位数据
        return get_default_jobs()
    
    try:
        with open(db_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            return data.get('jobs', [])
    except Exception as e:
        print(f"加载岗位库失败: {e}")
        return get_default_jobs()


def get_default_jobs() -> List[Dict[str, Any]]:
    """获取默认岗位数据"""
    return [
        {
            "id": "job_001",
            "title": "Python后端开发工程师",
            "company": "互联网科技公司",
            "salary": "15K-30K",
            "location": "北京",
            "requirements": {
                "skills": ["Python", "Django", "Flask", "MySQL", "Redis", "Docker", "Linux", "API设计"],
                "experience": "1-3年",
                "education": "本科",
                "description": "负责后端服务开发与维护"
            }
        },
        {
            "id": "job_002",
            "title": "Java开发工程师",
            "company": "金融科技公司",
            "salary": "20K-40K",
            "location": "上海",
            "requirements": {
                "skills": ["Java", "Spring", "SpringBoot", "MySQL", "Kafka", "微服务", "Redis"],
                "experience": "3-5年",
                "education": "本科",
                "description": "金融系统开发"
            }
        },
        {
            "id": "job_003",
            "title": "前端开发工程师",
            "company": "电商公司",
            "salary": "12K-25K",
            "location": "杭州",
            "requirements": {
                "skills": ["JavaScript", "TypeScript", "React", "Vue", "CSS", "HTML5", "Webpack"],
                "experience": "1-3年",
                "education": "本科",
                "description": "电商平台前端开发"
            }
        },
        {
            "id": "job_004",
            "title": "AI算法工程师",
            "company": "AI创业公司",
            "salary": "25K-50K",
            "location": "深圳",
            "requirements": {
                "skills": ["Python", "TensorFlow", "PyTorch", "深度学习", "机器学习", "NLP", "LLM", "算法优化"],
                "experience": "2-5年",
                "education": "硕士",
                "description": "AI产品研发"
            }
        },
        {
            "id": "job_005",
            "title": "全栈开发工程师",
            "company": "SaaS公司",
            "salary": "18K-35K",
            "location": "远程",
            "requirements": {
                "skills": ["JavaScript", "Node.js", "React", "PostgreSQL", "MongoDB", "Docker", "AWS"],
                "experience": "2-4年",
                "education": "本科",
                "description": "SaaS产品全栈开发"
            }
        }
    ]


def calculate_skill_match_score(resume_skills: List[str], 
                                job_skills: List[str]) -> Dict[str, Any]:
    """
    计算技能匹配分数
    
    Args:
        resume_skills: 简历技能列表
        job_skills: 岗位技能列表
        
    Returns:
        匹配分析结果
    """
    resume_skills_lower = [s.lower() for s in resume_skills]
    job_skills_lower = [s.lower() for s in job_skills]
    
    # 找出匹配和缺失的技能
    matched_skills = []
    missing_skills = []
    
    for job_skill in job_skills_lower:
        if any(job_skill in resume_skill or resume_skill in job_skill 
               for resume_skill in resume_skills_lower):
            matched_skills.append(job_skill)
        else:
            missing_skills.append(job_skill)
    
    # 计算匹配率
    match_rate = len(matched_skills) / len(job_skills) if job_skills else 0
    
    return {
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "match_rate": round(match_rate * 100, 1)
    }


def calculate_text_similarity(text1: str, text2: str) -> float:
    """
    计算两个文本的TF-IDF余弦相似度
    
    Args:
        text1: 文本1
        text2: 文本2
        
    Returns:
        相似度分数 (0-1)
    """
    try:
        vectorizer = TfidfVectorizer(
            max_features=5000,
            ngram_range=(1, 2),
            stop_words='english'
        )
        
        tfidf_matrix = vectorizer.fit_transform([text1, text2])
        similarity = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
        
        return float(similarity)
    except Exception:
        return 0.0


def match_resume_to_jobs(resume_info: Dict[str, Any], 
                         jobs: List[Dict[str, Any]],
                         top_n: int = 5) -> List[Dict[str, Any]]:
    """
    将简历与岗位库进行匹配
    
    Args:
        resume_info: 简历信息
        jobs: 岗位列表
        top_n: 返回前N个最佳匹配
        
    Returns:
        匹配结果列表
    """
    # 构建简历文本
    resume_skills = resume_info.get('skills', [])
    resume_text = resume_info.get('raw_text', '') + ' '.join(resume_skills)
    resume_text = clean_text(resume_text)
    
    results = []
    
    for job in jobs:
        job_requirements = job.get('requirements', {})
        job_skills = job_requirements.get('skills', [])
        job_text = job.get('title', '') + ' ' + job.get('description', '') + ' '.join(job_skills)
        job_text = clean_text(job_text)
        
        # 计算文本相似度
        text_similarity = calculate_text_similarity(resume_text, job_text)
        
        # 计算技能匹配度
        skill_match = calculate_skill_match_score(resume_skills, job_skills)
        
        # 综合评分
        overall_score = (
            text_similarity * 0.4 + 
            skill_match['match_rate'] / 100 * 0.6
        )
        
        results.append({
            "job": job,
            "overall_score": round(overall_score * 100, 1),
            "text_similarity": round(text_similarity * 100, 1),
            "skill_match": skill_match
        })
    
    # 按综合评分排序
    results.sort(key=lambda x: x['overall_score'], reverse=True)
    
    return results[:top_n]


def skill_matcher(resume_info: Dict[str, Any], 
                  target_job: Dict[str, Any] = None,
                  top_n: int = 5) -> Dict[str, Any]:
    """
    人岗匹配Skill主函数
    
    功能：基于文本相似度/轻量向量匹配计算简历与岗位的匹配度，输出差距分析
    
    Args:
        resume_info: 简历信息（来自resume_parser）
        target_job: 目标岗位信息（可选，不提供则在岗位库中搜索）
        top_n: 返回匹配岗位数量
        
    Returns:
        匹配分析结果，包含：
        - best_matches: 最佳匹配岗位列表
        - skill_gaps: 技能差距分析
        - recommendations: 提升建议
    """
    # 加载岗位库
    jobs = load_jobs_database()
    
    if target_job:
        # 指定目标岗位，计算单项匹配
        job_requirements = target_job.get('requirements', {})
        job_skills = job_requirements.get('skills', [])
        resume_skills = resume_info.get('skills', [])
        
        skill_match = calculate_skill_match_score(resume_skills, job_skills)
        
        return {
            "success": True,
            "target_job": target_job,
            "skill_match": skill_match,
            "overall_score": skill_match['match_rate'],
            "recommendations": generate_recommendations(skill_match, resume_skills)
        }
    
    else:
        # 在岗位库中搜索最佳匹配
        matches = match_resume_to_jobs(resume_info, jobs, top_n)
        
        if not matches:
            return {
                "success": False,
                "error": "未找到匹配的岗位"
            }
        
        # 汇总技能差距
        all_missing_skills = set()
        for match in matches[:3]:
            all_missing_skills.update(match['skill_match']['missing_skills'])
        
        return {
            "success": True,
            "best_matches": matches,
            "skill_gaps": list(all_missing_skills),
            "summary": f"在{len(jobs)}个岗位中找到{len(matches)}个匹配岗位"
        }


def generate_recommendations(skill_match: Dict[str, Any], 
                            resume_skills: List[str]) -> List[str]:
    """
    根据技能匹配情况生成提升建议
    
    Args:
        skill_match: 技能匹配结果
        resume_skills: 简历技能列表
        
    Returns:
        建议列表
    """
    recommendations = []
    missing_skills = skill_match.get('missing_skills', [])
    match_rate = skill_match.get('match_rate', 0)
    
    if match_rate >= 80:
        recommendations.append("您的技能与岗位要求高度匹配，可以重点突出项目经验")
    elif match_rate >= 60:
        recommendations.append("您的技能与岗位基本匹配，建议补充以下技能提升竞争力")
    else:
        recommendations.append("建议系统学习以下技能以满足岗位要求")
    
    # 针对缺失技能给出具体建议
    skill_learning = {
        "python": "Python基础语法、面向对象编程、常用库",
        "java": "Java核心特性、Spring框架、设计模式",
        "javascript": "ES6+特性、异步编程、框架原理",
        "react": "React组件化、Hooks、状态管理",
        "vue": "Vue3组合式API、Pinia/Vuex",
        "mysql": "SQL优化、索引原理、事务处理",
        "docker": "容器基础、Dockerfile编写、docker-compose",
        "redis": "数据类型、持久化、缓存设计",
        "aws": "EC2、S3、Lambda等核心服务",
        "api": "RESTful设计、API文档编写",
        "linux": "Shell脚本、系统管理、服务部署",
    }
    
    for skill in missing_skills[:5]:
        skill_lower = skill.lower()
        if skill_lower in skill_learning:
            recommendations.append(f"- {skill}: 推荐学习 {skill_learning[skill_lower]}")
        else:
            recommendations.append(f"- {skill}: 建议深入学习相关技术栈")
    
    return recommendations


# 测试
if __name__ == "__main__":
    sample_resume = {
        "name": "张三",
        "skills": ["Python", "Django", "MySQL", "Git", "Docker"],
        "raw_text": "3年后端开发经验，熟悉Python和Web开发"
    }
    
    result = skill_matcher(sample_resume)
    print("匹配结果:")
    print(json.dumps(result, ensure_ascii=False, indent=2))

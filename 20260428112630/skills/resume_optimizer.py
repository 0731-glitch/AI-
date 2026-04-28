# 简历优化工具 - Skill 3
# 功能：结合岗位需求生成结构化的简历修改建议

from typing import Dict, Any, List
from engine.llm_client import LLMClient


def generate_optimization_suggestions(resume_info: Dict[str, Any],
                                     target_job: Dict[str, Any],
                                     llm_client: LLMClient) -> List[str]:
    """
    使用LLM生成简历优化建议
    
    Args:
        resume_info: 简历信息
        target_job: 目标岗位信息
        llm_client: LLM客户端
        
    Returns:
        优化建议列表
    """
    system_prompt = """你是一个专业的简历优化顾问。请根据简历和目标岗位要求，
生成具体的、可落地的简历修改建议。

请以JSON数组格式输出建议列表，每条建议包含：
1. 建议类别（如：技能补充、项目优化、措辞改进、格式调整）
2. 具体建议内容
3. 优先级（高/中/低）

请生成5-8条最有价值的建议。"""
    
    prompt = f"""
## 简历信息：
{resume_info.get('raw_text', '')}

现有技能：{', '.join(resume_info.get('skills', []))}

## 目标岗位：
岗位名称：{target_job.get('title')}
岗位描述：{target_job.get('description', '')}
技能要求：{', '.join(target_job.get('requirements', {}).get('skills', []))}

请生成简历优化建议：
"""
    
    response = llm_client.generate(prompt, system_prompt)
    
    # 简单解析JSON响应
    try:
        import json
        # 尝试提取JSON
        import re
        json_match = re.search(r'\[.*\]', response, re.DOTALL)
        if json_match:
            suggestions = json.loads(json_match.group())
            return suggestions
    except:
        pass
    
    # 如果解析失败，返回原始文本
    return [{"category": "建议", "content": response, "priority": "中"}]


def generate_keyword_suggestions(resume_skills: List[str],
                                 job_skills: List[str]) -> Dict[str, List[str]]:
    """
    生成关键词优化建议
    
    Args:
        resume_skills: 简历技能
        job_skills: 岗位技能
        
    Returns:
        关键词建议
    """
    resume_skills_lower = [s.lower() for s in resume_skills]
    job_skills_lower = [s.lower() for s in job_skills]
    
    # 找出应该添加的关键词
    to_add = []
    for skill in job_skills_lower:
        if not any(skill in rs or rs in skill for rs in resume_skills_lower):
            to_add.append(skill)
    
    # 找出简历中有的相关技能（可能需要用更标准的名称）
    existing_relevant = []
    for rs in resume_skills_lower:
        for js in job_skills_lower:
            if rs in js or js in rs:
                existing_relevant.append((rs, js))
    
    return {
        "to_add": to_add[:10],  # 建议添加的技能
        "existing_relevant": existing_relevant,  # 可优化的现有技能
        "suggestions": [
            "在技能列表中使用行业标准的术语",
            "将相关技能分组展示，如：语言、框架、工具、数据库",
            "优先展示与目标岗位最相关的技能"
        ]
    }


def generate_project_improvement(resume_info: Dict[str, Any],
                                target_job: Dict[str, Any]) -> List[Dict[str, str]]:
    """
    生成项目经验优化建议
    
    Args:
        resume_info: 简历信息
        target_job: 目标岗位
        
    Returns:
        项目优化建议
    """
    projects = resume_info.get('projects', [])
    job_skills = target_job.get('requirements', {}).get('skills', [])
    
    improvements = []
    
    if not projects:
        improvements.append({
            "type": "缺少项目经验",
            "suggestion": "建议添加1-2个与目标岗位相关的项目经验",
            "example": "使用{}技术栈开发了xxx系统，实现了xxx功能".format(job_skills[:2])
        })
        return improvements
    
    for i, project in enumerate(projects[:3]):
        suggestions = []
        
        # 检查是否描述了技术栈
        if 'tech_stack' not in project or not project.get('tech_stack'):
            suggestions.append("添加项目使用的技术栈信息")
        
        # 检查项目描述长度
        desc = project.get('description', '')
        if len(desc) < 50:
            suggestions.append("扩展项目描述，说明项目背景、你的职责和成果")
        
        # 检查是否有量化成果
        if not any(word in desc for word in ['提升', '降低', '提高', '优化', '%', '倍', '减少']):
            suggestions.append("添加可量化的成果指标，如性能提升XX%、处理速度提高XX倍")
        
        if suggestions:
            improvements.append({
                "type": f"项目{i+1}优化",
                "project_name": project.get('name', '未命名项目'),
                "suggestions": suggestions
            })
    
    return improvements


def resume_optimizer(resume_info: Dict[str, Any],
                    target_job: Dict[str, Any] = None) -> Dict[str, Any]:
    """
    简历优化Skill主函数
    
    功能：结合岗位需求生成结构化的简历修改建议
    
    Args:
        resume_info: 简历信息（来自resume_parser）
        target_job: 目标岗位信息（可选）
        
    Returns:
        优化建议结果，包含：
        - optimization_suggestions: 优化建议列表
        - keyword_suggestions: 关键词建议
        - project_improvements: 项目优化建议
        - overall_score: 当前简历与岗位的匹配评分
    """
    result = {
        "success": True,
        "resume_summary": {
            "name": resume_info.get('name', '未知'),
            "skills_count": len(resume_info.get('skills', [])),
            "projects_count": len(resume_info.get('projects', [])),
            "experience_count": len(resume_info.get('experience', []))
        }
    }
    
    if target_job:
        job_title = target_job.get('title', '目标岗位')
        job_skills = target_job.get('requirements', {}).get('skills', [])
        
        # 生成关键词建议
        keyword_suggestions = generate_keyword_suggestions(
            resume_info.get('skills', []),
            job_skills
        )
        result['keyword_suggestions'] = keyword_suggestions
        
        # 生成项目优化建议
        project_improvements = generate_project_improvement(resume_info, target_job)
        result['project_improvements'] = project_improvements
        
        # 使用LLM生成详细优化建议
        try:
            llm_client = LLMClient()
            optimization_suggestions = generate_optimization_suggestions(
                resume_info, target_job, llm_client
            )
            result['optimization_suggestions'] = optimization_suggestions
        except Exception as e:
            result['optimization_suggestions'] = [{
                "category": "错误",
                "content": f"生成优化建议失败: {str(e)}",
                "priority": "低"
            }]
        
        # 计算当前匹配评分
        resume_skills_lower = [s.lower() for s in resume_info.get('skills', [])]
        job_skills_lower = [s.lower() for s in job_skills]
        matched = sum(1 for js in job_skills_lower if any(js in rs or rs in js for rs in resume_skills_lower))
        match_rate = (matched / len(job_skills) * 100) if job_skills else 0
        result['overall_score'] = round(match_rate, 1)
        
        result['target_job'] = job_title
        
    else:
        # 无目标岗位时，给出通用的简历优化建议
        result['general_suggestions'] = [
            {
                "category": "格式优化",
                "content": "确保简历格式统一，使用清晰的标题层级",
                "priority": "中"
            },
            {
                "category": "内容优化",
                "content": "量化工作成果，使用具体的数据指标",
                "priority": "高"
            },
            {
                "category": "技能展示",
                "content": "按技能熟练程度和相关性排序",
                "priority": "中"
            },
            {
                "category": "项目描述",
                "content": "使用STAR法则描述项目经历：情境、任务、行动、结果",
                "priority": "高"
            }
        ]
        
        if resume_info.get('skills'):
            result['skills_summary'] = {
                "current_skills": resume_info.get('skills'),
                "suggestion": "建议根据目标岗位调整技能展示顺序"
            }
    
    return result


# 测试
if __name__ == "__main__":
    sample_resume = {
        "name": "张三",
        "skills": ["Python", "Django", "MySQL", "Git"],
        "projects": [
            {"name": "电商后台", "description": "使用Django开发"}
        ],
        "raw_text": "3年后端开发经验"
    }
    
    target_job = {
        "title": "Python后端开发工程师",
        "requirements": {
            "skills": ["Python", "Django", "Flask", "MySQL", "Redis", "Docker", "API设计"]
        }
    }
    
    result = resume_optimizer(sample_resume, target_job)
    print("优化建议:")
    for key, value in result.items():
        print(f"  {key}: {value}")

# 职业规划工具 - Skill 5
# 功能：结合岗位趋势生成入门-进阶的简单职业发展路线

from typing import Dict, Any, List
from engine.llm_client import LLMClient


def generate_career_path_with_llm(target_job: Dict[str, Any],
                                  llm_client: LLMClient) -> Dict[str, Any]:
    """
    使用LLM生成职业发展路径
    
    Args:
        target_job: 目标岗位
        llm_client: LLM客户端
        
    Returns:
        职业发展路径
    """
    system_prompt = """你是一个专业的职业规划顾问。请根据目标岗位生成详细的职业发展路径。

请生成3-5个发展阶段，每个阶段包含：
1. 阶段名称（如：入门、初级、中级、高级、专家）
2. 时间范围（如：0-1年、1-3年）
3. 目标能力
4. 具体行动计划
5. 建议学习的技能

输出格式为JSON数组。"""
    
    job_title = target_job.get('title', '')
    job_skills = target_job.get('requirements', {}).get('skills', [])
    job_desc = target_job.get('description', '')
    
    prompt = f"""
## 目标岗位：
{job_title}

## 岗位描述：
{job_desc}

## 技能要求：
{', '.join(job_skills)}

请生成职业发展路径：
"""
    
    response = llm_client.generate(prompt, system_prompt)
    
    # 尝试解析JSON
    try:
        import json
        import re
        json_match = re.search(r'\[.*\]', response, re.DOTALL)
        if json_match:
            return json.loads(json_match.group())
    except:
        pass
    
    return None


def generate_default_career_path(job_title: str, job_skills: List[str]) -> List[Dict[str, Any]]:
    """
    生成默认职业发展路径（无LLM时使用）
    
    Args:
        job_title: 岗位名称
        job_skills: 技能列表
        
    Returns:
        职业发展路径
    """
    # 基础阶段定义
    stages = [
        {
            "stage": "入门阶段",
            "duration": "0-1年",
            "goal": "掌握基础技能，能够独立完成简单任务",
            "skills_to_learn": job_skills[:4] if len(job_skills) >= 4 else job_skills,
            "actions": [
                "系统学习该领域基础知识",
                "完成2-3个实战项目",
                "学会使用版本控制和团队协作工具",
                "阅读相关技术书籍和文档"
            ],
            "key_indicators": "能独立完成任务，理解基本原理"
        },
        {
            "stage": "初级阶段",
            "duration": "1-2年",
            "goal": "深入理解核心技术，能独立负责模块开发",
            "skills_to_learn": job_skills[2:5] if len(job_skills) > 5 else job_skills,
            "actions": [
                "深入学习核心技术的原理和最佳实践",
                "参与中型项目的设计与开发",
                "开始关注代码质量和性能优化",
                "学习系统设计和架构基础"
            ],
            "key_indicators": "能独立负责功能模块，了解项目全貌"
        },
        {
            "stage": "中级阶段",
            "duration": "3-5年",
            "goal": "成为团队核心，具备技术选型能力",
            "skills_to_learn": ["系统设计", "架构思维", "团队协作"],
            "actions": [
                "承担项目核心模块开发",
                "参与技术方案设计和评审",
                "指导初级开发者",
                "学习项目管理知识",
                "拓宽技术视野，关注新技术"
            ],
            "key_indicators": "能主导项目技术方向，具备跨团队协作能力"
        },
        {
            "stage": "高级阶段",
            "duration": "5-8年",
            "goal": "成为领域专家，能够带领团队",
            "skills_to_learn": ["技术战略", "团队管理", "行业洞察"],
            "actions": [
                "制定技术标准和规范",
                "主导架构设计与优化",
                "建立技术团队和培养人才",
                "参与公司技术战略规划",
                "关注行业趋势，引领技术创新"
            ],
            "key_indicators": "能带领团队解决复杂技术问题，推动技术创新"
        }
    ]
    
    # 根据岗位类型调整
    if '前端' in job_title:
        stages[0]["skills_to_learn"] = ["HTML/CSS", "JavaScript", "React/Vue", "浏览器原理"]
        stages[1]["skills_to_learn"] = ["TypeScript", "状态管理", "性能优化", "前端工程化"]
    
    elif '后端' in job_title or '开发' in job_title:
        stages[0]["skills_to_learn"] = ["编程语言基础", "数据库", "API设计", "Linux基础"]
        stages[1]["skills_to_learn"] = ["微服务", "缓存", "消息队列", "容器化"]
    
    elif 'AI' in job_title or '算法' in job_title:
        stages[0]["skills_to_learn"] = ["Python", "机器学习基础", "深度学习框架", "数据分析"]
        stages[1]["skills_to_learn"] = ["模型优化", "MLOps", "业务落地", "算法工程化"]
    
    return stages


def generate_learning_resources(job_skills: List[str]) -> Dict[str, List[str]]:
    """
    生成学习资源推荐
    
    Args:
        job_skills: 技能列表
        
    Returns:
        学习资源
    """
    # 常用学习资源库
    resources = {
        "Python": [
            "《Python编程：从入门到实践》",
            "官方文档：https://docs.python.org/",
            "LeetCode算法练习",
            "Real Python: https://realpython.com/"
        ],
        "JavaScript": [
            "《JavaScript高级程序设计》",
            "MDN Web Docs: https://developer.mozilla.org/",
            "JavaScript30: https://javascript30.com/",
            "《你不知道的JavaScript》系列"
        ],
        "MySQL": [
            "《高性能MySQL》",
            "官方文档：https://dev.mysql.com/doc/",
            "MySQL Internals Manual",
            "SQLFiddle在线练习"
        ],
        "Docker": [
            "《Docker技术入门与实践》",
            "官方文档：https://docs.docker.com/",
            "Docker Playground在线实验",
            "Docker Lab实验环境"
        ],
        "React": [
            "官方文档：https://react.dev/",
            "《React设计原理》",
            "React Hooks官方教程",
            "CodeSandbox在线实践"
        ]
    }
    
    recommended = {}
    for skill in job_skills[:5]:
        skill_cap = skill.capitalize()
        if skill_cap in resources:
            recommended[skill] = resources[skill_cap]
        elif skill.lower() in [k.lower() for k in resources]:
            key = [k for k in resources if k.lower() == skill.lower()][0]
            recommended[skill] = resources[key]
        else:
            recommended[skill] = [
                f"{skill}官方文档",
                "B站/YouTube相关视频教程",
                "GitHub开源项目学习",
                "Stack Overflow问题解答"
            ]
    
    return recommended


def generate_milestone_checklist(stages: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    生成里程碑检查清单
    
    Args:
        stages: 发展阶段列表
        
    Returns:
        里程碑清单
    """
    milestones = []
    
    for i, stage in enumerate(stages):
        milestone = {
            "stage": stage.get("stage", ""),
            "timeframe": stage.get("duration", ""),
            "checkpoints": []
        }
        
        # 生成具体检查点
        if i == 0:  # 入门阶段
            milestone["checkpoints"] = [
                "完成至少1个完整项目的从0到1开发",
                "掌握该领域核心工具的基本使用",
                "能够阅读和理解官方文档",
                "建立自己的代码规范意识"
            ]
        elif i == 1:  # 初级阶段
            milestone["checkpoints"] = [
                "独立负责并完成至少1个功能模块",
                "代码审查通过率达到80%以上",
                "解决过至少3个复杂技术问题",
                "输出1-2篇技术总结文档"
            ]
        elif i == 2:  # 中级阶段
            milestone["checkpoints"] = [
                "主导过中型项目的技术方案设计",
                "能够对新同事进行技术指导",
                "建立团队级技术规范或工具",
                "参与技术选型并有成功案例"
            ]
        else:  # 高级阶段
            milestone["checkpoints"] = [
                "带团队完成过大型项目或系统",
                "具备跨团队协调和资源整合能力",
                "技术影响力覆盖到团队外部",
                "有成功的技术创新或优化案例"
            ]
        
        milestones.append(milestone)
    
    return milestones


def career_planner(target_job: Dict[str, Any] = None,
                   resume_info: Dict[str, Any] = None) -> Dict[str, Any]:
    """
    职业规划Skill主函数
    
    功能：结合岗位趋势生成入门-进阶的简单职业发展路线
    
    Args:
        target_job: 目标岗位信息（可选）
        resume_info: 简历信息（可选，用于个性化规划）
        
    Returns:
        职业发展规划，包含：
        - career_stages: 职业发展阶段
        - learning_resources: 学习资源推荐
        - milestones: 里程碑检查清单
        - industry_trends: 行业趋势分析
    """
    result = {
        "success": True
    }
    
    if target_job:
        job_title = target_job.get('title', '技术岗位')
        job_skills = target_job.get('requirements', {}).get('skills', [])
        job_desc = target_job.get('description', '')
        
        result['target_position'] = job_title
        result['industry_analysis'] = f"目标岗位：{job_title}\n岗位描述：{job_desc}\n核心技能：{', '.join(job_skills)}"
        
        # 尝试使用LLM生成
        try:
            llm_client = LLMClient()
            llm_path = generate_career_path_with_llm(target_job, llm_client)
            if llm_path:
                result['career_stages'] = llm_path
            else:
                result['career_stages'] = generate_default_career_path(job_title, job_skills)
        except Exception as e:
            result['career_stages'] = generate_default_career_path(job_title, job_skills)
            result['note'] = f"使用默认路径（LLM增强失败: {str(e)}）"
        
        # 生成学习资源
        result['learning_resources'] = generate_learning_resources(job_skills)
        
        # 生成里程碑
        result['milestones'] = generate_milestone_checklist(result['career_stages'])
        
        # 行业趋势
        result['industry_trends'] = {
            "summary": "技术领域发展趋势",
            "trends": [
                "AI与机器学习正在重塑软件开发流程",
                "云原生技术成为主流，容器化部署常态化",
                "全栈能力越来越受到重视",
                "DevOps文化促进开发与运维融合",
                "低代码/无代码平台逐渐兴起"
            ],
            "advice": "建议持续关注技术趋势，但根基要打得扎实，不要盲目追新"
        }
        
    else:
        # 无目标岗位时的通用职业规划
        result['general_career_path'] = {
            "summary": "软件开发者通用职业发展路径",
            "stages": [
                {
                    "stage": "夯实基础",
                    "duration": "0-2年",
                    "focus": "编程基础、核心技能、工具使用",
                    "advice": "多写代码，多做项目，建立工程思维"
                },
                {
                    "stage": "深入专精",
                    "duration": "2-5年",
                    "focus": "某一领域深入，扩展技术广度",
                    "advice": "找到自己的专长方向，成为该领域的专家"
                },
                {
                    "stage": "带团队/架构",
                    "duration": "5-10年",
                    "focus": "技术领导力、系统设计、团队协作",
                    "advice": "从写代码转变到定义问题、制定方案、培养人才"
                }
            ]
        }
        result['advice'] = "请先选择目标岗位，系统将为您生成更精准的职业发展路径"
    
    # 如果提供了简历信息，添加个性化建议
    if resume_info:
        result['personalized_advice'] = {
            "current_skills": resume_info.get('skills', []),
            "suggestions": [
                "基于您的技能背景，建议从匹配度最高的岗位开始规划",
                "注意补齐技能树中的短板",
                "多参与实战项目，积累项目经验"
            ]
        }
    
    return result


# 测试
if __name__ == "__main__":
    target_job = {
        "title": "Python后端开发工程师",
        "description": "负责后端服务开发与维护",
        "requirements": {
            "skills": ["Python", "Django", "Flask", "MySQL", "Redis", "Docker", "API设计"]
        }
    }
    
    result = career_planner(target_job)
    print("职业规划结果:")
    print(f"目标岗位: {result.get('target_position')}")
    print(f"发展阶段数: {len(result.get('career_stages', []))}")
    print(f"学习资源数: {len(result.get('learning_resources', {}))}")

# 模拟面试工具 - Skill 4
# 功能：基于简历和目标岗位生成针对性面试题与回答要点

from typing import Dict, Any, List
from engine.llm_client import LLMClient


def generate_technical_questions(resume_info: Dict[str, Any],
                                 target_job: Dict[str, Any],
                                 llm_client: LLMClient) -> List[Dict[str, str]]:
    """
    生成技术面试题
    
    Args:
        resume_info: 简历信息
        target_job: 目标岗位
        llm_client: LLM客户端
        
    Returns:
        技术面试题列表
    """
    skills = resume_info.get('skills', [])
    job_skills = target_job.get('requirements', {}).get('skills', [])
    
    system_prompt = """你是一个资深技术面试官。请根据候选人的技能和目标岗位，
生成10-15道针对性技术面试题。

对于每道题目，请提供：
1. 题目内容
2. 考察知识点
3. 回答要点/参考答案

请按难度递增排序：基础题 -> 中级题 -> 高级题

输出格式为JSON数组。"""
    
    prompt = f"""
## 候选人技能：
{', '.join(skills)}

## 目标岗位技能要求：
{', '.join(job_skills)}

## 岗位描述：
{target_job.get('description', '')}

请生成技术面试题：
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
    
    # 备用：生成基础面试题
    return generate_basic_technical_questions(skills, job_skills)


def generate_basic_technical_questions(resume_skills: List[str],
                                       job_skills: List[str]) -> List[Dict[str, str]]:
    """生成基础技术面试题（无LLM时使用）"""
    questions = []
    
    # 根据技能生成对应面试题
    skill_questions = {
        "python": [
            {"question": "Python中的装饰器是什么？如何使用？", 
             "topic": "Python高级特性", 
             "answer": "装饰器是一个接受函数作为参数的函数，用于扩展原函数的功能。使用@装饰器名语法或在函数定义前添加@decorator。"},
            {"question": "Python中的GIL是什么？它如何影响多线程编程？", 
             "topic": "Python并发", 
             "answer": "GIL是全局解释器锁，确保同一时刻只有一个线程执行Python字节码。在CPU密集型任务中，多线程无法利用多核优势；对于I/O密集型任务，由于GIL在等待时会释放，仍可使用多线程提升性能。"},
        ],
        "java": [
            {"question": "Java中的反射机制是什么？如何使用？", 
             "topic": "Java高级特性", 
             "answer": "反射是在运行时动态获取类的信息（属性、方法、构造函数）并进行操作的能力。通过Class.forName()或getClass()获取Class对象，再使用getMethod()等方法调用。"},
            {"question": "Spring框架中的IoC和DI是什么？", 
             "topic": "Spring框架", 
             "answer": "IoC（控制反转）是将对象的创建和管理权交给容器；DI（依赖注入）是IoC的具体实现方式，通过构造函数、setter或注解自动注入依赖对象。"},
        ],
        "javascript": [
            {"question": "JavaScript中的闭包是什么？有什么应用场景？", 
             "topic": "JavaScript核心概念", 
             "answer": "闭包是函数能够访问其词法作用域之外的变量的能力。应用场景包括：数据私有化、函数柯里化、回调函数、防抖和节流等。"},
            {"question": "async/await和Promise的区别是什么？", 
             "topic": "JavaScript异步编程", 
             "answer": "async/await是Promise的语法糖，让异步代码看起来像同步代码。async函数返回Promise，await必须用在async函数内，用于等待Promise解决。"},
        ],
        "mysql": [
            {"question": "MySQL中的索引有哪些类型？各自的特点是什么？", 
             "topic": "数据库索引", 
             "answer": "主键索引（唯一且非空）、唯一索引（唯一可空）、普通索引、全文索引。InnoDB还支持B+树索引和哈希索引。B+树索引适合范围查询，哈希索引适合精确匹配。"},
            {"question": "什么是事务的ACID特性？如何保证？", 
             "topic": "数据库事务", 
             "answer": "ACID即原子性、一致性、隔离性、持久性。InnoDB通过MVCC和锁机制保证隔离性，通过redo log和undo log保证持久性和原子性。"},
        ],
        "docker": [
            {"question": "Docker和虚拟机的区别是什么？", 
             "topic": "容器技术", 
             "answer": "Docker容器共享宿主机内核，轻量级、启动快、资源占用少；虚拟机包含完整操作系统，隔离性强但资源占用大、启动慢。"},
            {"question": "Dockerfile中的CMD和ENTRYPOINT有什么区别？", 
             "topic": "Dockerfile", 
             "answer": "CMD提供默认命令，可被docker run参数覆盖；ENTRYPOINT将容器配置为可执行文件，其参数不可被覆盖但可通过--entrypoint覆盖。"},
        ]
    }
    
    # 根据简历和岗位技能选择题目
    all_skills = set(s.lower() for s in resume_skills + job_skills)
    
    for skill, qs in skill_questions.items():
        if any(skill.lower() in s for s in all_skills):
            questions.extend(qs)
    
    # 如果没有匹配，添加通用题目
    if not questions:
        questions = [
            {"question": "介绍一下你最熟悉的项目，你在其中担任什么角色？",
             "topic": "项目经验", 
             "answer": "按STAR法则描述：S(情境)项目背景、T(任务)你的职责、A(行动)具体工作、R(结果)项目成果"},
            {"question": "遇到技术难题时，你通常如何解决？",
             "topic": "问题解决能力", 
             "answer": "思路：定位问题->分析原因->查阅资料/求助->尝试解决->总结复盘"}
        ]
    
    return questions[:10]


def generate_behavioral_questions() -> List[Dict[str, str]]:
    """
    生成行为面试题（STAR法则类）
    
    Returns:
        行为面试题列表
    """
    return [
        {
            "question": "描述一个你解决过的最具挑战性的技术问题。",
            "topic": "问题解决能力",
            "answer": "使用STAR法则：描述问题背景、你的分析过程、采取的具体行动、最终结果和学到的经验。"
        },
        {
            "question": "你如何在团队中推动一个技术方案的落地？",
            "topic": "团队协作",
            "answer": "可以从：提出方案->争取资源->协调分工->进度跟踪->总结复盘几个方面回答。"
        },
        {
            "question": "当你的技术方案与其他同事意见不一致时，你会怎么做？",
            "topic": "沟通能力",
            "answer": "先倾听对方观点->用数据和逻辑支持自己的方案->寻求共识->必要时请上级决策。"
        },
        {
            "question": "你是如何保持技术成长的？最近学习了什么新技术？",
            "topic": "学习能力",
            "answer": "可以提及：官方文档学习、实战项目、技术博客、社区参与、持续关注新技术趋势等。"
        },
        {
            "question": "描述一次项目延期的情况，你从中学会了什么？",
            "topic": "项目管理",
            "answer": "诚实面对问题->分析延期原因->采取的补救措施->后续的改进方案。"
        }
    ]


def generate_job_specific_questions(target_job: Dict[str, Any]) -> List[Dict[str, str]]:
    """
    生成岗位特定面试题
    
    Args:
        target_job: 目标岗位
        
    Returns:
        岗位特定面试题
    """
    title = target_job.get('title', '')
    description = target_job.get('description', '')
    
    questions = []
    
    # 根据岗位类型添加特定问题
    if '后端' in title or '开发' in title:
        questions.append({
            "question": "如何设计一个高并发的系统架构？请描述你的思路。",
            "topic": "系统设计",
            "answer": "可以从：负载均衡、缓存、异步处理、数据库优化、CDN、微服务拆分等角度回答。"
        })
        questions.append({
            "question": "RESTful API设计的最佳实践有哪些？",
            "topic": "API设计",
            "answer": "使用HTTP方法表示操作、版本控制、统一的错误响应格式、分页、认证授权等。"
        })
    
    if '前端' in title:
        questions.append({
            "question": "如何优化网页性能？请列举具体方法。",
            "topic": "性能优化",
            "answer": "减少HTTP请求、代码压缩、懒加载、CDN、缓存、SSR、代码分割等。"
        })
    
    if 'AI' in title or '算法' in title:
        questions.append({
            "question": "你了解的深度学习优化器有哪些？各自的优缺点是什么？",
            "topic": "机器学习",
            "answer": "SGD（收敛慢但稳定）、Adam（收敛快但泛化差）、RMSprop等。"
        })
        questions.append({
            "question": "如何处理数据不平衡问题？",
            "topic": "数据处理",
            "answer": "过采样、欠采样、SMOTE、类别权重调整、集成方法等。"
        })
    
    return questions


def interview_preparer(resume_info: Dict[str, Any],
                      target_job: Dict[str, Any] = None) -> Dict[str, Any]:
    """
    模拟面试Skill主函数
    
    功能：基于简历和目标岗位生成针对性面试题与回答要点
    
    Args:
        resume_info: 简历信息（来自resume_parser）
        target_job: 目标岗位信息（可选）
        
    Returns:
        面试准备内容，包含：
        - technical_questions: 技术面试题
        - behavioral_questions: 行为面试题
        - job_specific_questions: 岗位特定面试题
        - preparation_tips: 面试准备建议
    """
    result = {
        "success": True,
        "candidate_name": resume_info.get('name', '候选人'),
        "summary": "以下是为您生成的面试准备内容"
    }
    
    # 生成行为面试题（通用）
    result['behavioral_questions'] = generate_behavioral_questions()
    
    if target_job:
        job_title = target_job.get('title', '目标岗位')
        result['target_position'] = job_title
        
        # 生成技术面试题
        try:
            llm_client = LLMClient()
            result['technical_questions'] = generate_technical_questions(
                resume_info, target_job, llm_client
            )
        except Exception as e:
            result['technical_questions'] = generate_basic_technical_questions(
                resume_info.get('skills', []),
                target_job.get('requirements', {}).get('skills', [])
            )
            result['note'] = f"使用基础题库（LLM增强失败: {str(e)}）"
        
        # 生成岗位特定面试题
        result['job_specific_questions'] = generate_job_specific_questions(target_job)
        
        # 生成面试准备建议
        result['preparation_tips'] = [
            f"仔细阅读{job_title}的职位要求，确保理解岗位职责",
            "复习简历中提到的所有项目和技术点",
            "准备1-2个深入讲解的项目案例",
            "练习算法题，重点关注数组、链表、树等基础数据结构",
            "准备一些反问面试官的问题，显示你的兴趣"
        ]
        
    else:
        # 无目标岗位时
        result['technical_questions'] = [
            {
                "question": "请介绍一下你自己",
                "topic": "自我介绍",
                "answer": "用2-3分钟概述教育背景、关键技能、项目经验和职业目标。"
            },
            {
                "question": "你最擅长的技术是什么？",
                "topic": "技术能力",
                "answer": "选择一个你最熟悉的领域，详细说明项目经验和深度理解。"
            }
        ]
        result['preparation_tips'] = [
            "请先上传简历并选择目标岗位",
            "系统将为您生成更有针对性的面试题"
        ]
    
    return result


# 测试
if __name__ == "__main__":
    sample_resume = {
        "name": "张三",
        "skills": ["Python", "Django", "MySQL", "Redis", "Docker"],
        "projects": [
            {"name": "电商后台系统", "description": "使用Django开发的电商后台管理系统"}
        ]
    }
    
    target_job = {
        "title": "Python后端开发工程师",
        "description": "负责后端服务开发与维护",
        "requirements": {
            "skills": ["Python", "Django", "Flask", "MySQL", "Redis", "Docker"]
        }
    }
    
    result = interview_preparer(sample_resume, target_job)
    print("面试题生成结果:")
    print(f"技术题数量: {len(result.get('technical_questions', []))}")
    print(f"行为题数量: {len(result.get('behavioral_questions', []))}")

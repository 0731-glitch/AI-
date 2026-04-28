# 简历解析工具 - Skill 1
# 功能：从TXT/PDF简历中提取结构化信息

import re
from typing import Dict, Any, Optional
from engine.llm_client import LLMClient
from utils.text_utils import clean_text, extract_skills, extract_education


def extract_resume_text(file_content: bytes, file_type: str) -> str:
    """
    从文件内容中提取文本
    
    Args:
        file_content: 文件字节内容
        file_type: 文件类型 (txt, pdf)
        
    Returns:
        提取的文本内容
    """
    if file_type.lower() == 'txt':
        try:
            return file_content.decode('utf-8')
        except UnicodeDecodeError:
            return file_content.decode('gbk', errors='ignore')
    
    elif file_type.lower() == 'pdf':
        # 使用PyPDF2提取PDF文本
        try:
            from PyPDF2 import PdfReader
            import io
            
            pdf_file = io.BytesIO(file_content)
            reader = PdfReader(pdf_file)
            text = ""
            
            for page in reader.pages:
                text += page.extract_text() + "\n"
            
            return text
        except Exception as e:
            return f"PDF解析失败: {str(e)}"
    
    return ""


def parse_resume_with_llm(resume_text: str, llm_client: LLMClient) -> Dict[str, Any]:
    """
    使用LLM解析简历，提取结构化信息
    
    Args:
        resume_text: 简历文本
        llm_client: LLM客户端
        
    Returns:
        结构化的简历信息
    """
    system_prompt = """你是一个专业的简历分析助手。请从简历文本中提取以下结构化信息，并以JSON格式输出：

{
    "name": "姓名",
    "email": "邮箱",
    "phone": "电话",
    "education": [
        {
            "school": "学校名称",
            "degree": "学历",
            "major": "专业",
            "duration": "时间范围"
        }
    ],
    "skills": ["技能1", "技能2", ...],
    "experience": [
        {
            "company": "公司名称",
            "position": "职位",
            "duration": "时间范围",
            "description": "工作描述"
        }
    ],
    "projects": [
        {
            "name": "项目名称",
            "role": "角色",
            "description": "项目描述",
            "tech_stack": ["技术栈"]
        }
    ],
    "summary": "简历摘要（100字以内）"
}

请严格按照JSON格式输出，不要添加任何解释。"""


def extract_structured_info(text: str) -> Dict[str, Any]:
    """
    基于规则提取简历结构化信息
    
    Args:
        text: 简历文本
        
    Returns:
        结构化信息字典
    """
    result = {
        "name": "",
        "email": "",
        "phone": "",
        "education": [],
        "skills": [],
        "experience": [],
        "projects": [],
        "summary": ""
    }
    
    # 提取姓名（通常在第一行）
    lines = text.split('\n')
    if lines:
        result["name"] = lines[0].strip()
    
    # 提取邮箱
    email_pattern = r'[\w.-]+@[\w.-]+\.\w+'
    emails = re.findall(email_pattern, text)
    if emails:
        result["email"] = emails[0]
    
    # 提取电话
    phone_pattern = r'1[3-9]\d{9}'
    phones = re.findall(phone_pattern, text)
    if phones:
        result["phone"] = phones[0]
    
    # 提取技能
    result["skills"] = extract_skills(text)
    
    # 提取教育背景
    education = extract_education(text)
    if education:
        result["education"].append(education)
    
    # 提取项目经历（简单模式匹配）
    project_section = re.search(r'项目经历[：:]*\s*(.*?)(?=工作经历|$)', text, re.DOTALL | re.IGNORECASE)
    if project_section:
        result["projects"].append({
            "name": "待命名项目",
            "description": project_section.group(1).strip()[:200]
        })
    
    # 提取工作经验
    exp_section = re.search(r'工作经历[：:]*\s*(.*?)(?=项目|$)', text, re.DOTALL | re.IGNORECASE)
    if exp_section:
        result["experience"].append({
            "description": exp_section.group(1).strip()[:200]
        })
    
    return result


def resume_parser(file_content: bytes = None, file_type: str = "txt", 
                   resume_text: str = None) -> Dict[str, Any]:
    """
    简历解析Skill主函数
    
    功能：支持TXT和简单PDF简历上传，提取文本并结构化解析关键信息
    
    Args:
        file_content: 文件字节内容（可选）
        file_type: 文件类型 (txt, pdf)
        resume_text: 直接传入的简历文本（可选）
        
    Returns:
        结构化的简历信息字典，包含：
        - name: 姓名
        - email: 邮箱
        - phone: 电话
        - education: 教育背景列表
        - skills: 技能列表
        - experience: 工作经验列表
        - projects: 项目经历列表
        - summary: 简历摘要
    """
    # 提取文本
    if resume_text:
        text = resume_text
    elif file_content:
        text = extract_resume_text(file_content, file_type)
    else:
        return {
            "success": False,
            "error": "请提供文件内容或简历文本"
        }
    
    # 清理文本
    text = clean_text(text)
    
    # 使用规则提取基础信息
    structured_info = extract_structured_info(text)
    
    # 尝试使用LLM进行深度解析（如果可用）
    try:
        llm_client = LLMClient()
        result = parse_resume_with_llm(text, llm_client)
        
        # 合并结果
        if result and isinstance(result, dict):
            structured_info.update(result)
            structured_info["success"] = True
    except Exception as e:
        # 如果LLM调用失败，使用规则提取结果
        structured_info["success"] = True
        structured_info["note"] = f"基础解析完成（LLM增强失败: {str(e)}）"
    
    # 添加原始文本
    structured_info["raw_text"] = text[:1000]  # 保留前1000字符
    
    return structured_info


# 测试用示例
if __name__ == "__main__":
    sample_resume = """
    张三
    18888888888
    zhangsan@email.com
    
    教育背景：
    北京大学 计算机科学与技术 硕士 2020-2023
    清华大学 软件工程 本科 2016-2020
    
    技能：
    Python, Java, JavaScript, React, Vue, MySQL, MongoDB, Docker, Git
    
    项目经历：
    1. 电商平台后台管理系统
       使用Spring Boot + Vue开发，实现用户管理、商品管理等功能
    
    2. 智能推荐系统
       使用Python + TensorFlow开发，实现商品推荐算法
    
    工作经历：
    字节跳动 后端开发工程师 2023-至今
    负责抖音直播平台后端开发
    """
    
    result = resume_parser(resume_text=sample_resume)
    print("解析结果:")
    for key, value in result.items():
        print(f"  {key}: {value}")

# 文本处理工具
import re
from typing import List, Dict, Any


def clean_text(text: str) -> str:
    """
    清理文本，去除多余空白字符
    
    Args:
        text: 原始文本
        
    Returns:
        清理后的文本
    """
    # 去除多余空白
    text = re.sub(r'\s+', ' ', text)
    # 去除首尾空白
    text = text.strip()
    return text


def split_sentences(text: str) -> List[str]:
    """
    简单分句
    
    Args:
        text: 输入文本
        
    Returns:
        句子列表
    """
    # 按常见分隔符分句
    sentences = re.split(r'[。！？\n]+', text)
    return [s.strip() for s in sentences if s.strip()]


def extract_section(text: str, section_name: str) -> str:
    """
    提取文本中的特定章节
    
    Args:
        text: 原始文本
        section_name: 章节名称（如"教育背景"、"工作经历"）
        
    Returns:
        章节内容
    """
    # 常见的章节标题模式
    patterns = [
        rf'{section_name}[：:]*\s*(.*?)(?=\n[A-Z]{{2}}|\n\d、|\n第|\Z)',
        rf'{section_name}\s*\n(.*?)(?=\n[A-Z]{{2}}|\Z)',
    ]
    
    for pattern in patterns:
        match = re.search(pattern, text, re.DOTALL | re.IGNORECASE)
        if match:
            return match.group(1).strip()
    
    return ""


def extract_skills(text: str) -> List[str]:
    """
    从文本中提取技能关键词
    
    Args:
        text: 输入文本
        
    Returns:
        技能列表
    """
    # 常见技术技能模式
    skill_patterns = [
        # 编程语言
        r'\b(Python|Java|JavaScript|C\+\+|Go|Rust|TypeScript|React|Vue|Angular)\b',
        # 框架
        r'\b(Spring|Django|Flask|FastAPI|Node\.js|Express|Next\.js)\b',
        # 数据库
        r'\b(MySQL|PostgreSQL|MongoDB|Redis|Elasticsearch|SQLite)\b',
        # 工具
        r'\b(Git|Docker|Kubernetes|AWS|Azure|GCP|Jenkins|CI/CD)\b',
        # AI/ML
        r'\b(TensorFlow|PyTorch|Scikit-learn|Pandas|NumPy|LLM|RAG|Agent)\b',
    ]
    
    skills = set()
    for pattern in skill_patterns:
        matches = re.findall(pattern, text, re.IGNORECASE)
        skills.update(matches)
    
    return sorted(list(skills))


def extract_education(text: str) -> Dict[str, str]:
    """
    提取教育背景信息
    
    Args:
        text: 简历文本
        
    Returns:
        教育背景字典
    """
    education = {}
    
    # 提取学校
    school_patterns = [
        r'(?:毕业于|就读于)([^，,]+)',
        r'([^，,]+?(?:大学|学院|学校))',
    ]
    for pattern in school_patterns:
        match = re.search(pattern, text)
        if match:
            education['school'] = match.group(1).strip()
            break
    
    # 提取学历
    degree_patterns = [
        r'(博士|硕士|本科|学士|专科)',
        r'(Ph\.?D\.?|Master|Bachelor)',
    ]
    for pattern in degree_patterns:
        match = re.search(pattern, text)
        if match:
            education['degree'] = match.group(1).strip()
            break
    
    # 提取专业
    major_patterns = [
        r'专业[：:]?\s*([^，,]+)',
        r'([^，,]+(?:专业|工程|科学)）?',
    ]
    for pattern in major_patterns:
        match = re.search(pattern, text)
        if match:
            education['major'] = match.group(1).strip()
            break
    
    return education


def calculate_text_similarity(text1: str, text2: str, vectorizer) -> float:
    """
    计算两个文本的相似度
    
    Args:
        text1: 文本1
        text2: 文本2
        vectorizer: sklearn向量化器
        
    Returns:
        相似度分数 (0-1)
    """
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
    
    # 构建TF-IDF向量
    tfidf_matrix = vectorizer.fit_transform([text1, text2])
    
    # 计算余弦相似度
    similarity = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
    
    return float(similarity)


def format_json_output(data: Dict[str, Any], indent: int = 2) -> str:
    """
    格式化JSON输出
    
    Args:
        data: 数据字典
        indent: 缩进空格数
        
    Returns:
        格式化的JSON字符串
    """
    import json
    return json.dumps(data, ensure_ascii=False, indent=indent)


def truncate_text(text: str, max_length: int = 100, suffix: str = "...") -> str:
    """
    截断过长的文本
    
    Args:
        text: 输入文本
        max_length: 最大长度
        suffix: 截断后缀
        
    Returns:
        截断后的文本
    """
    if len(text) <= max_length:
        return text
    return text[:max_length - len(suffix)] + suffix


def extract_keywords(text: str, top_n: int = 10) -> List[str]:
    """
    提取文本关键词（简单实现）
    
    Args:
        text: 输入文本
        top_n: 返回关键词数量
        
    Returns:
        关键词列表
    """
    # 移除停用词
    stopwords = {'的', '是', '在', '和', '了', '有', '我', '他', '她', '它', 
                 '这', '那', '个', '们', '与', '及', '或', '等', '为', '以',
                 '及', '对', '于', '上', '下', '中', '年', '月', '日', '时'}
    
    # 分词（简单按标点和空格分割）
    words = re.findall(r'[\w]+', text)
    
    # 过滤停用词和短词
    words = [w for w in words if w not in stopwords and len(w) > 1]
    
    # 统计词频
    word_freq = {}
    for word in words:
        word_freq[word] = word_freq.get(word, 0) + 1
    
    # 按频率排序
    sorted_words = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)
    
    return [word for word, _ in sorted_words[:top_n]]

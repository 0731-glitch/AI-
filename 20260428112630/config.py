# 配置文件
import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# LLM配置
class LLMConfig:
    # 通义千问API配置
    DASHSCOPE_API_KEY = os.getenv("DASHSCOPE_API_KEY", "")
    DASHSCOPE_BASE_URL = "https://dashscope.aliyuncs.com/compatible-mode/v1"
    
    # OpenAI API配置（备用）
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
    OPENAI_BASE_URL = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")
    
    # 模型配置
    DEFAULT_MODEL = "qwen-plus"  # 通义千问plus模型
    EMBEDDING_MODEL = "text-embedding-v3"  # 向量嵌入模型
    
    # 温度参数
    TEMPERATURE = 0.7
    MAX_TOKENS = 2000

# 路径配置
class PathConfig:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    DATA_DIR = os.path.join(BASE_DIR, "data")
    JOBS_DATABASE_PATH = os.path.join(DATA_DIR, "jobs_database.json")

# 匹配配置
class MatchConfig:
    TOP_N_JOBS = 5  # 返回前N个匹配岗位
    MIN_MATCH_SCORE = 0.3  # 最低匹配分数阈值
    SKILL_WEIGHT = 0.4  # 技能权重
    EXPERIENCE_WEIGHT = 0.3  # 经验权重
    EDUCATION_WEIGHT = 0.3  # 教育背景权重

# Streamlit配置
class StreamlitConfig:
    PAGE_TITLE = "AI求职与职业发展助手"
    PAGE_ICON = "🎯"
    LAYOUT = "wide"

# AI求职与职业发展助手

基于Python的智能求职辅助系统，围绕"岗位分析-简历优化-人岗匹配-职业规划"构建完整的求职流程闭环。

## 项目简介

本系统区别于普通Chatbot，具备明确业务场景、结构化处理流程和外部数据支撑，提供从简历解析到职业规划的完整求职辅助服务。

## 核心功能

- 📄 **简历解析** - 支持TXT/PDF简历上传，智能提取教育背景、技能、项目经历
- 🔍 **人岗匹配** - 基于文本相似度计算简历与岗位的匹配度，输出差距分析
- ✨ **简历优化** - 结合岗位需求生成结构化的简历修改建议
- 🎯 **模拟面试** - 基于简历和目标岗位生成针对性面试题与回答要点
- 📈 **职业规划** - 结合岗位趋势生成入门-进阶的职业发展路线

## 技术栈

- **前端**: Streamlit
- **后端**: Python
- **LLM**: 通义千问API / OpenAI API
- **NLP**: sklearn文本向量化、numpy数值计算
- **知识库**: 本地JSON文件

## 项目结构

```
job_assistant/
├── main.py                 # Streamlit主应用入口
├── config.py              # 配置文件
├── data/
│   └── jobs_database.json # 岗位知识库
├── skills/
│   ├── __init__.py
│   ├── resume_parser.py    # 简历解析工具
│   ├── skill_matcher.py    # 人岗匹配工具
│   ├── resume_optimizer.py # 简历优化工具
│   ├── interview_preparer.py # 模拟面试工具
│   └── career_planner.py   # 职业规划工具
├── engine/
│   ├── __init__.py
│   ├── llm_client.py       # LLM调用封装
│   └── agent.py            # Agent调度引擎
├── utils/
│   ├── __init__.py
│   └── text_utils.py       # 文本处理工具
└── docs/
    └── 项目说明文档.md
```

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置API密钥

创建 `.env` 文件，添加以下配置：

```env
# 通义千问API
DASHSCOPE_API_KEY=your_api_key_here

# 或者使用OpenAI API
OPENAI_API_KEY=your_api_key_here
OPENAI_BASE_URL=https://api.openai.com/v1
```

### 3. 运行应用

```bash
streamlit run main.py
```

## NLP任务说明

本系统实现了以下3项NLP典型任务：

1. **信息抽取 (Information Extraction)**
   - 从非结构化简历文本中提取关键信息
   - 包括：教育背景、技术技能、项目经历、工作经验

2. **文本匹配 (Text Matching)**
   - 基于TF-IDF向量化计算简历与岗位的语义相似度
   - 技能匹配度分析、差距识别

3. **文本生成 (Text Generation)**
   - 简历优化建议生成
   - 面试题与回答要点生成
   - 职业发展规划建议生成

## Skills能力封装

系统将核心功能封装为5个独立的Skills模块：

| Skill | 功能 | 输入 | 输出 |
|-------|------|------|------|
| resume_parser | 简历解析 | TXT/PDF文件 | 结构化JSON |
| skill_matcher | 人岗匹配 | 简历+岗位 | 匹配度+差距分析 |
| resume_optimizer | 简历优化 | 简历+岗位 | 优化建议列表 |
| interview_preparer | 面试准备 | 简历+岗位 | 面试题+回答要点 |
| career_planner | 职业规划 | 岗位 | 发展路线图 |

## Agent调度逻辑

Agent调度器根据用户选择的功能，自动识别并调度对应的Skills工具：

```
用户请求 → 意图识别 → Skill调度 → 结果整合 → 返回用户
```

支持的功能路由：
- 简历上传 → resume_parser
- 岗位匹配 → skill_matcher
- 简历优化 → resume_optimizer
- 面试准备 → interview_preparer
- 职业规划 → career_planner

## 与普通Chatbot的区别

| 维度 | 普通Chatbot | 本系统 |
|------|-------------|--------|
| 交互方式 | 自由对话 | 结构化业务流程 |
| 处理逻辑 | 无明确流程 | 6大模块有序执行 |
| 结果输出 | 泛泛建议 | 可落地的结构化输出 |
| 数据支撑 | 无外部数据 | 岗位知识库支撑 |
| 任务类型 | 纯问答 | 融合3大NLP任务 |

## 课程要求对照

✅ 技术栈：Python + Streamlit  
✅ 核心技术：大模型调用、轻量化RAG、Skills封装、Agent调度  
✅ NLP任务：信息抽取、文本匹配、文本生成  
✅ 区别于Chatbot：具备明确业务流程和结构化输出  

## 适用场景

- 应届毕业生求职准备
- 转行者技能梳理
- 职场人简历优化
- 技术面试准备
- 职业发展路径规划

## License

MIT License

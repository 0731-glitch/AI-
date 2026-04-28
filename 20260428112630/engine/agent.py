# Agent调度引擎
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from typing import Dict, Any, List, Optional, Callable
from dataclasses import dataclass
from enum import Enum

from engine.llm_client import LLMClient


class TaskType(Enum):
    """任务类型枚举"""
    RESUME_PARSE = "resume_parser"
    SKILL_MATCH = "skill_matcher"
    RESUME_OPTIMIZE = "resume_optimizer"
    INTERVIEW_PREPARE = "interview_preparer"
    CAREER_PLAN = "career_planner"


@dataclass
class TaskResult:
    """任务执行结果"""
    success: bool
    task_type: str
    data: Any
    message: str = ""
    error: Optional[str] = None


class SkillRegistry:
    """Skill注册表"""
    
    def __init__(self):
        self._skills: Dict[str, Callable] = {}
    
    def register(self, name: str, skill_func: Callable):
        """注册Skill"""
        self._skills[name] = skill_func
    
    def get(self, name: str) -> Optional[Callable]:
        """获取Skill"""
        return self._skills.get(name)
    
    def list_skills(self) -> List[str]:
        """列出所有注册的Skill"""
        return list(self._skills.keys())


class Agent:
    """Agent调度器"""
    
    def __init__(self):
        self.skill_registry = SkillRegistry()
        self.llm_client = LLMClient()
        self._register_default_skills()
    
    def _register_default_skills(self):
        """注册默认Skills"""
        # 延迟导入避免循环依赖
        from skills.resume_parser import resume_parser
        from skills.skill_matcher import skill_matcher
        from skills.resume_optimizer import resume_optimizer
        from skills.interview_preparer import interview_preparer
        from skills.career_planner import career_planner
        
        self.skill_registry.register("resume_parser", resume_parser)
        self.skill_registry.register("skill_matcher", skill_matcher)
        self.skill_registry.register("resume_optimizer", resume_optimizer)
        self.skill_registry.register("interview_preparer", interview_preparer)
        self.skill_registry.register("career_planner", career_planner)
    
    def register_skill(self, name: str, skill_func: Callable):
        """注册自定义Skill"""
        self.skill_registry.register(name, skill_func)
    
    def execute_task(self, task_type: str, **kwargs) -> TaskResult:
        """
        执行指定类型的任务
        
        Args:
            task_type: 任务类型标识
            **kwargs: 任务参数
            
        Returns:
            TaskResult: 任务执行结果
        """
        skill = self.skill_registry.get(task_type)
        
        if skill is None:
            return TaskResult(
                success=False,
                task_type=task_type,
                data=None,
                error=f"未找到任务类型: {task_type}"
            )
        
        try:
            result = skill(**kwargs)
            return TaskResult(
                success=True,
                task_type=task_type,
                data=result,
                message="任务执行成功"
            )
        except Exception as e:
            return TaskResult(
                success=False,
                task_type=task_type,
                data=None,
                error=f"任务执行失败: {str(e)}"
            )
    
    def execute_workflow(self, workflow: List[Dict[str, Any]]) -> List[TaskResult]:
        """
        执行工作流（多个任务的顺序执行）
        
        Args:
            workflow: 工作流定义，格式为 [{"task": "task_type", "params": {...}}, ...]
            
        Returns:
            List[TaskResult]: 所有任务的结果列表
        """
        results = []
        for step in workflow:
            task_type = step.get("task")
            params = step.get("params", {})
            
            result = self.execute_task(task_type, **params)
            results.append(result)
            
            # 如果任务失败，可以选择停止工作流
            if not result.success and step.get("stop_on_error", False):
                break
        
        return results
    
    def get_intent_from_text(self, text: str) -> Optional[str]:
        """
        从用户输入中识别意图
        
        Args:
            text: 用户输入文本
            
        Returns:
            识别到的任务类型，未识别到返回None
        """
        intent_prompt = f"""你是一个意图识别助手。请根据用户的输入判断用户想要执行什么操作。

用户输入: {text}

可选的操作类型:
- resume_parser: 简历解析（上传简历、解析简历内容）
- skill_matcher: 岗位匹配（分析简历与岗位的匹配度）
- resume_optimizer: 简历优化（生成简历修改建议）
- interview_preparer: 面试准备（生成面试题和回答要点）
- career_planner: 职业规划（生成职业发展路线）

请直接输出任务类型名称，不要输出其他内容。如果无法判断，输出"unknown"。
"""
        
        response = self.llm_client.generate(intent_prompt).strip().lower()
        
        # 标准化返回结果
        intent_mapping = {
            "resume_parser": "resume_parser",
            "skill_matcher": "skill_matcher",
            "resume_optimizer": "resume_optimizer",
            "interview_preparer": "interview_preparer",
            "career_planner": "career_planner",
        }
        
        return intent_mapping.get(response, None)
    
    def list_available_skills(self) -> List[Dict[str, str]]:
        """获取所有可用的Skills列表"""
        skills_info = {
            "resume_parser": {
                "name": "简历解析",
                "description": "解析TXT/PDF简历，提取教育背景、技能、项目经历等信息"
            },
            "skill_matcher": {
                "name": "人岗匹配",
                "description": "计算简历与岗位的匹配度，分析技能差距"
            },
            "resume_optimizer": {
                "name": "简历优化",
                "description": "根据目标岗位生成简历修改建议"
            },
            "interview_preparer": {
                "name": "模拟面试",
                "description": "生成针对性的面试题和回答要点"
            },
            "career_planner": {
                "name": "职业规划",
                "description": "生成从入门到进阶的职业发展路线"
            }
        }
        
        return [
            {"id": key, **value}
            for key, value in skills_info.items()
        ]


# 全局Agent实例
agent = Agent()

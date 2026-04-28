# LLM客户端封装
import json
import requests
from typing import Optional, Dict, Any, List
from config import LLMConfig


class LLMClient:
    """大语言模型客户端，支持通义千问和OpenAI API"""
    
    def __init__(self, provider: str = "dashscope"):
        """
        初始化LLM客户端
        
        Args:
            provider: "dashscope" (通义千问) 或 "openai"
        """
        self.provider = provider
        self.config = LLMConfig()
        
        if provider == "dashscope":
            self.base_url = self.config.DASHSCOPE_BASE_URL
            self.api_key = self.config.DASHSCOPE_API_KEY
        else:
            self.base_url = self.config.OPENAI_BASE_URL
            self.api_key = self.config.OPENAI_API_KEY
        
        self.model = self.config.DEFAULT_MODEL
        self.temperature = self.config.TEMPERATURE
        self.max_tokens = self.config.MAX_TOKENS
    
    def chat(self, messages: List[Dict[str, str]], 
             system_prompt: Optional[str] = None) -> str:
        """
        发送对话请求
        
        Args:
            messages: 消息列表，格式为 [{"role": "user", "content": "..."}]
            system_prompt: 系统提示词
            
        Returns:
            模型的回复文本
        """
        # 如果提供了系统提示词，添加到消息列表开头
        if system_prompt:
            messages = [{"role": "system", "content": system_prompt}] + messages
        
        if self.provider == "dashscope":
            return self._dashscope_chat(messages)
        else:
            return self._openai_chat(messages)
    
    def _dashscope_chat(self, messages: List[Dict[str, str]]) -> str:
        """通义千问API调用"""
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": self.temperature,
            "max_tokens": self.max_tokens
        }
        
        try:
            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers=headers,
                json=payload,
                timeout=60
            )
            response.raise_for_status()
            result = response.json()
            return result["choices"][0]["message"]["content"]
        except requests.exceptions.RequestException as e:
            return f"API请求失败: {str(e)}"
        except (KeyError, IndexError) as e:
            return f"解析响应失败: {str(e)}"
    
    def _openai_chat(self, messages: List[Dict[str, str]]) -> str:
        """OpenAI API调用"""
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": self.temperature,
            "max_tokens": self.max_tokens
        }
        
        try:
            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers=headers,
                json=payload,
                timeout=60
            )
            response.raise_for_status()
            result = response.json()
            return result["choices"][0]["message"]["content"]
        except requests.exceptions.RequestException as e:
            return f"API请求失败: {str(e)}"
        except (KeyError, IndexError) as e:
            return f"解析响应失败: {str(e)}"
    
    def generate(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """
        简化调用方式，直接传入提示词
        
        Args:
            prompt: 用户提示词
            system_prompt: 系统提示词
            
        Returns:
            模型回复
        """
        messages = [{"role": "user", "content": prompt}]
        return self.chat(messages, system_prompt)
    
    def set_model(self, model: str):
        """设置模型"""
        self.model = model
    
    def set_temperature(self, temperature: float):
        """设置温度参数"""
        self.temperature = temperature
    
    def check_connection(self) -> Dict[str, Any]:
        """检查API连接状态"""
        if not self.api_key:
            return {"status": "error", "message": "未配置API密钥"}
        
        try:
            response = self.generate("你好", system_prompt="请简短回复")
            if "失败" in response or "错误" in response:
                return {"status": "error", "message": response}
            return {"status": "success", "message": "API连接正常"}
        except Exception as e:
            return {"status": "error", "message": str(e)}


# 全局LLM客户端实例
llm_client = LLMClient()

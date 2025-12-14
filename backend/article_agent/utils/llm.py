"""
LLM工具模块
提供大语言模型的初始化和获取功能
"""
from typing import Optional
from langchain_openai import ChatOpenAI
from langchain_anthropic import ChatAnthropic
from ..core.config import Config

def get_llm(model_provider: Optional[str] = None):
    """
    根据配置获取大模型实例
    
    功能：根据指定的模型提供商创建对应的LLM实例
    支持豆包（doubao）、DeepSeek和Claude（Anthropic）三种模型提供商
    
    Args:
        model_provider: 模型提供商，如果为None则使用Config.DEFAULT_PROVIDER
            - "doubao": 使用豆包API（字节跳动）
            - "deepseek": 使用DeepSeek API
            - "claude" 或 "anthropic": 使用Claude API（Anthropic）
    
    Returns:
        ChatOpenAI实例，配置了相应的API密钥、模型和参数
    
    Raises:
        ValueError: 如果API密钥未设置或提供商不支持
    """
    provider = model_provider or Config.DEFAULT_PROVIDER
    
    if provider == "doubao":
        # 豆包API使用OpenAI兼容接口
        api_key = Config.DOUBAO_API_KEY.strip() if Config.DOUBAO_API_KEY else None
        if not api_key:
            raise ValueError("DOUBAO_API_KEY 未设置或为空")
        
        # 确保base_url格式正确（去除末尾的斜杠）
        base_url = Config.DOUBAO_BASE_URL.rstrip('/')
        
        return ChatOpenAI(
            api_key=api_key,
            base_url=base_url,
            model=Config.DOUBAO_MODEL,
            temperature=Config.TEMPERATURE,
            max_tokens=Config.MAX_TOKENS,
        )
    elif provider == "deepseek":
        # DeepSeek API使用OpenAI兼容接口
        api_key = Config.DEEPSEEK_API_KEY.strip() if Config.DEEPSEEK_API_KEY else None
        if not api_key:
            raise ValueError("DEEPSEEK_API_KEY 未设置或为空")
        
        return ChatOpenAI(
            api_key=api_key,
            base_url=Config.DEEPSEEK_BASE_URL,
            model=Config.DEEPSEEK_MODEL,
            temperature=Config.TEMPERATURE,
            max_tokens=Config.MAX_TOKENS,
        )
    elif provider == "claude" or provider == "anthropic":
        # Claude API (Anthropic)
        api_key = Config.ANTHROPIC_API_KEY.strip() if Config.ANTHROPIC_API_KEY else None
        if not api_key:
            raise ValueError("ANTHROPIC_API_KEY 未设置或为空")
        
        return ChatAnthropic(
            api_key=api_key,
            model=Config.ANTHROPIC_MODEL,
            temperature=Config.TEMPERATURE,
            max_tokens=Config.MAX_TOKENS,
        )
    elif provider == "qwen":
        # Qwen (通义千问) API使用OpenAI兼容接口
        api_key = Config.QWEN_API_KEY.strip() if Config.QWEN_API_KEY else None
        if not api_key:
            raise ValueError("QWEN_API_KEY 未设置或为空")
        
        base_url = Config.QWEN_BASE_URL.rstrip('/')
        
        return ChatOpenAI(
            api_key=api_key,
            base_url=base_url,
            model=Config.QWEN_MODEL,
            temperature=Config.TEMPERATURE,
            max_tokens=Config.MAX_TOKENS,
        )
    else:
        raise ValueError(f"不支持的提供商: {provider}")


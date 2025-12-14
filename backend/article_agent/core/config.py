"""
配置管理模块
管理应用配置和API密钥
"""
import os
from typing import Optional
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()


class Config:
    """应用配置类"""
    
    # 豆包API配置（字节跳动）
    DOUBAO_API_KEY: Optional[str] = os.getenv("DOUBAO_API_KEY", "").strip() if os.getenv("DOUBAO_API_KEY") else None
    DOUBAO_MODEL: str = os.getenv("DOUBAO_MODEL", "doubao-seed-1-6-251015")
    DOUBAO_BASE_URL: str = os.getenv("DOUBAO_BASE_URL", "https://ark.cn-beijing.volces.com/api/v3")
    
    # Claude (Anthropic) 配置
    ANTHROPIC_API_KEY: Optional[str] = os.getenv("ANTHROPIC_API_KEY", "").strip() if os.getenv("ANTHROPIC_API_KEY") else None
    ANTHROPIC_MODEL: str = os.getenv("ANTHROPIC_MODEL", "claude-3-5-sonnet-20241022")
    
    # DeepSeek配置
    DEEPSEEK_API_KEY: Optional[str] = os.getenv("DEEPSEEK_API_KEY", "").strip() if os.getenv("DEEPSEEK_API_KEY") else None
    DEEPSEEK_MODEL: str = os.getenv("DEEPSEEK_MODEL", "deepseek-chat")
    DEEPSEEK_BASE_URL: str = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com/v1")
    
    # Qwen (通义千问) 配置
    QWEN_API_KEY: Optional[str] = os.getenv("QWEN_API_KEY", "").strip() if os.getenv("QWEN_API_KEY") else None
    QWEN_MODEL: str = os.getenv("QWEN_MODEL", "qwen-vl-plus")  # 默认使用 qwen-vl-plus 支持多模态
    QWEN_BASE_URL: str = os.getenv("QWEN_BASE_URL", "https://dashscope.aliyuncs.com/compatible-mode/v1")
    
    # 默认使用的模型提供商
    DEFAULT_PROVIDER: str = os.getenv("DEFAULT_PROVIDER", "qwen")  # 通义千问
    
    # 温度参数（控制输出的随机性）
    TEMPERATURE: float = float(os.getenv("TEMPERATURE", "0.7"))
    
    # 文章生成参数
    MAX_TOKENS: int = int(os.getenv("MAX_TOKENS", "4000"))
    
    @classmethod
    def validate(cls) -> bool:
        """验证配置是否完整"""
        if cls.DEFAULT_PROVIDER == "openai":
            if not cls.OPENAI_API_KEY:
                raise ValueError("OPENAI_API_KEY 未设置")
        elif cls.DEFAULT_PROVIDER == "doubao":
            if not cls.DOUBAO_API_KEY:
                raise ValueError("DOUBAO_API_KEY 未设置")
        elif cls.DEFAULT_PROVIDER == "deepseek":
            if not cls.DEEPSEEK_API_KEY:
                raise ValueError("DEEPSEEK_API_KEY 未设置")
        elif cls.DEFAULT_PROVIDER == "claude" or cls.DEFAULT_PROVIDER == "anthropic":
            if not cls.ANTHROPIC_API_KEY:
                raise ValueError("ANTHROPIC_API_KEY 未设置")
        elif cls.DEFAULT_PROVIDER == "qwen":
            if not cls.QWEN_API_KEY:
                raise ValueError("QWEN_API_KEY 未设置")
        else:
            raise ValueError(f"不支持的提供商: {cls.DEFAULT_PROVIDER}")
        return True


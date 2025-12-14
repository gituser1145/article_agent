"""
配置文件模块
集中管理项目配置，支持环境变量和默认值
"""
import os
from dotenv import load_dotenv
from pathlib import Path

# 加载环境变量
BASE_DIR = Path(__file__).resolve().parent
ENV_PATH = BASE_DIR / '.env'
load_dotenv(ENV_PATH)

class Config:
    """应用配置类"""
    
    # Flask配置
    SECRET_KEY = os.getenv('SECRET_KEY', 'your-secret-key-change-in-production')
    DEBUG = os.getenv('DEBUG', 'False').lower() == 'true'
    
    # 数据库配置
    DB_HOST = os.getenv('DB_HOST', '47.112.108.141')
    DB_PORT = int(os.getenv('DB_PORT', 3306))
    DB_USER = os.getenv('DB_USER', 'root')
    DB_PASSWORD = os.getenv('DB_PASSWORD', 'fe63266da1')
    DB_NAME = os.getenv('DB_NAME', 'hz_crm')
    
    # SQLAlchemy配置
    SQLALCHEMY_DATABASE_URI = f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ECHO = DEBUG
    SQLALCHEMY_POOL_SIZE = 10
    SQLALCHEMY_POOL_RECYCLE = 3600
    SQLALCHEMY_POOL_PRE_PING = True
    
    # LLM API配置
    DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY", "")
    BAILIAN_API_KEY = os.getenv("BAILIAN_API_KEY", "")
    HUOSHANFANGZHOU_API_KEY = os.getenv("HUOSHANFANGZHOU_API_KEY", "")
    TENCENT_API_KEY = os.getenv("TENCENT_API_KEY", "")
    ZHIPU_API_KEY = os.getenv("ZHIPU_API_KEY", "")
    KIMI_API_KEY = os.getenv("KIMI_API_KEY", "")
    OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "")
    DEFAULT_PROVIDER_O2GEO = os.getenv("DEFAULT_PROVIDER_O2GEO", "Kimi")
    DEFAULT_PROVIDER = os.getenv("DEFAULT_PROVIDER", "doubao")
    # 搜索API配置
    TAVILY_API_KEY = os.getenv("TAVILY_KEY", "")
    BOCHA_WEB_SEARCH_KEY = os.getenv("BOCHA_WEB_SEARCH_KEY", "")
    
    # 任务配置
    TASK_MAX_RETRIES = int(os.getenv("TASK_MAX_RETRIES", 3))
    TASK_TIMEOUT = int(os.getenv("TASK_TIMEOUT", 1800))  # 30分钟
    TASK_CLEANUP_DAYS = int(os.getenv("TASK_CLEANUP_DAYS", 30))  # 任务保留天数
    MAX_CONCURRENT_TASKS = int(os.getenv("MAX_CONCURRENT_TASKS", 5))
    MAX_WORKERS = int(os.getenv("MAX_WORKERS", 3))
    TASK_CHECK_INTERVAL = int(os.getenv("TASK_CHECK_INTERVAL", 5))  # 任务检查间隔（秒）
    
    # 文件上传配置
    UPLOAD_FOLDER = os.path.join(BASE_DIR, 'static', 'uploads')
    TEMP_FOLDER = os.path.join(BASE_DIR, 'static', 'temp')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB
    
    # CORS配置
    CORS_ORIGINS = os.getenv('CORS_ORIGINS', 'http://localhost:8080,http://localhost:3000').split(',')
    
    # JWT配置
    JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY', SECRET_KEY)
    JWT_ACCESS_TOKEN_EXPIRES = 48 * 3600  # 48小时
    
    # 日志配置
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    LOG_FILE = os.path.join(BASE_DIR, 'logs', 'app.log')
    LOG_MAX_BYTES = 10 * 1024 * 1024  # 10MB
    LOG_BACKUP_COUNT = 10
    
    # 分页配置
    PAGE_SIZE = 20
    MAX_PAGE_SIZE = 100
    
    # 注册邀请码配置
    REGISTRATION_INVITE_CODE = os.getenv('REGISTRATION_INVITE_CODE', 'GEO2025')
    
    # 管理员码配置
    ADMIN_CODE = os.getenv('ADMIN_CODE', 'ADMIN2025')
    @classmethod
    def init_app(cls, app):
        """初始化应用配置"""
        # 确保必要的目录存在
        os.makedirs(cls.UPLOAD_FOLDER, exist_ok=True)
        os.makedirs(cls.TEMP_FOLDER, exist_ok=True)
        os.makedirs(os.path.dirname(cls.LOG_FILE), exist_ok=True)


class DevelopmentConfig(Config):
    """开发环境配置"""
    DEBUG = True
    SQLALCHEMY_ECHO = False  # 关闭SQL日志，避免刷屏


class ProductionConfig(Config):
    """生产环境配置"""
    DEBUG = False
    SQLALCHEMY_ECHO = False


class TestConfig(Config):
    """测试环境配置"""
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'


# 配置字典
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestConfig,
    'default': DevelopmentConfig
}


def get_config(env=None):
    """获取配置对象"""
    if env is None:
        env = os.getenv('FLASK_ENV', 'development')
    return config.get(env, config['default'])


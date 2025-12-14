"""
日志系统模块
使用loguru提供统一的日志管理
"""
import sys
from loguru import logger
from pathlib import Path
from config import Config

# 创建日志目录
log_dir = Path(__file__).parent / 'logs'
log_dir.mkdir(exist_ok=True)

# 移除默认的handler
logger.remove()

# 添加控制台输出
logger.add(
    sys.stdout,
    level=Config.LOG_LEVEL,
    format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
    colorize=True,
    backtrace=True,
    diagnose=True
)

# 添加文件输出 - 普通日志
logger.add(
    Config.LOG_FILE,
    level="INFO",
    format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
    rotation=Config.LOG_MAX_BYTES,
    retention=f"{Config.LOG_BACKUP_COUNT} days",
    compression="zip",
    encoding="utf-8",
    enqueue=True  # 异步写入
)

# 添加错误日志文件
error_log_file = str(Path(Config.LOG_FILE).parent / 'error.log')
logger.add(
    error_log_file,
    level="ERROR",
    format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
    rotation=Config.LOG_MAX_BYTES,
    retention=f"{Config.LOG_BACKUP_COUNT} days",
    compression="zip",
    encoding="utf-8",
    enqueue=True,
    backtrace=True,
    diagnose=True
)

# 导出logger实例
__all__ = ['logger']


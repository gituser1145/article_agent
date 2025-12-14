"""
文件类型定义
用于替代 fastapi.UploadFile，避免依赖 FastAPI
"""
from typing import Protocol


class UploadFile(Protocol):
    """文件上传协议接口，兼容 FastAPI 的 UploadFile 接口
    
    这是一个协议类，用于类型提示，不提供运行时检查。
    实际使用时，任何实现了 filename、content_type 和 read() 方法的对象都可以使用。
    """
    
    filename: str
    content_type: str
    
    async def read(self) -> bytes:
        """读取文件内容"""
        ...


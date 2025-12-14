"""
文件内容读取器
支持PDF、DOC、DOCX、TXT、MD格式的文件读取
"""
from pathlib import Path
from typing import Optional, List, List
import io
import aiofiles
from docx import Document
try:
    import PyPDF2
except ImportError:
    PyPDF2 = None


async def read_file_content(file_path: str, max_length: Optional[int] = None) -> Optional[str]:
    """
    读取文件内容
    
    功能：异步读取各种格式的文件内容，支持PDF、DOCX、TXT、MD格式
    每个文件类型都有专门的处理逻辑，确保正确提取文本内容
    
    Args:
        file_path: 文件路径
        max_length: 最大读取长度（字符数），超过会截断，避免内容过长
                   如果为None，则读取完整文件内容（不截断）
    
    Returns:
        文件内容文本，如果读取失败返回None
    
    支持的文件格式：
        - .txt, .md: 直接读取文本
        - .pdf: 使用PyPDF2提取文本
        - .doc, .docx: 使用python-docx提取段落文本
    """
    path = Path(file_path)
    
    if not path.exists():
        return None
    
    file_ext = path.suffix.lower()
    
    try:
        if file_ext == '.txt' or file_ext == '.md':
            async with aiofiles.open(path, 'r', encoding='utf-8') as f:
                content = await f.read()
                if max_length is not None and len(content) > max_length:
                    content = content[:max_length] + "...[内容已截断]"
                return content
        
        elif file_ext == '.pdf':
            if PyPDF2 is None:
                return None
            
            content_parts = []
            async with aiofiles.open(path, 'rb') as f:
                pdf_bytes = await f.read()
                pdf_file = PyPDF2.PdfReader(io.BytesIO(pdf_bytes))
                
                for page in pdf_file.pages:
                    text = page.extract_text()
                    if text:
                        content_parts.append(text)
                    
                    # 检查是否超过最大长度（如果设置了max_length）
                    if max_length is not None:
                        current_length = sum(len(part) for part in content_parts)
                        if current_length >= max_length:
                            break
                
                content = '\n'.join(content_parts)
                if max_length is not None and len(content) > max_length:
                    content = content[:max_length] + "...[内容已截断]"
                return content
        
        elif file_ext in ['.doc', '.docx']:
            # 对于DOCX文件
            doc = Document(path)
            content_parts = []
            
            for paragraph in doc.paragraphs:
                text = paragraph.text.strip()
                if text:
                    content_parts.append(text)
                
                # 检查是否超过最大长度（如果设置了max_length）
                if max_length is not None:
                    current_length = sum(len(part) for part in content_parts)
                    if current_length >= max_length:
                        break
            
            content = '\n'.join(content_parts)
            if max_length is not None and len(content) > max_length:
                content = content[:max_length] + "...[内容已截断]"
            return content
        
        else:
            return None
    
    except Exception as e:
        print(f"读取文件失败 {file_path}: {str(e)}")
        return None


async def read_knowledge_base_files(
    file_ids: List[str], 
    kb_manager,
    user_id: Optional[int] = None,
    max_files_for_full_read: int = 3,
    max_length_per_file_when_many: int = 8000
) -> str:
    """
    读取知识库文件内容，根据文件数量智能调整读取策略
    
    策略：
    - 如果文件数量 <= max_files_for_full_read：全部读取（不截断）
    - 如果文件数量 > max_files_for_full_read：每个文件最多读取 max_length_per_file_when_many 字符
    
    Args:
        file_ids: 知识库文件ID列表
        kb_manager: 知识库管理器实例
        user_id: 用户ID（如果提供，会验证权限，只读取该用户的文件）
        max_files_for_full_read: 全部读取的最大文件数量阈值（默认3）
        max_length_per_file_when_many: 文件多时每个文件的最大读取长度（默认8000字符）
    
    Returns:
        合并后的知识库内容字符串
    """
    if not file_ids:
        return ""
    
    kb_contents = []
    file_count = len(file_ids)
    
    # 根据文件数量决定读取策略
    if file_count <= max_files_for_full_read:
        # 少量文件：全部读取（不截断）
        print(f"[Reader] 📚 文件数量({file_count}) <= {max_files_for_full_read}，采用全部读取策略（不截断）")
        max_length = None  # None表示不截断
    else:
        # 多文件：每个文件限制长度
        print(f"[Reader] 📚 文件数量({file_count}) > {max_files_for_full_read}，采用智能截取策略（每文件最多{max_length_per_file_when_many}字符）")
        max_length = max_length_per_file_when_many
    
    for file_id in file_ids:
        # 使用带权限验证的 get_file 方法
        file_info = kb_manager.get_file(file_id, user_id=user_id)
        if file_info:
            file_path = kb_manager.get_file_path(file_id, user_id=user_id)
            if file_path:
                content = await read_file_content(str(file_path), max_length=max_length)
                if content:
                    file_name = file_info.get('name', file_path.name)
                    kb_contents.append(f"【{file_name}】\n{content}")
    
    return "\n\n".join(kb_contents)


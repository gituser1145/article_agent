"""
知识库管理器
提供知识库文件的上传、查询、删除等功能
支持知识库分组（如按集团分类）
"""
import os
import json
import uuid
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Optional
import aiofiles
from ..utils.file_types import UploadFile


class KnowledgeBaseManager:
    """
    知识库管理器类
    
    功能：管理知识库文件的上传、存储、查询和删除
    支持知识库分组（如按集团分类），每个组可以包含多个文件
    支持PDF、DOC、DOCX、TXT、MD格式的文件
    使用JSON文件存储元数据，包括组ID、组名、文件ID、名称、类型、大小等信息
    """
    
    def __init__(self, storage_dir: str = "knowledge_bases"):
        """
        初始化知识库管理器
        
        Args:
            storage_dir: 知识库文件存储目录
        """
        self.storage_dir = Path(storage_dir)
        self.metadata_file = self.storage_dir / "metadata.json"
        self.storage_dir.mkdir(exist_ok=True)
        
        # 加载元数据
        self.metadata = self._load_metadata()
        # 确保metadata结构正确
        if "groups" not in self.metadata:
            self.metadata["groups"] = {}
        if "files" not in self.metadata:
            self.metadata["files"] = {}
    
    def _load_metadata(self) -> Dict:
        """加载知识库元数据"""
        if self.metadata_file.exists():
            try:
                with open(self.metadata_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    # 兼容旧格式，迁移数据
                    if "groups" not in data:
                        data = self._migrate_old_format(data)
                    return data
            except Exception:
                return {"groups": {}, "files": {}}
        return {"groups": {}, "files": {}}
    
    def _migrate_old_format(self, old_data: Dict) -> Dict:
        """迁移旧格式数据到新格式"""
        new_data = {"groups": {}, "files": {}}
        
        # 如果旧数据是字典，且键是文件ID，说明是旧格式
        if isinstance(old_data, dict) and old_data:
            # 检查第一个值是否有id字段
            first_value = next(iter(old_data.values()))
            if isinstance(first_value, dict) and "id" in first_value:
                # 创建默认分组"默认知识库"（注意：旧数据没有user_id，需要用户重新上传）
                default_group_id = str(uuid.uuid4())
                new_data["groups"][default_group_id] = {
                    "id": default_group_id,
                    "name": "默认知识库（需迁移）",
                    "created_at": datetime.now().isoformat(),
                    "description": "从旧版本迁移的知识库，需要重新上传以分配用户",
                    "user_id": None  # 旧数据没有user_id
                }
                
                # 将所有旧文件移到默认分组（标记为需要迁移）
                for file_id, file_info in old_data.items():
                    file_info["group_id"] = default_group_id
                    file_info["user_id"] = None  # 旧数据没有user_id，需要用户重新上传
                    new_data["files"][file_id] = file_info
        
        return new_data
    
    def _save_metadata(self):
        """保存知识库元数据"""
        with open(self.metadata_file, 'w', encoding='utf-8') as f:
            json.dump(self.metadata, f, ensure_ascii=False, indent=2)
    
    def create_group(self, name: str, user_id: int, description: Optional[str] = None) -> Dict:
        """
        创建知识库组
        
        Args:
            name: 组名称（如"叁柒集团"）
            user_id: 用户ID（必需，用于用户隔离）
            description: 组描述（可选）
        
        Returns:
            组信息字典
        """
        group_id = str(uuid.uuid4())
        
        # 创建组目录（按用户ID组织）
        user_dir = self.storage_dir / str(user_id)
        user_dir.mkdir(exist_ok=True)
        group_dir = user_dir / group_id
        group_dir.mkdir(exist_ok=True)
        
        group_info = {
            "id": group_id,
            "user_id": user_id,
            "name": name,
            "description": description or "",
            "created_at": datetime.now().isoformat(),
            "file_count": 0
        }
        
        self.metadata["groups"][group_id] = group_info
        self._save_metadata()
        
        return group_info
    
    def list_groups(self, user_id: Optional[int] = None) -> List[Dict]:
        """
        列出知识库组
        
        Args:
            user_id: 用户ID（如果提供，只返回该用户的知识库组）
        
        Returns:
            知识库组列表
        """
        if user_id is not None:
            # 只返回指定用户的知识库组
            groups = [g for g in self.metadata["groups"].values() if g.get("user_id") == user_id]
        else:
            # 返回所有组（兼容旧代码，但不建议在生产环境使用）
            groups = list(self.metadata["groups"].values())
        
        # 更新每个组的文件数量
        for group in groups:
            group_id = group["id"]
            file_count = sum(1 for f in self.metadata["files"].values() if f.get("group_id") == group_id)
            group["file_count"] = file_count
        return groups
    
    def get_group(self, group_id: str, user_id: Optional[int] = None) -> Optional[Dict]:
        """
        获取知识库组信息
        
        Args:
            group_id: 组ID
            user_id: 用户ID（如果提供，会验证权限）
        
        Returns:
            组信息，如果不存在或用户无权限返回None
        """
        group = self.metadata["groups"].get(group_id)
        if not group:
            return None
        
        # 如果提供了user_id，验证权限
        if user_id is not None:
            if group.get("user_id") != user_id:
                return None  # 用户无权限访问该组
        
        return group
    
    def update_group(self, group_id: str, user_id: int, name: Optional[str] = None, description: Optional[str] = None) -> bool:
        """
        更新知识库组信息
        
        Args:
            group_id: 组ID
            user_id: 用户ID（必需，用于权限验证）
            name: 新名称（可选）
            description: 新描述（可选）
        
        Returns:
            是否更新成功
        """
        group = self.get_group(group_id, user_id)
        if not group:
            return False
        
        if name:
            group["name"] = name
        if description is not None:
            group["description"] = description
        
        self._save_metadata()
        return True
    
    def delete_group(self, group_id: str, user_id: int) -> bool:
        """
        删除知识库组及其所有文件
        
        Args:
            group_id: 组ID
            user_id: 用户ID（必需，用于权限验证）
        
        Returns:
            是否删除成功
        """
        group = self.get_group(group_id, user_id)
        if not group:
            return False
        
        # 删除组内所有文件
        files_to_delete = [fid for fid, finfo in self.metadata["files"].items() if finfo.get("group_id") == group_id]
        for file_id in files_to_delete:
            self.delete_file(file_id, user_id)
        
        # 删除组目录
        user_dir = self.storage_dir / str(user_id)
        group_dir = user_dir / group_id
        if group_dir.exists():
            try:
                import shutil
                shutil.rmtree(group_dir)  # 删除整个目录
            except OSError:
                pass  # 删除失败，保留
        
        # 删除元数据
        del self.metadata["groups"][group_id]
        self._save_metadata()
        
        return True
    
    async def upload_file(self, file: UploadFile, group_id: str, user_id: int) -> Dict:
        """
        上传文件到指定知识库组
        
        Args:
            file: 上传的文件
            group_id: 知识库组ID
            user_id: 用户ID（必需，用于权限验证）
        
        Returns:
            文件信息字典，包含id、name、file_type、size等信息
        """
        # 验证组是否存在且用户有权限
        group = self.get_group(group_id, user_id)
        if not group:
            raise ValueError(f"知识库组不存在或无权限访问: {group_id}")
        
        # 生成唯一ID
        file_id = str(uuid.uuid4())
        file_ext = Path(file.filename).suffix.lower()
        
        # 验证文件类型
        allowed_extensions = ['.pdf', '.doc', '.docx', '.txt', '.md']
        if file_ext not in allowed_extensions:
            raise ValueError(f"不支持的文件类型: {file_ext}")
        
        # 读取文件内容
        content = await file.read()
        
        # 保存文件到用户目录下的组目录
        user_dir = self.storage_dir / str(user_id)
        user_dir.mkdir(exist_ok=True)
        group_dir = user_dir / group_id
        group_dir.mkdir(exist_ok=True)
        file_path = group_dir / f"{file_id}{file_ext}"
        
        async with aiofiles.open(file_path, 'wb') as f:
            await f.write(content)
        
        file_size = file_path.stat().st_size
        
        # 提取文件类型
        file_type_map = {
            '.pdf': 'pdf',
            '.doc': 'doc',
            '.docx': 'doc',
            '.txt': 'txt',
            '.md': 'md'
        }
        file_type = file_type_map.get(file_ext, 'unknown')
        
        # 保存元数据
        file_info = {
            "id": file_id,
            "group_id": group_id,
            "user_id": user_id,
            "name": file.filename,
            "file_type": file_type,
            "size": file_size,
            "uploaded_at": datetime.now().isoformat(),
            "file_path": str(file_path),
            "description": None
        }
        
        self.metadata["files"][file_id] = file_info
        self._save_metadata()
        
        return file_info
    
    async def upload_files(self, files: List[UploadFile], group_id: str, user_id: int) -> Dict:
        """
        批量上传文件到指定知识库组
        
        Args:
            files: 文件列表
            group_id: 知识库组ID
            user_id: 用户ID（必需，用于权限验证）
        
        Returns:
            上传结果字典，包含成功和失败的文件信息
        """
        uploaded = []
        errors = []
        
        for file in files:
            try:
                file_info = await self.upload_file(file, group_id, user_id)
                uploaded.append(file_info)
            except Exception as e:
                errors.append({
                    "filename": file.filename,
                    "error": str(e)
                })
        
        return {
            "uploaded": len(uploaded),
            "files": uploaded,
            "errors": errors
        }
    
    def list_files(self, group_id: Optional[str] = None, user_id: Optional[int] = None) -> List[Dict]:
        """
        列出文件
        
        Args:
            group_id: 如果指定，只返回该组的文件；否则返回所有文件
            user_id: 如果指定，只返回该用户的文件（用于用户隔离）；如果为None，只返回有user_id的文件，过滤掉旧数据
        
        Returns:
            文件列表
        """
        files = list(self.metadata["files"].values())
        
        # 按用户ID过滤
        if user_id is not None:
            files = [f for f in files if f.get("user_id") == user_id]
        else:
            # 如果没有指定user_id，只返回有user_id的文件（过滤掉旧数据）
            files = [f for f in files if f.get("user_id") is not None]
        
        # 按组ID过滤
        if group_id:
            files = [f for f in files if f.get("group_id") == group_id]
        
        return files
    
    def get_file(self, file_id: str, user_id: Optional[int] = None) -> Optional[Dict]:
        """
        获取文件信息
        
        Args:
            file_id: 文件ID
            user_id: 用户ID（如果提供，会验证权限）
        
        Returns:
            文件信息，如果不存在或用户无权限返回None
        """
        file_info = self.metadata["files"].get(file_id)
        if not file_info:
            return None
        
        # 如果提供了user_id，验证权限
        if user_id is not None:
            if file_info.get("user_id") != user_id:
                return None  # 用户无权限访问该文件
        
        return file_info
    
    def delete_file(self, file_id: str, user_id: int) -> bool:
        """
        删除文件
        
        Args:
            file_id: 文件ID
            user_id: 用户ID（必需，用于权限验证）
        
        Returns:
            是否删除成功
        """
        file_info = self.get_file(file_id, user_id)
        if not file_info:
            return False
        
        file_path = Path(file_info["file_path"])
        
        # 删除文件
        if file_path.exists():
            file_path.unlink()
        
        # 删除元数据
        del self.metadata["files"][file_id]
        self._save_metadata()
        
        return True
    
    def get_file_path(self, file_id: str, user_id: Optional[int] = None) -> Optional[Path]:
        """
        获取文件路径
        
        Args:
            file_id: 文件ID
            user_id: 用户ID（如果提供，会验证权限）
        
        Returns:
            文件路径，如果不存在或用户无权限返回None
        """
        file_info = self.get_file(file_id, user_id)
        if not file_info:
            return None
        
        # 检查文件路径是否使用新格式（包含user_id）
        file_path_str = file_info.get("file_path", "")
        file_path = Path(file_path_str)
        
        # 如果路径存在，直接返回
        if file_path.exists():
            return file_path
        
        # 如果路径不存在，尝试使用新格式构建路径（兼容旧数据迁移）
        file_user_id = file_info.get("user_id")
        if file_user_id:
            # 使用新格式：knowledge_bases/{user_id}/{group_id}/{file_id}.ext
            group_id = file_info.get("group_id")
            if group_id:
                file_ext = Path(file_info.get("name", "")).suffix or ".pdf"
                new_path = self.storage_dir / str(file_user_id) / group_id / f"{file_id}{file_ext}"
                if new_path.exists():
                    # 更新元数据中的路径
                    file_info["file_path"] = str(new_path)
                    self._save_metadata()
                    return new_path
        
        return None
    
    def get_group_files(self, group_id: str, user_id: Optional[int] = None) -> List[Dict]:
        """
        获取知识库组内的所有文件
        
        Args:
            group_id: 组ID
            user_id: 用户ID（如果提供，会验证权限）
        
        Returns:
            文件列表
        """
        # 先验证组权限
        if user_id is not None:
            group = self.get_group(group_id, user_id)
            if not group:
                return []  # 用户无权限访问该组
        
        return self.list_files(group_id, user_id)
    
    def get_group_files_paths(self, group_id: str) -> List[Path]:
        """
        获取知识库组内所有文件的路径
        
        Args:
            group_id: 组ID
        
        Returns:
            文件路径列表
        """
        files = self.get_group_files(group_id)
        paths = []
        for file_info in files:
            file_path = Path(file_info["file_path"])
            if file_path.exists():
                paths.append(file_path)
        return paths


# 全局知识库管理器实例
kb_manager = KnowledgeBaseManager()

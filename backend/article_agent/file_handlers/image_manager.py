"""
图片管理器
处理图片的上传、存储和访问
支持多模态文章生成
"""
import os
import json
import uuid
import base64
import hashlib
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Optional
import aiofiles
from ..utils.file_types import UploadFile


class ImageManager:
    """
    图片管理器类
    
    功能：管理文章配图的上传、存储和访问
    支持JPG、PNG、GIF、WEBP等格式
    """
    
    def __init__(self, storage_dir: str = "uploaded_images"):
        """
        初始化图片管理器
        
        Args:
            storage_dir: 图片存储目录
        """
        self.storage_dir = Path(storage_dir)
        self.metadata_file = self.storage_dir / "metadata.json"
        self.storage_dir.mkdir(exist_ok=True)
        
        # 允许的图片格式
        self.allowed_extensions = ['.jpg', '.jpeg', '.png', '.gif', '.webp', '.bmp']
        
        # 加载元数据
        self.metadata = self._load_metadata()
        # 构建哈希到图片ID的映射（用于去重）
        self._hash_to_id = {}
        for img_id, img_info in self.metadata.items():
            if 'hash' in img_info:
                self._hash_to_id[img_info['hash']] = img_id
        print(f"[ImageManager] 初始化完成，存储目录: {self.storage_dir}")
        print(f"[ImageManager] 已加载 {len(self.metadata)} 张图片的元数据，{len(self._hash_to_id)} 个唯一哈希")
    
    def _load_metadata(self) -> Dict:
        """加载图片元数据"""
        if self.metadata_file.exists():
            try:
                with open(self.metadata_file, 'r', encoding='utf-8') as f:
                    metadata = json.load(f)
                    print(f"[ImageManager] 成功加载元数据文件: {self.metadata_file}")
                    return metadata
            except Exception as e:
                print(f"[ImageManager] 加载元数据失败: {e}")
                return {}
        else:
            print(f"[ImageManager] 元数据文件不存在，创建新的元数据")
            return {}
    
    def _save_metadata(self):
        """保存图片元数据"""
        try:
            with open(self.metadata_file, 'w', encoding='utf-8') as f:
                json.dump(self.metadata, f, ensure_ascii=False, indent=2)
            print(f"[ImageManager] 元数据已保存，共 {len(self.metadata)} 张图片")
        except Exception as e:
            print(f"[ImageManager] 保存元数据失败: {e}")
            raise
    
    def _calculate_hash(self, content: bytes) -> str:
        """
        计算图片内容的哈希值（用于去重）
        
        Args:
            content: 图片文件内容
        
        Returns:
            图片的MD5哈希值
        """
        return hashlib.md5(content).hexdigest()
    
    async def upload_image(self, file: UploadFile) -> Dict:
        """
        上传单张图片（支持去重：相同图片不会重复保存）
        
        Args:
            file: 上传的图片文件
        
        Returns:
            图片信息字典，包含id、filename、url、base64等
        """
        print(f"[ImageManager] 开始上传图片: {file.filename}")
        
        file_ext = Path(file.filename).suffix.lower()
        
        # 验证文件类型
        if file_ext not in self.allowed_extensions:
            error_msg = f"不支持的图片格式: {file_ext}，支持的格式: {', '.join(self.allowed_extensions)}"
            print(f"[ImageManager] ❌ {error_msg}")
            raise ValueError(error_msg)
        
        # 读取文件内容
        print(f"[ImageManager] 正在读取文件内容...")
        content = await file.read()
        file_size = len(content)
        print(f"[ImageManager] 文件大小: {file_size} 字节 ({file_size / 1024:.2f} KB)")
        
        # 计算哈希值（用于去重）
        image_hash = self._calculate_hash(content)
        print(f"[ImageManager] 图片哈希值: {image_hash}")
        
        # 检查是否已存在相同哈希的图片
        if image_hash in self._hash_to_id:
            existing_id = self._hash_to_id[image_hash]
            existing_info = self.metadata.get(existing_id)
            if existing_info:
                print(f"[ImageManager] 🔄 发现重复图片，使用已有图片 (ID: {existing_id})")
                # 返回已有图片信息（更新文件名，因为用户可能用不同文件名上传相同图片）
                existing_info_copy = existing_info.copy()
                existing_info_copy['filename'] = file.filename  # 更新为新的文件名
                existing_info_copy['uploaded_at'] = datetime.now().isoformat()  # 更新上传时间
                return existing_info_copy
        
        # 如果不存在，创建新图片
        print(f"[ImageManager] 📝 新图片，创建新记录")
        image_id = str(uuid.uuid4())
        print(f"[ImageManager] 图片ID: {image_id}, 扩展名: {file_ext}")
        
        # 保存文件
        file_path = self.storage_dir / f"{image_id}{file_ext}"
        print(f"[ImageManager] 保存文件到: {file_path}")
        async with aiofiles.open(file_path, 'wb') as f:
            await f.write(content)
        
        # 转换为base64（用于多模态API调用）
        image_base64 = base64.b64encode(content).decode('utf-8')
        print(f"[ImageManager] Base64编码完成，长度: {len(image_base64)} 字符")
        
        # 返回图片信息
        image_info = {
            "id": image_id,
            "filename": file.filename,
            "url": f"/api/images/{image_id}",
            "path": str(file_path),
            "size": file_size,
            "extension": file_ext,
            "uploaded_at": datetime.now().isoformat(),
            "base64": image_base64,  # 用于多模态API调用
            "mime_type": f"image/{file_ext[1:]}" if file_ext[1:] != 'jpg' else "image/jpeg",
            "hash": image_hash  # 添加哈希值用于去重
        }
        
        # 保存元数据和哈希映射
        self.metadata[image_id] = image_info
        self._hash_to_id[image_hash] = image_id
        self._save_metadata()
        
        print(f"[ImageManager] ✅ 图片上传成功: {file.filename} (ID: {image_id})")
        return image_info
    
    async def upload_images(self, files: List[UploadFile]) -> Dict:
        """
        批量上传图片
        
        Args:
            files: 图片文件列表
        
        Returns:
            上传结果字典，包含成功和失败的图片信息
        """
        print(f"[ImageManager] 开始批量上传 {len(files)} 张图片")
        uploaded = []
        errors = []
        
        for idx, file in enumerate(files, 1):
            print(f"[ImageManager] [{idx}/{len(files)}] 处理图片: {file.filename}")
            try:
                image_info = await self.upload_image(file)
                uploaded.append(image_info)
                print(f"[ImageManager] [{idx}/{len(files)}] ✅ 成功: {file.filename}")
            except Exception as e:
                error_info = {
                    "filename": file.filename,
                    "error": str(e)
                }
                errors.append(error_info)
                print(f"[ImageManager] [{idx}/{len(files)}] ❌ 失败: {file.filename}, 错误: {str(e)}")
        
        result = {
            "uploaded": len(uploaded),
            "images": uploaded,
            "errors": errors
        }
        
        print(f"[ImageManager] 批量上传完成: 成功 {len(uploaded)} 张，失败 {len(errors)} 张")
        return result
    
    def get_image_path(self, image_id: str) -> Optional[Path]:
        """
        获取图片文件路径
        
        Args:
            image_id: 图片ID
        
        Returns:
            图片文件路径，如果不存在返回None
        """
        print(f"[ImageManager] 获取图片路径: {image_id}")
        
        # 从元数据中获取路径
        if image_id in self.metadata:
            path_str = self.metadata[image_id].get("path")
            if path_str:
                file_path = Path(path_str)
                if file_path.exists():
                    print(f"[ImageManager] ✅ 找到图片: {file_path}")
                    return file_path
                else:
                    print(f"[ImageManager] ⚠️ 元数据中的路径不存在: {path_str}")
        
        # 备用：尝试查找匹配的图片文件
        print(f"[ImageManager] 尝试在存储目录中查找图片文件...")
        for ext in self.allowed_extensions:
            file_path = self.storage_dir / f"{image_id}{ext}"
            if file_path.exists():
                print(f"[ImageManager] ✅ 找到图片文件: {file_path}")
                return file_path
        
        print(f"[ImageManager] ❌ 未找到图片: {image_id}")
        return None
    
    def get_image_info(self, image_id: str) -> Optional[Dict]:
        """
        获取图片信息（包括base64编码）
        
        Args:
            image_id: 图片ID
        
        Returns:
            图片信息字典，如果不存在返回None
        """
        print(f"[ImageManager] 获取图片信息: {image_id}")
        if image_id in self.metadata:
            info = self.metadata[image_id]
            print(f"[ImageManager] ✅ 找到图片信息: {info.get('filename')}")
            return info
        else:
            print(f"[ImageManager] ❌ 图片信息不存在: {image_id}")
            return None
    
    def get_images_info(self, image_ids: List[str]) -> List[Dict]:
        """
        批量获取图片信息（用于多模态调用）
        
        Args:
            image_ids: 图片ID列表
        
        Returns:
            图片信息列表，包含base64编码
        """
        print(f"[ImageManager] 批量获取 {len(image_ids)} 张图片信息")
        images_info = []
        for image_id in image_ids:
            info = self.get_image_info(image_id)
            if info:
                images_info.append(info)
            else:
                print(f"[ImageManager] ⚠️ 跳过不存在的图片: {image_id}")
        
        print(f"[ImageManager] 成功获取 {len(images_info)} 张图片信息")
        return images_info


# 全局图片管理器实例
image_manager = ImageManager()

"""
数据提取器核心模块
"""
import json
from typing import List, Optional, Dict, Any
from sqlalchemy import create_engine, text, inspect
from sqlalchemy.orm import sessionmaker
from sqlalchemy.exc import SQLAlchemyError
import sys
import os

# 添加父目录到路径，以便导入config
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import Config


class DataExtractor:
    """数据库数据提取器"""
    
    def __init__(self, config: Optional[Config] = None):
        """
        初始化数据提取器
        
        Args:
            config: 配置对象，如果为None则使用默认配置
        """
        if config is None:
            config = Config()
        
        self.config = config
        self.engine = create_engine(
            config.SQLALCHEMY_DATABASE_URI,
            pool_pre_ping=True,
            echo=False
        )
        self.Session = sessionmaker(bind=self.engine)
        self.inspector = inspect(self.engine)
    
    def get_tables(self) -> List[str]:
        """
        获取数据库中所有表名
        
        Returns:
            表名列表
        """
        try:
            return self.inspector.get_table_names()
        except Exception as e:
            print(f"获取表列表失败: {e}")
            return []
    
    def get_table_columns(self, table_name: str) -> List[Dict[str, Any]]:
        """
        获取指定表的所有列信息
        
        Args:
            table_name: 表名
            
        Returns:
            列信息列表，每个元素包含列名、类型等信息
        """
        try:
            columns = self.inspector.get_columns(table_name)
            return [
                {
                    'name': col['name'],
                    'type': str(col['type']),
                    'nullable': col.get('nullable', True),
                    'default': str(col.get('default', ''))
                }
                for col in columns
            ]
        except Exception as e:
            print(f"获取表列信息失败: {e}")
            return []
    
    def extract_data(
        self,
        table_name: str,
        fields: Optional[List[str]] = None,
        limit: Optional[int] = None,
        where_clause: Optional[str] = None,
        order_by: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        从指定表提取数据
        
        Args:
            table_name: 表名
            fields: 要提取的字段列表，如果为None则提取所有字段
            limit: 限制返回的记录数，如果为None则返回所有记录
            where_clause: WHERE子句（不包含WHERE关键字），例如: "id > 10"
            order_by: ORDER BY子句（不包含ORDER BY关键字），例如: "id DESC"
            
        Returns:
            包含数据和元信息的字典
        """
        session = self.Session()
        try:
            # 构建SELECT字段列表
            if fields:
                # 验证字段是否存在
                available_columns = [col['name'] for col in self.get_table_columns(table_name)]
                invalid_fields = [f for f in fields if f not in available_columns]
                if invalid_fields:
                    return {
                        'success': False,
                        'error': f'字段不存在: {", ".join(invalid_fields)}',
                        'available_fields': available_columns
                    }
                fields_str = ', '.join([f'`{f}`' for f in fields])
            else:
                fields_str = '*'
            
            # 构建SQL查询
            sql = f"SELECT {fields_str} FROM `{table_name}`"
            
            # 添加WHERE子句
            if where_clause:
                sql += f" WHERE {where_clause}"
            
            # 添加ORDER BY子句
            if order_by:
                sql += f" ORDER BY {order_by}"
            
            # 添加LIMIT子句
            if limit:
                sql += f" LIMIT {limit}"
            
            # 执行查询
            result = session.execute(text(sql))
            rows = result.fetchall()
            
            # 获取列名
            column_names = result.keys()
            
            # 转换为字典列表
            data = []
            for row in rows:
                row_dict = {}
                for i, col_name in enumerate(column_names):
                    value = row[i]
                    # 处理特殊类型
                    if hasattr(value, 'isoformat'):  # datetime对象
                        value = value.isoformat()
                    elif isinstance(value, bytes):  # 二进制数据
                        value = value.decode('utf-8', errors='ignore')
                    row_dict[col_name] = value
                data.append(row_dict)
            
            return {
                'success': True,
                'table_name': table_name,
                'fields': fields if fields else 'all',
                'total_count': len(data),
                'data': data
            }
            
        except SQLAlchemyError as e:
            return {
                'success': False,
                'error': f'数据库查询错误: {str(e)}'
            }
        except Exception as e:
            return {
                'success': False,
                'error': f'未知错误: {str(e)}'
            }
        finally:
            session.close()
    
    def extract_to_json(
        self,
        table_name: str,
        fields: Optional[List[str]] = None,
        limit: Optional[int] = None,
        where_clause: Optional[str] = None,
        order_by: Optional[str] = None,
        indent: int = 2,
        ensure_ascii: bool = False
    ) -> str:
        """
        提取数据并格式化为JSON字符串
        
        Args:
            table_name: 表名
            fields: 要提取的字段列表
            limit: 限制返回的记录数
            where_clause: WHERE子句
            order_by: ORDER BY子句
            indent: JSON缩进空格数
            ensure_ascii: 是否确保ASCII编码
            
        Returns:
            格式化的JSON字符串
        """
        result = self.extract_data(
            table_name=table_name,
            fields=fields,
            limit=limit,
            where_clause=where_clause,
            order_by=order_by
        )
        
        return json.dumps(result, indent=indent, ensure_ascii=ensure_ascii)
    
    def print_data(
        self,
        table_name: str,
        fields: Optional[List[str]] = None,
        limit: Optional[int] = None,
        where_clause: Optional[str] = None,
        order_by: Optional[str] = None,
        indent: int = 2,
        ensure_ascii: bool = False
    ):
        """
        提取数据并打印到控制台
        
        Args:
            table_name: 表名
            fields: 要提取的字段列表
            limit: 限制返回的记录数
            where_clause: WHERE子句
            order_by: ORDER BY子句
            indent: JSON缩进空格数
            ensure_ascii: 是否确保ASCII编码
        """
        json_str = self.extract_to_json(
            table_name=table_name,
            fields=fields,
            limit=limit,
            where_clause=where_clause,
            order_by=order_by,
            indent=indent,
            ensure_ascii=ensure_ascii
        )
        print(json_str)
    
    def save_to_file(
        self,
        table_name: str,
        output_file: str,
        fields: Optional[List[str]] = None,
        limit: Optional[int] = None,
        where_clause: Optional[str] = None,
        order_by: Optional[str] = None,
        indent: int = 2,
        ensure_ascii: bool = False
    ) -> bool:
        """
        提取数据并保存到文件
        
        Args:
            table_name: 表名
            output_file: 输出文件路径
            fields: 要提取的字段列表
            limit: 限制返回的记录数
            where_clause: WHERE子句
            order_by: ORDER BY子句
            indent: JSON缩进空格数
            ensure_ascii: 是否确保ASCII编码
            
        Returns:
            是否保存成功
        """
        try:
            json_str = self.extract_to_json(
                table_name=table_name,
                fields=fields,
                limit=limit,
                where_clause=where_clause,
                order_by=order_by,
                indent=indent,
                ensure_ascii=ensure_ascii
            )
            
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(json_str)
            
            print(f"数据已保存到: {output_file}")
            return True
        except Exception as e:
            print(f"保存文件失败: {e}")
            return False


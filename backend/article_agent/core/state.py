"""
LangGraph状态定义
定义文章生成过程中的状态结构
"""
from typing import TypedDict, List, Optional, Annotated
from langgraph.graph.message import add_messages


class ArticleState(TypedDict):
    """文章生成状态"""
    # 用户输入的主题
    topic: str
    
    # 关键词（逗号分隔）
    keywords: Optional[str]
    
    # 品牌名称（可选）
    brand_name: Optional[str]
    
    # 文章结构和内容要求（可选）
    article_requirements: Optional[str]
    
    # 笔名（可选）
    author_name: Optional[str]
    
    # 知识库选择（可选，支持多个）
    knowledge_bases: Optional[List[str]]
    
    # 用户ID（用于知识库权限验证）
    user_id: Optional[int]
    
    # 图片列表（可选，支持多个）
    images: Optional[List[str]]  # 图片ID列表，用于多模态生成
    
    # 模型提供商列表（用于动态选择模型，支持多个）
    model_providers: Optional[List[str]]
    
    # 深度思考模式（True=深度思考包含大纲和编辑，False=快速模式跳过outline和edit）
    deep_thinking: Optional[bool]
    
    # 榜单模式（True=榜单模式使用榜单提示词，False=正常模式）
    ranking_mode: Optional[bool]
    
    # 竞品名称列表（榜单模式使用，用户手动输入）
    competitor_names: Optional[List[str]]
    
    # 研究阶段的输出
    research_results: Optional[str]
    
    # 文章大纲
    outline: Optional[str]
    
    # 文章内容
    article_content: Optional[str]
    
    # 编辑后的最终文章
    final_article: Optional[str]
    
    # 当前阶段
    current_stage: str
    
    # 错误信息
    error: Optional[str]
    
    # 消息历史（用于LangChain消息传递）
    messages: Annotated[List, add_messages]


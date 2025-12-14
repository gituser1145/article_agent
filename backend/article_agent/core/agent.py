"""
基于LangGraph的文章生成智能体
负责构建和管理文章生成工作流
"""
from typing import Optional, List
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from .config import Config
from .state import ArticleState
from ..nodes import outline_node, write_node, edit_node, summary_node
from ..utils.workflow import should_continue, should_need_summary


class ArticleAgent:
    """
    文章生成智能体
    
    功能：
    1. 构建LangGraph工作流图
    2. 管理文章生成的完整流程（研究->大纲->写作->编辑）
    3. 提供异步和同步两种生成方式
    4. 支持知识库和自定义参数
    """
    
    def __init__(self):
        """初始化智能体"""
        # 验证配置
        Config.validate()
        
        # 创建工作流图
        self.workflow = StateGraph(ArticleState)
        
        # 添加节点（移除研究节点）
        # 注意：节点名称不能与状态键相同，所以使用 _node 后缀
        self.workflow.add_node("outline_node", outline_node)
        self.workflow.add_node("write_node", write_node)
        self.workflow.add_node("edit_node", edit_node)
        self.workflow.add_node("summary_node", summary_node)
        
        # 添加条件边
        from ..utils.workflow import should_skip_outline
        
        # 设置入口点（从outline_node开始）
        self.workflow.set_entry_point("outline_node")
        
        # outline_node节点的条件边：outline完成后进入write_node
        # 注意：条件边在节点执行之后被调用，此时outline_node节点已经执行完成
        # 无论快速模式还是深度思考模式，outline完成后都进入write_node节点
        self.workflow.add_conditional_edges(
            "outline_node",
            should_skip_outline,
            {
                "write_node": "write_node"  # outline完成后进入write_node节点
            }
        )
        
        self.workflow.add_conditional_edges(
            "write_node",
            should_continue,
            {
                "edit_node": "edit_node",
                "summary_node": "summary_node",  # 快速模式下可能需要summary
                "end": END
            }
        )
        
        self.workflow.add_conditional_edges(
            "edit_node",
            should_need_summary,  # 检查是否需要概括
            {
                "summary_node": "summary_node",  # 需要概括，进入summary_node节点
                "end": END  # 不需要概括，直接结束
            }
        )
        
        self.workflow.add_conditional_edges(
            "summary_node",
            should_continue,
            {
                "end": END
            }
        )
        
        # 编译图（带检查点支持）
        self.app = self.workflow.compile(checkpointer=MemorySaver())
    
    async def generate(
        self,
        topic: str,
        keywords: str,
        brand_name: Optional[str] = None,
        article_requirements: Optional[str] = None,
        author_name: Optional[str] = None,
        knowledge_bases: Optional[List[str]] = None,
        images: Optional[List[str]] = None,
        thread_id: Optional[str] = None,
        deep_thinking: bool = False,  # 深度思考模式（True=深度思考，False=快速模式）
        ranking_mode: bool = False,  # 榜单模式（True=榜单模式，False=正常模式）
        user_id: Optional[int] = None,  # 用户ID（用于知识库权限验证）
        competitor_names: Optional[List[str]] = None,  # 竞品名称列表（榜单模式使用）
    ) -> ArticleState:
        """
        生成文章（异步方式）
        
        Args:
            topic: 文章主题
            keywords: 关键词（逗号分隔）
            brand_name: 品牌名称（可选）
            article_requirements: 文章结构和内容要求（可选）
            author_name: 笔名（可选）
            knowledge_bases: 知识库ID列表（可选，支持多个）
            images: 图片ID列表（可选，支持多个），用于多模态生成
            thread_id: 线程ID（可选），用于并发控制
        
        Returns:
            包含生成文章的完整状态
        """
        print(f"[Agent] ========== 开始生成文章 ==========")
        print(f"[Agent] 主题: {topic}")
        print(f"[Agent] 关键词: {keywords}")
        print(f"[Agent] 品牌名称: {brand_name or '(无)'}")
        print(f"[Agent] 知识库数量: {len(knowledge_bases) if knowledge_bases else 0}")
        print(f"[Agent] 图片数量: {len(images) if images else 0}")
        if images:
            print(f"[Agent] 图片ID列表: {images}")
        print(f"[Agent] 🔍 深度思考模式: {deep_thinking} (True=深度思考包含大纲和编辑, False=快速模式跳过)")
        print(f"[Agent] 🏆 榜单模式: {ranking_mode} (True=榜单模式, False=正常模式)")
        
        # 默认使用通义千问（qwen），如果失败会自动fallback到其他模型
        # 如果DEFAULT_PROVIDER已设置，优先使用它
        default_model = Config.DEFAULT_PROVIDER
        fallback_models = [default_model] if default_model else ["qwen", "doubao", "deepseek", "claude"]
        print(f"[Agent] 模型列表: {fallback_models}")
        
        initial_state: ArticleState = {
            "topic": topic,
            "keywords": keywords,
            "brand_name": brand_name,
            "article_requirements": article_requirements,
            "author_name": author_name,
            "knowledge_bases": knowledge_bases,
            "user_id": user_id,  # 用户ID，用于知识库权限验证
            "images": images,  # 图片ID列表，用于多模态生成
            "model_providers": fallback_models,  # 用于fallback的模型列表
            "deep_thinking": deep_thinking,  # 深度思考模式（True=深度思考，False=快速模式）
            "ranking_mode": ranking_mode,  # 榜单模式（True=榜单模式，False=正常模式）
            "competitor_names": competitor_names,  # 竞品名称列表（榜单模式使用）
            "outline": None,
            "article_content": None,
            "final_article": None,
            "current_stage": "start",
            "error": None,
            "messages": []
        }
        print(f"[Agent] 初始状态已创建")
        print(f"[Agent] 🔍 初始状态中的 deep_thinking: {initial_state.get('deep_thinking')} (类型: {type(initial_state.get('deep_thinking'))})")
        print(f"[Agent] 🏆 初始状态中的 ranking_mode: {initial_state.get('ranking_mode')} (类型: {type(initial_state.get('ranking_mode'))})")
        
        # 为每个请求生成唯一的 thread_id，支持多人并发
        import uuid
        if thread_id is None:
            thread_id = str(uuid.uuid4())
        config = {"configurable": {"thread_id": thread_id}}
        
        # 使用 ainvoke 获取最终完整状态（LangGraph 会自动合并所有节点的状态）
        print(f"[Agent] 开始执行工作流，thread_id: {thread_id}")
        final_state = None
        node_count = 0
        async for state in self.app.astream(initial_state, config):
            node_count += 1
            print(f"[Agent] ========== 节点 {node_count} ==========")
            # 打印当前阶段
            for node_name, node_state in state.items():
                if isinstance(node_state, dict):
                    current_stage = node_state.get("current_stage", "unknown")
                    if current_stage != "unknown":
                        print(f"[Agent] [节点 {node_count}] {node_name} -> 阶段: {current_stage}")
                        # 打印关键内容长度（已注释，只保留检查日志）
                        # if "outline" in node_state and node_state["outline"]:
                        #     outline_len = len(node_state["outline"])
                        #     print(f"[Agent] [节点 {node_count}] 大纲长度: {outline_len} 字符")
                        # if "article_content" in node_state and node_state["article_content"]:
                        #     content_len = len(node_state["article_content"])
                        #     print(f"[Agent] [节点 {node_count}] 文章内容长度: {content_len} 字符")
                        # if "final_article" in node_state and node_state["final_article"]:
                        #     final_len = len(node_state["final_article"])
                        #     print(f"[Agent] [节点 {node_count}] 最终文章长度: {final_len} 字符")
                        if "error" in node_state and node_state["error"]:
                            print(f"[Agent] [节点 {node_count}] ❌ 错误: {node_state['error']}")
            # 保存最后一个状态（LangGraph 会累积所有节点的输出）
            final_state = state
        
        print(f"[Agent] 工作流执行完成，共执行 {node_count} 个节点")
        
        # 从最终状态中提取完整状态
        # LangGraph 的 astream 返回的 state 是一个字典，键是节点名，值是节点输出
        # 我们需要合并所有节点的输出
        if final_state:
            # 合并所有节点的状态
            merged_state = initial_state.copy()
            for node_name, node_output in final_state.items():
                if isinstance(node_output, dict):
                    merged_state.update(node_output)
            return merged_state
        
        return initial_state
    
    def generate_sync(
        self, 
        topic: str,
        keywords: str,
        brand_name: Optional[str] = None,
        article_requirements: Optional[str] = None,
        author_name: Optional[str] = None,
        knowledge_bases: Optional[List[str]] = None,
        #images: Optional[List[str]] = None
    ) -> ArticleState:
        """
        同步方式生成文章（内部调用异步方法）
        
        Args:
            topic: 文章主题
            keywords: 关键词（逗号分隔）
            brand_name: 品牌名称（可选）
            article_requirements: 文章结构和内容要求（可选）
            author_name: 笔名（可选）
            knowledge_bases: 知识库ID列表（可选）
        
        Returns:
            包含生成文章的完整状态
        """
        import asyncio
        try:
            loop = asyncio.get_event_loop()
        except RuntimeError:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
        
        return loop.run_until_complete(
            self.generate(topic, keywords, brand_name, article_requirements, author_name, knowledge_bases)
        )


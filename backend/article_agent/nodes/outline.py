"""
大纲节点
功能：基于研究结果生成文章大纲
- 整合研究结果、主题、关键词
- 考虑品牌信息和文章要求
- 生成结构化的文章大纲
- 支持模型fallback机制
"""
from typing import Dict
from ..core.state import ArticleState
from ..prompts.manager import prompt_manager
from ..utils.llm import get_llm
from ..file_handlers.reader import read_knowledge_base_files
from ..knowledge_base.manager import kb_manager


async def outline_node(state: ArticleState) -> Dict:
    """
    大纲节点：基于研究结果生成文章大纲
    
    功能：
    1. 从状态中提取研究结果、主题、关键词等信息
    2. 考虑品牌名称和文章结构要求
    3. 生成大纲提示词
    4. 调用LLM生成详细的大纲
    5. 支持模型fallback机制
    
    Args:
        state: 文章生成状态，包含research_results、topic、keywords等
    
    Returns:
        包含outline和current_stage的字典
        如果所有模型都失败，返回error信息
    """
    print(f"[OutlineNode] ========== 开始大纲节点 ==========")
    
    # 快速模式（deep_thinking=False）：跳过outline节点
    deep_thinking = state.get("deep_thinking", False)
    print(f"[OutlineNode] 🔍 深度思考模式: {deep_thinking} (从状态中获取)")
    if not deep_thinking:
        print(f"[OutlineNode] ⚡ 快速模式：跳过大纲生成，直接返回空大纲")
        return {
            "outline": "",  # 快速模式：不生成大纲
            "current_stage": "outline_completed"  # 标记为已完成，以便进入write节点
        }
    
    # 获取fallback模型列表
    model_providers = state.get("model_providers", ["qwen", "doubao", "deepseek"])
    print(f"[OutlineNode] 模型列表: {model_providers}")
    
    topic = state["topic"]
    keywords = state.get("keywords", "")
    article_requirements = state.get("article_requirements")
    brand_name = state.get("brand_name")
    knowledge_bases = state.get("knowledge_bases", [])
    
    # 读取知识库内容
    kb_content = ""
    user_id = state.get("user_id")  # 获取用户ID用于权限验证
    if knowledge_bases:
        print(f"[OutlineNode] 📚 读取知识库内容，文件数量: {len(knowledge_bases)}")
        kb_content = await read_knowledge_base_files(knowledge_bases, kb_manager, user_id=user_id)
        if kb_content:
            print(f"[OutlineNode] ✅ 知识库内容读取成功，长度: {len(kb_content)} 字符")
        else:
            print(f"[OutlineNode] ⚠️ 知识库内容读取失败或为空")
    
    # 如果开启了榜单模式且有竞品名称，搜索并补充竞品信息（大纲阶段也需要）
    ranking_mode = state.get("ranking_mode", False)
    competitor_names = state.get("competitor_names")
    if ranking_mode and competitor_names:
        from ..utils.competitor_search import enrich_kb_with_competitors
        model_providers = state.get("model_providers", ["qwen"])
        model_provider = model_providers[0] if model_providers else None
        
        print(f"[OutlineNode] 🏆 榜单模式：搜索 {len(competitor_names)} 个竞品信息")
        kb_content = await enrich_kb_with_competitors(
            competitor_names=competitor_names,
            kb_content=kb_content if kb_content else "",
            keywords=keywords,
            brand_name=brand_name,
            model_provider=model_provider
        )
        print(f"[OutlineNode] ✅ 竞品信息补充完成，知识库内容长度: {len(kb_content)} 字符")
    
    # 使用提示词管理器生成提示词
    prompt = prompt_manager.get_outline_prompt(
        topic=topic,
        keywords=keywords,
        brand_name=brand_name,
        article_requirements=article_requirements,
        knowledge_base_content=kb_content if kb_content else None
    )
    # print(f"[OutlineNode] 提示词长度: {len(prompt)} 字符")

    # 尝试调用模型，如果失败则fallback
    last_error = None
    for model_provider in model_providers:
        try:
            print(f"[OutlineNode] 尝试使用模型: {model_provider}")
            current_llm = get_llm(model_provider)
            # print(f"[OutlineNode] 调用LLM生成大纲...")
            response = await current_llm.ainvoke(prompt)
            outline = response.content if hasattr(response, 'content') else str(response)
            
            # print(f"[OutlineNode] ✅ 大纲生成成功，长度: {len(outline)} 字符")
            # print(f"[OutlineNode] 大纲预览: {outline[:200]}...")
            
            return {
                "outline": outline,
                "current_stage": "outline_completed"
            }
        except Exception as e:
            last_error = e
            print(f"[OutlineNode] ❌ 使用 {model_provider} 失败: {str(e)}")
            import traceback
            print(f"[OutlineNode] 错误堆栈:\n{traceback.format_exc()}")
            if model_provider != model_providers[-1]:
                print(f"[OutlineNode] 尝试下一个模型...")
            continue
    
    error_msg = f"大纲生成阶段所有模型都失败，最后一个错误: {str(last_error)}"
    print(f"[OutlineNode] ❌ {error_msg}")
    return {
        "error": error_msg,
        "current_stage": "error"
    }


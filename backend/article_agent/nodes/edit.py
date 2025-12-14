"""
编辑节点
功能：对文章进行润色和优化
- 检查语法错误
- 优化表达方式
- 确保关键词和品牌提及
- 清洗AI生成的格式符号
- 支持模型fallback机制
"""
from typing import Dict
from ..core.state import ArticleState
from ..prompts.manager import prompt_manager
from ..utils.llm import get_llm


async def edit_node(state: ArticleState) -> Dict:
    """
    编辑节点：对文章进行润色和优化
    
    功能：
    1. 从状态中提取原始文章内容
    2. 考虑关键词、品牌名称、笔名等要求
    3. 生成编辑提示词
    4. 调用LLM对文章进行优化
    5. 支持模型fallback机制
    
    Args:
        state: 文章生成状态，包含article_content、topic、keywords等
    
    Returns:
        包含final_article和current_stage的字典
        如果所有模型都失败，返回error信息
    """
    print(f"[EditNode] ========== 开始编辑节点 ==========")
    deep_thinking = state.get("deep_thinking", False)
    print(f"[EditNode] 🔍 深度思考模式: {deep_thinking} (从状态中获取)")
    
    # 获取fallback模型列表
    model_providers = state.get("model_providers", ["qwen", "doubao", "deepseek"])
    print(f"[EditNode] 模型列表: {model_providers}")
    
    article_content = state.get("article_content", "")
    topic = state["topic"]
    keywords = state.get("keywords", "")
    brand_name = state.get("brand_name")
    author_name = state.get("author_name")
    
    # print(f"[EditNode] 主题: {topic}")
    # print(f"[EditNode] 关键词: {keywords}")
    # print(f"[EditNode] 原始文章长度: {len(article_content)} 字符")
    # print(f"[EditNode] 原始文章预览: {article_content[:200]}...")
    
    # 使用提示词管理器生成提示词
    # print(f"[EditNode] 生成编辑提示词...")
    prompt = prompt_manager.get_edit_prompt(
        topic=topic,
        keywords=keywords,
        article_content=article_content,
        brand_name=brand_name,
        author_name=author_name
    )
    # print(f"[EditNode] 提示词长度: {len(prompt)} 字符")

    # 尝试调用模型，如果失败则fallback
    last_error = None
    for model_provider in model_providers:
        try:
            print(f"[EditNode] 尝试使用模型: {model_provider}")
            current_llm = get_llm(model_provider)
            # print(f"[EditNode] 调用LLM编辑文章...")
            response = await current_llm.ainvoke(prompt)
            final_article = response.content if hasattr(response, 'content') else str(response)
            
            article_length = len(final_article)
            print(f"[EditNode] ✅ 文章编辑成功，长度: {article_length} 字符")
            
            # 字数验证和修正（增加容错范围：1400-1900之间可以接受）
            if article_length < 1400:
                print(f"[EditNode] ⚠️ 文章长度 {article_length} 少于1400字，需要补充内容")
                from nodes.write import adjust_article_length
                final_article = await adjust_article_length(final_article, state, "expand")
            elif article_length > 1900:
                print(f"[EditNode] ⚠️ 文章长度 {article_length} 超过1900字，需要压缩内容")
                from nodes.write import adjust_article_length
                final_article = await adjust_article_length(final_article, state, "compress")
            else:
                print(f"[EditNode] ✅ 文章长度 {article_length} 在容错范围内（1400-1900字），符合要求")
            
            return {
                "final_article": final_article,
                "current_stage": "edit_completed"  # 修改为edit_completed，表示编辑完成，需要检查是否需要概括
            }
        except Exception as e:
            last_error = e
            print(f"[EditNode] ❌ 使用 {model_provider} 失败: {str(e)}")
            import traceback
            print(f"[EditNode] 错误堆栈:\n{traceback.format_exc()}")
            if model_provider != model_providers[-1]:
                print(f"[EditNode] 尝试下一个模型...")
            continue
    
    error_msg = f"编辑阶段所有模型都失败，最后一个错误: {str(last_error)}"
    print(f"[EditNode] ❌ {error_msg}")
    return {
        "error": error_msg,
        "current_stage": "error"
    }


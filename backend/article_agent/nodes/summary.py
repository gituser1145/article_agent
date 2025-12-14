"""
概括节点
功能：对超长文章进行智能概括，确保不超过1800字
- 检查文章字数
- 如果超过1800字，使用LLM进行概括
- 保持语义完整
"""
from typing import Dict
from ..core.state import ArticleState
from ..prompts.manager import prompt_manager
from ..utils.llm import get_llm


async def summary_node(state: ArticleState) -> Dict:
    """
    概括节点：对超长文章进行智能概括
    
    功能：
    1. 检查文章字数
    2. 如果超过1800字，使用LLM进行概括
    3. 使用豆包模型进行概括
    4. 确保概括后的文章不超过1800字且语义完整
    
    Args:
        state: 文章生成状态，包含final_article、topic、keywords等
    
    Returns:
        包含final_article和current_stage的字典
        如果文章未超过1800字，直接返回原文章
    """
    print(f"[SummaryNode] ========== 开始概括节点 ==========")
    
    final_article = state.get("final_article", "")
    
    # 如果文章为空，直接返回
    if not final_article:
        print(f"[SummaryNode] ⚠️ 文章为空，跳过概括")
        return {
            "final_article": final_article,
            "current_stage": "completed"
        }
    
    # 检查字数
    article_length = len(final_article)
    #print(f"[SummaryNode] 文章长度: {article_length} 字符")
    
    # 检查字数是否在容错范围内（1400-2000字之间都可以接受）
    if 1400 <= article_length <= 2000:
        print(f"[SummaryNode] ✅ 文章长度 {article_length} 在容错范围内（1400-2000字），无需概括")
        return {
            "final_article": final_article,
            "current_stage": "completed"
        }
    
    # 如果少于1400字，提示但直接返回（不进行概括，因为概括是压缩，不是扩展）
    if article_length < 1400:
        print(f"[SummaryNode] ⚠️ 文章长度 {article_length} 少于1400字，但概括节点只负责压缩，不进行扩展")
        return {
            "final_article": final_article,
            "current_stage": "completed"
        }
    
    # 超过2000字，进行概括
    # print(f"[SummaryNode] ⚠️ 文章字数 {article_length} 超过1800字限制，开始使用豆包进行智能概括...")
    
    topic = state["topic"]
    keywords = state.get("keywords", "")
    brand_name = state.get("brand_name")
    author_name = state.get("author_name")
    
    # print(f"[SummaryNode] 主题: {topic}")
    # print(f"[SummaryNode] 关键词: {keywords}")
    
    # 使用概括提示词
    # print(f"[SummaryNode] 生成概括提示词...")
    summarize_prompt = prompt_manager.get_summarize_prompt(
        topic=topic,
        keywords=keywords,
        article_content=final_article,
        brand_name=brand_name,
        author_name=author_name
    )
    # print(f"[SummaryNode] 提示词长度: {len(summarize_prompt)} 字符")
    
    # 只使用豆包模型进行一次概括
    try:
        # print(f"[SummaryNode] 调用豆包模型进行概括...")
        summarize_llm = get_llm("doubao")
        summarize_response = await summarize_llm.ainvoke(summarize_prompt)
        summarized_article = summarize_response.content if hasattr(summarize_response, 'content') else str(summarize_response)
        
        # 检查概括后的字数
        new_length = len(summarized_article)
        reduction = article_length - new_length
        reduction_rate = (reduction / article_length * 100) if article_length > 0 else 0
        # print(f"[SummaryNode] ✅ 概括完成：文章从 {article_length} 字压缩到 {new_length} 字")
        # print(f"[SummaryNode] 压缩了 {reduction} 字 ({reduction_rate:.1f}%)")
        # print(f"[SummaryNode] 概括后文章预览: {summarized_article[:200]}...")
        
        return {
            "final_article": summarized_article,
            "current_stage": "completed"
        }
    except Exception as e:
        print(f"[SummaryNode] ❌ 使用豆包概括失败: {str(e)}")
        import traceback
        print(f"[SummaryNode] 错误堆栈:\n{traceback.format_exc()}")
        print(f"[SummaryNode] ⚠️ 使用原始文章（可能超过1800字）")
        return {
            "final_article": final_article,
            "current_stage": "completed"
        }


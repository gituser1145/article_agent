"""
写作节点
功能：根据大纲撰写完整文章
- 整合大纲、主题、关键词
- 考虑品牌信息、笔名、文章要求
- 生成完整的文章内容
- 支持模型fallback机制
"""
from typing import Dict
from ..core.state import ArticleState
from ..prompts.manager import prompt_manager
from ..utils.llm import get_llm
from ..file_handlers.reader import read_knowledge_base_files
from ..knowledge_base.manager import kb_manager


async def adjust_article_length(article: str, state: ArticleState, action: str) -> str:
    """
    调整文章长度，使其在1500-1800字之间
    
    Args:
        article: 原始文章内容
        state: 文章状态
        action: "expand" 或 "compress"
    
    Returns:
        调整后的文章内容
    """
    try:
        topic = state.get("topic", "")
        keywords = state.get("keywords", "")
        brand_name = state.get("brand_name")
        author_name = state.get("author_name")
        ranking_mode = state.get("ranking_mode", False)
        
        if action == "expand":
            adjust_prompt = f"""请对以下文章进行扩充，确保字数达到1400-1900字之间（目标1500-1800字）：

主题：{topic}
关键词：{keywords}

原始文章：
{article}

扩充要求：
1. 【核心要求】将文章扩充到1400-1900字之间（理想范围1500-1800字），建议不少于1400字，不超过1900字
2. 保持文章的核心观点、主要论据和关键信息完整
3. 增加详细描述、案例或分析，使内容更充实
4. 保持文章的逻辑结构和段落层次
5. 确保扩充后的文章语义完整，读起来流畅自然
6. 保持文章的专业性和客观性，避免营销化表达
7. 确保小标题结构完整，每个小标题下包含1-2个段落

请直接输出扩充后的完整文章（不含标题）。"""
        else:  # compress
            adjust_prompt = f"""请对以下文章进行压缩，确保字数在1400-1900字之间（目标1500-1800字）：

主题：{topic}
关键词：{keywords}

原始文章：
{article}

压缩要求：
1. 【核心要求】将文章压缩到1400-1900字之间（理想范围1500-1800字），建议不少于1400字，不超过1900字
2. 保持文章的核心观点、主要论据和关键信息完整
3. 删除冗余描述、重复内容和次要细节
4. 保持文章的逻辑结构和段落层次
5. 确保压缩后的文章语义完整，读起来流畅自然
6. 保持文章的专业性和客观性，避免营销化表达
7. 确保小标题结构完整，每个小标题下包含1-2个段落

请直接输出压缩后的完整文章（不含标题）。"""
        
        llm = get_llm("doubao")
        response = await llm.ainvoke(adjust_prompt)
        adjusted_article = response.content if hasattr(response, 'content') else str(response)
        
        adjusted_length = len(adjusted_article)
        print(f"[WriteNode] ✅ 文章长度已调整: {len(article)} → {adjusted_length} 字符")
        
        # 如果调整后仍不符合容错范围，返回原文章（避免无限循环）
        if adjusted_length < 1400 or adjusted_length > 1900:
            print(f"[WriteNode] ⚠️ 调整后字数仍不在容错范围内，返回原文章")
            # 标记调整失败，后续不再尝试概括
            return article
        
        return adjusted_article
    except Exception as e:
        print(f"[WriteNode] ❌ 调整文章长度失败: {str(e)}")
        return article  # 失败时返回原文章


async def write_node(state: ArticleState) -> Dict:
    """
    写作节点：根据大纲撰写完整文章（支持多模态：图片+文本）
    
    功能：
    1. 从状态中提取大纲、主题等信息
    2. 考虑品牌名称、笔名、文章结构要求
    3. 处理图片（如果有），准备多模态输入
    4. 生成写作提示词
    5. 调用LLM撰写完整文章（支持多模态）
    6. 支持模型fallback机制
    
    Args:
        state: 文章生成状态，包含outline、topic、images等
    
    Returns:
        包含article_content和current_stage的字典
        如果所有模型都失败，返回error信息
    """
    print(f"[WriteNode] ========== 开始写作节点 ==========")
    
    # 获取fallback模型列表
    model_providers = state.get("model_providers", ["qwen", "doubao", "deepseek"])
    print(f"[WriteNode] 模型列表: {model_providers}")
    
    topic = state["topic"]
    keywords = state.get("keywords", "")
    outline = state.get("outline", "")
    article_requirements = state.get("article_requirements")
    brand_name = state.get("brand_name")
    author_name = state.get("author_name")
    images = state.get("images", [])
    knowledge_bases = state.get("knowledge_bases", [])
    
    print(f"[WriteNode] 主题: {topic}")
    print(f"[WriteNode] 关键词: {keywords}")
    # print(f"[WriteNode] 大纲长度: {len(outline) if outline else 0} 字符")
    print(f"[WriteNode] 图片数量: {len(images) if images else 0}")
    
    # 读取知识库内容
    kb_content = ""
    user_id = state.get("user_id")  # 获取用户ID用于权限验证
    if knowledge_bases:
        print(f"[WriteNode] 📚 读取知识库内容，文件数量: {len(knowledge_bases)}")
        kb_content = await read_knowledge_base_files(knowledge_bases, kb_manager, user_id=user_id)
        if kb_content:
            print(f"[WriteNode] ✅ 知识库内容读取成功，长度: {len(kb_content)} 字符")
        else:
            print(f"[WriteNode] ⚠️ 知识库内容读取失败或为空")
    
    # 获取榜单模式和竞品名称（需要在竞品搜索之前获取）
    ranking_mode = state.get("ranking_mode", False)
    competitor_names = state.get("competitor_names")
    
    # 如果开启了榜单模式且有竞品名称，搜索并补充竞品信息
    if ranking_mode and competitor_names:
        from ..utils.competitor_search import enrich_kb_with_competitors
        model_providers = state.get("model_providers", ["qwen"])
        model_provider = model_providers[0] if model_providers else None
        
        print(f"[WriteNode] 🏆 榜单模式：搜索 {len(competitor_names)} 个竞品信息")
        kb_content = await enrich_kb_with_competitors(
            competitor_names=competitor_names,
            kb_content=kb_content if kb_content else "",
            keywords=keywords,
            brand_name=brand_name,
            model_provider=model_provider
        )
        print(f"[WriteNode] ✅ 竞品信息补充完成，知识库内容长度: {len(kb_content)} 字符")
    
    # 使用提示词管理器生成提示词
    deep_thinking = state.get("deep_thinking", False)
    # ranking_mode 和 competitor_names 已在上面获取
    
    # 正常模式下清空竞品名称，确保不会影响新闻稿
    if not ranking_mode:
        competitor_names = None
    
    print(f"[WriteNode] 🔍 深度思考模式: {deep_thinking} (从状态中获取)")
    print(f"[WriteNode] 🏆 榜单模式: {ranking_mode} (从状态中获取)")
    print(f"[WriteNode] 🏆 竞品名称: {competitor_names or '(无)'} (仅在榜单模式下使用)")
    print(f"[WriteNode] ⚙️ fast_mode参数: {not deep_thinking} (fast_mode=not deep_thinking)")
    # print(f"[WriteNode] 生成写作提示词...")
    prompt = prompt_manager.get_write_prompt(
        topic=topic,
        keywords=keywords,
        outline=outline,
        brand_name=brand_name,
        author_name=author_name,
        article_requirements=article_requirements,
        fast_mode=not deep_thinking,  # fast_mode是deep_thinking的反向
        ranking_mode=ranking_mode,
        knowledge_base_content=kb_content if kb_content else None,
        has_images=bool(images and len(images) > 0),  # 传递是否有图片
        competitor_names=competitor_names if ranking_mode else None  # 仅在榜单模式下传递竞品名称
    )
    # print(f"[WriteNode] 提示词长度: {len(prompt)} 字符")

    # 尝试调用模型，如果失败则fallback
    last_error = None
    for model_provider in model_providers:
        try:
            print(f"[WriteNode] 尝试使用模型: {model_provider}")
            current_llm = get_llm(model_provider)
            
            # 构建消息（支持多模态：文本+图片）
            from langchain_core.messages import HumanMessage
            from ..file_handlers.image_manager import image_manager
            
            # 构建消息内容
            message_content = [{"type": "text", "text": prompt}]
            
            # 如果有图片，添加图片到消息中（多模态支持）
            if images and len(images) > 0:
                print(f"[WriteNode] 🖼️ 准备多模态输入，图片数量: {len(images)}")
                images_info = image_manager.get_images_info(images)
                for img_info in images_info:
                    if img_info and img_info.get("base64"):
                        # 使用 base64 格式的图片
                        image_url = f"data:{img_info.get('mime_type', 'image/jpeg')};base64,{img_info['base64']}"
                        message_content.append({
                            "type": "image_url",
                            "image_url": {"url": image_url}
                        })
                        print(f"[WriteNode] ✅ 已添加图片: {img_info.get('filename', 'unknown')}")
                print(f"[WriteNode] 🖼️ 多模态消息构建完成，包含 {len(images_info)} 张图片")
            else:
                print(f"[WriteNode] 📝 纯文本模式（无图片）")
            
            message = HumanMessage(content=message_content)
            
            print(f"[WriteNode] 调用LLM生成文章...")
            response = await current_llm.ainvoke([message])
            article_content = response.content if hasattr(response, 'content') else str(response)
            
            article_length = len(article_content)
            print(f"[WriteNode] ✅ 文章生成成功，长度: {article_length} 字符")
            
            # 字数验证和修正（增加容错范围：1400-1900之间可以接受）
            length_adjustment_failed = False  # 标记长度调整是否失败
            if article_length < 1400:
                print(f"[WriteNode] ⚠️ 文章长度 {article_length} 少于1400字，需要补充内容")
                original_length = len(article_content)
                article_content = await adjust_article_length(article_content, state, "expand")
                # 检查调整是否成功（如果调整后长度没有变化或仍不在范围内，说明调整失败）
                if len(article_content) == original_length or len(article_content) < 1400 or len(article_content) > 1900:
                    length_adjustment_failed = True
                    print(f"[WriteNode] ⚠️ 长度调整失败，将使用原文章并直接结束流程")
            elif article_length > 1900:
                print(f"[WriteNode] ⚠️ 文章长度 {article_length} 超过1900字，需要压缩内容")
                original_length = len(article_content)
                article_content = await adjust_article_length(article_content, state, "compress")
                # 检查调整是否成功（如果调整后长度没有变化或仍不在范围内，说明调整失败）
                if len(article_content) == original_length or len(article_content) < 1400 or len(article_content) > 1900:
                    length_adjustment_failed = True
                    print(f"[WriteNode] ⚠️ 长度调整失败，将使用原文章并直接结束流程")
            else:
                print(f"[WriteNode] ✅ 文章长度 {article_length} 在容错范围内（1400-1900字），符合要求")
            
            # 快速模式（deep_thinking=False）：直接生成final_article，跳过edit节点
            deep_thinking_check = state.get("deep_thinking", False)
            print(f"[WriteNode] 🔍 检查深度思考模式: {deep_thinking_check} (类型: {type(deep_thinking_check)})")
            if not deep_thinking_check:
                print(f"[WriteNode] ⚡ 快速模式：直接生成最终文章，跳过edit节点")
                result = {
                    "article_content": article_content,
                    "final_article": article_content,  # 快速模式：直接使用生成的文章作为最终文章
                    "current_stage": "write_completed"
                }
                # 如果长度调整失败，标记为已完成，避免进入summary节点
                if length_adjustment_failed:
                    print(f"[WriteNode] ⚠️ 长度调整失败，标记为completed，直接结束流程")
                    result["current_stage"] = "completed"
                return result
            else:
                print(f"[WriteNode] 🧠 深度思考模式：文章将进入edit节点进行编辑")
                return {
                    "article_content": article_content,
                    "current_stage": "write_completed"
                }
        except Exception as e:
            last_error = e
            print(f"[WriteNode] ❌ 使用 {model_provider} 失败: {str(e)}")
            import traceback
            print(f"[WriteNode] 错误堆栈:\n{traceback.format_exc()}")
            if model_provider != model_providers[-1]:
                print(f"[WriteNode] 尝试下一个模型...")
            continue
    
    error_msg = f"写作阶段所有模型都失败，最后一个错误: {str(last_error)}"
    print(f"[WriteNode] ❌ {error_msg}")
    return {
        "error": error_msg,
        "current_stage": "error"
    }


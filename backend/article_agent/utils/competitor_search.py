"""
竞品搜索工具
在知识库中搜索竞品信息，如果找不到则使用大模型搜索
"""
from typing import List, Optional, Dict
import re
from ..utils.llm import get_llm
from langchain_core.messages import SystemMessage, HumanMessage


async def search_competitors_in_kb(
    competitor_names: List[str],
    kb_content: str
) -> Dict[str, str]:
    """
    在知识库内容中搜索竞品信息
    
    Args:
        competitor_names: 竞品名称列表
        kb_content: 知识库内容
    
    Returns:
        字典，key为竞品名称，value为找到的内容（如果找到）
    """
    results = {}
    
    if not kb_content or not competitor_names:
        return results
    
    # 对每个竞品名称在知识库中搜索
    for competitor in competitor_names:
        competitor = competitor.strip()
        if not competitor:
            continue
        
        # 使用正则表达式搜索（不区分大小写）
        pattern = re.compile(re.escape(competitor), re.IGNORECASE)
        matches = pattern.findall(kb_content)
        
        if matches:
            # 如果找到，提取包含该竞品的段落（前后各500字符）
            found_content = []
            for match in pattern.finditer(kb_content):
                start = max(0, match.start() - 500)
                end = min(len(kb_content), match.end() + 500)
                context = kb_content[start:end]
                found_content.append(context)
            
            # 合并找到的内容（去重，最多保留3段）
            unique_content = list(dict.fromkeys(found_content))[:3]
            results[competitor] = "\n\n".join(unique_content)
            print(f"[CompetitorSearch] ✅ 在知识库中找到竞品: {competitor}")
        else:
            print(f"[CompetitorSearch] ⚠️ 在知识库中未找到竞品: {competitor}")
    
    return results


async def search_competitor_with_llm(
    competitor_name: str,
    keywords: str,
    brand_name: Optional[str] = None,
    model_provider: Optional[str] = None
) -> str:
    """
    使用大模型搜索竞品信息
    
    Args:
        competitor_name: 竞品名称
        keywords: 关键词（用于搜索上下文）
        brand_name: 主品牌名称（可选）
        model_provider: 模型提供商（可选）
    
    Returns:
        竞品信息文本
    """
    try:
        llm = get_llm(model_provider)
        
        # 构建搜索提示词
        context_info = f"关键词：{keywords}"
        if brand_name:
            context_info += f"，主品牌：{brand_name}"
        
        system_prompt = """你是一个专业的产品信息搜索助手。请根据用户提供的竞品名称和关键词，搜索并整理该竞品的基本信息。

要求：
1. 提供竞品的基本信息（公司背景、产品特点、技术优势等）
2. 重点关注与关键词相关的产品特性
3. 信息要客观、准确，避免主观评价
4. 如果信息不足，可以基于公开信息进行合理推断，但要标注"基于公开信息"
5. 输出格式：简洁的段落形式，200-300字

注意：只提供事实信息，不要添加营销话术或主观评价。"""

        user_prompt = f"""请搜索并整理以下竞品的信息：

竞品名称：{competitor_name}
{context_info}

请提供该竞品的基本信息，重点关注与关键词相关的产品特性。"""

        response = await llm.ainvoke([
            SystemMessage(content=system_prompt),
            HumanMessage(content=user_prompt)
        ])
        
        competitor_info = response.content.strip()
        print(f"[CompetitorSearch] ✅ LLM搜索竞品成功: {competitor_name}，信息长度: {len(competitor_info)}")
        return competitor_info
        
    except Exception as e:
        print(f"[CompetitorSearch] ❌ LLM搜索竞品失败: {competitor_name}, 错误: {str(e)}")
        # 返回基本信息，避免完全失败
        return f"{competitor_name}是{keywords}领域的品牌之一，在市场中具有一定影响力。"


async def enrich_kb_with_competitors(
    competitor_names: List[str],
    kb_content: str,
    keywords: str,
    brand_name: Optional[str] = None,
    model_provider: Optional[str] = None
) -> str:
    """
    丰富知识库内容，添加竞品信息
    
    流程：
    1. 先在知识库中搜索竞品信息（如果知识库不为空）
    2. 如果找不到或知识库为空，使用LLM搜索所有竞品
    3. 将找到的竞品信息添加到知识库内容中
    
    注意：即使知识库为空，也会使用LLM搜索所有竞品信息并添加到知识库中
    
    Args:
        competitor_names: 竞品名称列表
        kb_content: 原始知识库内容（可以为空）
        keywords: 关键词
        brand_name: 主品牌名称（可选）
        model_provider: 模型提供商（可选）
    
    Returns:
        丰富后的知识库内容（包含竞品信息）
    """
    if not competitor_names:
        print(f"[CompetitorSearch] ⚠️ 竞品名称列表为空，跳过搜索")
        return kb_content
    
    # 清理竞品名称（去除空白）
    competitor_names = [name.strip() for name in competitor_names if name.strip()]
    if not competitor_names:
        print(f"[CompetitorSearch] ⚠️ 竞品名称列表为空（去除空白后），跳过搜索")
        return kb_content
    
    print(f"[CompetitorSearch] 🔍 开始搜索 {len(competitor_names)} 个竞品信息")
    print(f"[CompetitorSearch] 📋 竞品列表: {', '.join(competitor_names)}")
    
    # 1. 如果知识库不为空，先在知识库中搜索
    found_in_kb = {}
    if kb_content and kb_content.strip():
        print(f"[CompetitorSearch] 📚 知识库不为空，先在知识库中搜索竞品信息...")
        found_in_kb = await search_competitors_in_kb(competitor_names, kb_content)
        print(f"[CompetitorSearch] 📚 在知识库中找到 {len(found_in_kb)} 个竞品")
    else:
        print(f"[CompetitorSearch] ⚠️ 知识库为空或未提供，将使用LLM搜索所有竞品信息")
    
    # 2. 找出未找到的竞品（如果知识库为空，则所有竞品都需要LLM搜索）
    not_found = [name for name in competitor_names if name not in found_in_kb]
    
    # 3. 对未找到的竞品，使用LLM搜索
    llm_searched = {}
    if not_found:
        print(f"[CompetitorSearch] 🔍 使用LLM搜索 {len(not_found)} 个竞品: {', '.join(not_found)}")
        for competitor in not_found:
            print(f"[CompetitorSearch] 🔍 正在搜索竞品: {competitor}")
            competitor_info = await search_competitor_with_llm(
                competitor,
                keywords,
                brand_name,
                model_provider
            )
            llm_searched[competitor] = competitor_info
            print(f"[CompetitorSearch] ✅ 竞品 {competitor} 搜索完成，信息长度: {len(competitor_info)} 字符")
    else:
        print(f"[CompetitorSearch] ✅ 所有竞品都在知识库中找到，无需LLM搜索")
    
    # 4. 合并所有竞品信息（确保所有竞品都有信息）
    enriched_content = kb_content if kb_content else ""
    
    # 确保所有竞品都有信息（如果某个竞品既不在知识库中，LLM搜索也失败，至少提供一个基本信息）
    all_competitors_info = {}
    for competitor in competitor_names:
        if competitor in found_in_kb:
            all_competitors_info[competitor] = ("知识库", found_in_kb[competitor])
        elif competitor in llm_searched:
            all_competitors_info[competitor] = ("LLM搜索", llm_searched[competitor])
        else:
            # 如果都没有，提供一个基本信息（这种情况不应该发生，但作为兜底）
            print(f"[CompetitorSearch] ⚠️ 竞品 {competitor} 既不在知识库中，LLM搜索也失败，使用基本信息")
            all_competitors_info[competitor] = ("基本信息", f"{competitor}是{keywords}领域的品牌之一，在市场中具有一定影响力。")
    
    # 5. 添加竞品信息部分
    if all_competitors_info:
        competitor_section = "\n\n=== 竞品信息补充（用户指定）===\n\n"
        competitor_section += f"【重要】以下竞品是用户明确指定的，必须在文章中使用这些竞品名称进行对比分析：\n\n"
        
        # 添加从知识库找到的竞品
        for competitor, (source, info) in all_competitors_info.items():
            if source == "知识库":
                competitor_section += f"【{competitor}】（来自知识库）\n{info}\n\n"
            elif source == "LLM搜索":
                competitor_section += f"【{competitor}】（LLM搜索补充）\n{info}\n\n"
            else:
                competitor_section += f"【{competitor}】（基本信息）\n{info}\n\n"
        
        enriched_content = enriched_content + competitor_section
        print(f"[CompetitorSearch] ✅ 竞品信息补充完成，共 {len(all_competitors_info)} 个竞品")
        print(f"[CompetitorSearch] 📊 统计: 知识库找到 {len(found_in_kb)} 个，LLM搜索 {len(llm_searched)} 个")
    else:
        print(f"[CompetitorSearch] ⚠️ 没有找到任何竞品信息")
    
    return enriched_content


"""
工作流工具模块
提供工作流控制相关的工具函数
"""
from typing import Literal
from ..core.state import ArticleState


def should_continue(state: ArticleState) -> Literal["write_node", "edit_node", "summary_node", "end"]:
    """
    决定工作流的下一步
    
    功能：根据当前状态决定工作流应该继续到哪个节点或结束
    这是LangGraph条件边的判断函数
    
    Args:
        state: 当前的文章生成状态
    
    Returns:
        下一个节点的名称或"end"表示结束
        - "write_node": 写作节点
        - "edit_node": 编辑节点
        - "summary_node": 概括节点
        - "end": 结束工作流
    """
    current_stage = state.get("current_stage", "start")
    deep_thinking = state.get("deep_thinking", False)  # 深度思考模式（True=深度思考，False=快速模式）
    
    print(f"[Workflow] 🔍 should_continue: current_stage={current_stage}, deep_thinking={deep_thinking}")
    
    # 如果出现错误，直接结束
    if current_stage == "error":
        return "end"
    
    # 快速模式（deep_thinking=False）：跳过edit节点，但需要检查是否需要summary
    if not deep_thinking:
        print(f"[Workflow] ⚡ 快速模式：跳过edit节点")
        if current_stage == "write_completed":
            # 如果已经是completed状态（说明长度调整失败），直接结束
            if state.get("current_stage") == "completed":
                print(f"[Workflow] ✅ 文章已完成（长度调整失败），直接结束")
                return "end"
            # 检查是否需要概括
            final_article = state.get("final_article", "")
            if final_article:
                article_len = len(final_article)
                # 增加容错范围：只有超过2000字才触发summary
                # 但如果文章长度调整失败（返回原文章且不在范围内），不再进入summary，直接结束
                if article_len > 2000:
                    # 检查是否是因为调整失败导致超过2000字
                    # 如果文章长度在1900-2000之间，说明可能是调整失败，直接结束
                    if 1900 <= article_len <= 2000:
                        print(f"[Workflow] ⚠️ 文章长度 {article_len} 在1900-2000之间，可能是调整失败，直接结束")
                        return "end"
                    # 只有明显超过2000字（>2000）才进入summary
                    print(f"[Workflow] 📝 文章长度 {article_len} > 2000，进入summary节点")
                    return "summary_node"
                # 如果字数在容错范围内（1400-2000），直接结束
                print(f"[Workflow] ✅ 文章长度 {article_len} 在容错范围内（1400-2000），直接结束")
                return "end"
            return "end"
        stage_map = {
            "start": "write_node",
            "outline_completed": "write_node",
            "completed": "end"
        }
    else:
        # 深度思考模式：包含所有节点
        print(f"[Workflow] 🧠 深度思考模式：包含所有节点（outline → write → edit → summary）")
        stage_map = {
            "start": "write_node",
            "outline_completed": "write_node",
            "write_completed": "edit_node",
            "completed": "end"
        }
    
    next_node = stage_map.get(current_stage, "end")
    print(f"[Workflow] ➡️ 下一步节点: {next_node}")
    return next_node


def should_skip_outline(state: ArticleState) -> Literal["outline_node", "write_node"]:
    """
    判断是否跳过outline节点（快速模式）
    
    注意：这个函数在outline节点执行**之后**被调用，用于决定下一步路由
    
    Args:
        state: 文章生成状态
    
    Returns:
        "write_node" 表示进入write_node节点（无论哪种模式，outline完成后都进入write_node）
    """
    # 由于条件边在节点执行之后被调用，此时outline_node节点已经执行完成
    # 无论快速模式还是深度思考模式，outline_node节点都会设置current_stage = "outline_completed"
    # 所以这里总是返回"write_node"，让工作流进入write_node节点
    return "write_node"


def should_need_summary(state: ArticleState) -> Literal["summary_node", "end"]:
    """
    判断是否需要概括
    
    功能：检查文章字数，如果超过1800字则进入summary节点，否则直接结束
    
    Args:
        state: 文章生成状态
    
    Returns:
        "summary_node" 如果需要概括，"end" 如果不需要
    """
    # 检查是否有错误
    if state.get("error"):
        return "end"
    
    # 获取当前阶段
    current_stage = state.get("current_stage", "")
    deep_thinking = state.get("deep_thinking", False)
    
    # 快速模式（deep_thinking=False）：write_completed后检查是否需要概括
    if not deep_thinking and current_stage == "write_completed":
        final_article = state.get("final_article", "")
        if final_article:
            article_len = len(final_article)
            # 增加容错范围：只有超过2000字才触发summary，1400-2000之间都可以接受
            if article_len > 2000:
                print(f"[Workflow] 📝 文章长度 {article_len} > 2000，进入summary节点")
                return "summary_node"
            # 如果字数在容错范围内（1400-2000），直接结束
            print(f"[Workflow] ✅ 文章长度 {article_len} 在容错范围内（1400-2000），直接结束")
            return "end"
        return "end"
    
    # 正常模式：如果编辑完成，检查是否需要概括
    if current_stage == "edit_completed":
        final_article = state.get("final_article", "")
        if final_article:
            article_len = len(final_article)
            # 增加容错范围：只有超过2000字才触发summary，1400-2000之间都可以接受
            if article_len > 2000:
                print(f"[Workflow] 📝 文章长度 {article_len} > 2000，进入summary节点")
                return "summary_node"
            # 如果字数在容错范围内（1400-2000），直接结束
            print(f"[Workflow] ✅ 文章长度 {article_len} 在容错范围内（1400-2000），直接结束")
            return "end"
        return "end"
    
    # 其他情况直接结束
    return "end"


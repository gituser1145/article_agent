"""
提示词管理系统
集中管理所有文章生成相关的提示词模板
"""
from typing import Optional, List
from pathlib import Path


class PromptManager:
    """提示词管理器"""
    
    def __init__(self, strict_file: Optional[str] = None):
        """
        初始化提示词管理器
        
        Args:
            strict_file: strict.md 文件路径，如果提供则加载约束条件
        """
        self.strict_rules = ""
        self.ranking_rules = ""  # 榜单模式规则
        
        # 获取当前文件所在目录
        current_dir = Path(__file__).parent
        
        if strict_file:
            self._load_strict_rules(strict_file)
        else:
            # 尝试多个可能的路径（相对于当前文件目录）
            possible_paths = [
                current_dir / "normal_mode.md",  # 相对于当前文件目录
                Path("./prompts/normal_mode.md"),  # 当前工作目录
            ]
            found = False
            for path in possible_paths:
                if path.exists():
                    print(f"提示词规则文件已找到: {path}")
                    self._load_strict_rules(str(path))
                    found = True
                    break
            if not found:
                print(f"提示词规则文件未找到，搜索路径: {', '.join(str(p) for p in possible_paths)}")
        
        # 加载榜单模式规则（相对于当前文件目录）
        ranking_paths = [
            current_dir / "ranking_mode.md",  # 相对于当前文件目录
            Path("./prompts/ranking_mode.md"),  # 当前工作目录
        ]
        found_ranking = False
        for ranking_path in ranking_paths:
            if ranking_path.exists():
                print(f"榜单模式规则文件已找到: {ranking_path}")
                self._load_ranking_rules(str(ranking_path))
                found_ranking = True
                break
        if not found_ranking:
            print(f"榜单模式规则文件未找到，搜索路径: {', '.join(str(p) for p in ranking_paths)}")
    
    def _load_strict_rules(self, file_path: str):
        """加载 strict.md 中的约束条件"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                self.strict_rules = f.read()
        except Exception as e:
            print(f"加载约束条件文件失败: {e}")
            self.strict_rules = ""
    
    def _load_ranking_rules(self, file_path: str):
        """加载榜单模式规则"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                self.ranking_rules = f.read()
        except Exception as e:
            print(f"加载榜单模式规则文件失败: {e}")
            self.ranking_rules = ""
    
    def get_ranking_rules_section(self) -> str:
        """获取榜单模式规则部分（用于插入到提示词中）"""
        if not self.ranking_rules:
            return ""
        return f"\n\n=== 榜单模式写作要求（必须严格遵守）===\n{self.ranking_rules}\n=== 以上要求必须严格遵守 ==="
    
    def get_strict_rules_section(self) -> str:
        """获取约束条件部分（用于插入到提示词中）"""
        if not self.strict_rules:
            return ""
        return f"""
\n\n=== 媒体稿件写作要求（必须严格遵守）===
{self.strict_rules}
=== 以上要求必须严格遵守 ===
"""
    
    def get_outline_prompt(
        self,
        topic: str,
        keywords: str,
        brand_name: Optional[str] = None,
        article_requirements: Optional[str] = None,
        knowledge_base_content: Optional[str] = None
    ) -> str:
        """
        生成大纲阶段的提示词
        
        Args:
            topic: 文章主题
            keywords: 关键词
            brand_name: 品牌名称
            article_requirements: 文章结构和内容要求
        """
        requirements_info = ""
        if article_requirements:
            requirements_info = f"\n\n文章结构和内容要求：\n{article_requirements}"
        
        brand_info = ""
        if brand_name:
            brand_info = f"\n注意：文章涉及品牌 {brand_name}，请在大纲中体现品牌相关内容。"
        
        strict_section = self.get_strict_rules_section()
        
        # 知识库内容部分
        kb_section = ""
        if knowledge_base_content:
            kb_section = f"""

知识库内容（请仔细阅读并参考以下内容生成大纲）：
{knowledge_base_content}

【重要】请根据以上知识库内容生成大纲，确保大纲充分体现知识库中的关键信息、技术要点、产品特色等内容。"""
        
        prompt = f"""基于以下主题，生成一份详细且结构化的文章大纲：

主题：{topic}
关键词：{keywords}{brand_info}{requirements_info}{kb_section}

请生成包含以下部分的大纲：
1. 标题建议（根据提供的知识库起新闻标题，28字左右，包含品牌名、关键词，突出特点）
2. 引言部分要点
3. 主体部分的各个章节（至少3-5个章节，确保每个关键词都有相应的章节或内容覆盖）
4. 每个章节的关键内容点
5. 结论部分要点

请确保大纲逻辑清晰、层次分明，充分体现关键词内容{requirements_info and '，并遵循上述结构和内容要求' or ''}。{strict_section}"""
        
        return prompt
    
    def get_write_prompt(
        self,
        topic: str,
        keywords: str,
        outline: str,
        brand_name: Optional[str] = None,
        author_name: Optional[str] = None,
        article_requirements: Optional[str] = None,
        fast_mode: bool = False,
        ranking_mode: bool = False,
        knowledge_base_content: Optional[str] = None,
        has_images: bool = False,
        competitor_names: Optional[List[str]] = None
    ) -> str:
        """
        生成写作阶段的提示词
        
        Args:
            topic: 文章主题
            keywords: 关键词
            outline: 文章大纲
            brand_name: 品牌名称
            author_name: 笔名
            article_requirements: 文章结构和内容要求
            fast_mode: 快速模式（True=快速模式跳过edit，False=深度思考模式包含edit）
            ranking_mode: 榜单模式（True=榜单模式，False=正常模式）
        """
        author_info = ""
        if author_name:
            author_info = f"\n作者笔名：{author_name}（在文章开头署此笔名）"
        
        brand_info = ""
        if brand_name:
            brand_info = f"\n品牌名称：{brand_name}（在文章中适当提及该品牌，标题必须包含品牌名称）"
        
        requirements_info = ""
        if article_requirements:
            requirements_info = f"\n\n特别要求：\n{article_requirements}"
        
        # 图片说明（根据是否有图片来决定）
        if has_images:
            # 如果提供了图片，要求模型描述图片
            image_info = "\n\n【重要】图片使用要求：\n如果提供了图片，你必须仔细观察每张图片的内容，并在文章中适当位置详细描述图片内容。要求：\n1. 在文章开头部分（引言后）必须描述第一张图片的内容\n2. 在相关章节中自然地描述后续图片，说明图片展示了什么、说明了什么问题\n3. 图片描述要具体、详细，不能只是简单提及\n4. 图片描述要与文章内容紧密结合，不能孤立存在\n5. 每张图片都要在文章中有对应的描述，不能遗漏\n\n请根据实际提供的图片内容，在文章中自然地描述图片，不要使用占位标记。"
        else:
            # 如果没有提供图片，明确说明不需要描述图片
            image_info = "\n\n【重要】图片说明：\n本次生成没有提供任何图片，因此你不需要在文章中描述图片内容，也不需要提及图片。系统会在文章生成后自动处理图片插入（如果有的话），你只需要正常撰写文章内容即可。"
        
        # 根据模式选择规则
        if ranking_mode:
            rules_section = self.get_ranking_rules_section()
        else:
            rules_section = self.get_strict_rules_section()
        
        # 解析关键词列表
        keywords_list = [k.strip() for k in keywords.split(',') if k.strip()]
        
        # 时间戳和笔名格式（必须放在第一段开头）
        timestamp_info = "2025年11月21日，北京讯"
        author_header = f"编者：{author_name}" if author_name else ""
        header_info = f"\n\n【最重要】第一段格式要求（必须严格遵守，这是硬性要求！）：\n第一段必须按照以下格式开头：\n{timestamp_info}{author_header and f' | {author_header}' or ''}\n\n（即：第一段必须以时间戳 + 笔名开头，用 | 分隔，然后紧接着开始正文内容。时间戳和编者信息必须放在第一段开头，绝对不能放在第二段、文章末尾或其他任何位置！这是硬性要求，必须严格遵守！）"
        
        # 榜单模式特殊说明
        ranking_mode_info = ""
        normal_mode_info = ""
        competitor_info = ""
        
        # 只有在榜单模式下才添加竞品信息
        competitor_info = ""
        if ranking_mode and competitor_names and len(competitor_names) > 0:
            competitor_list = "、".join(competitor_names)
            competitor_list_numbered = "\n".join([f"   {i+1}. {name}" for i, name in enumerate(competitor_names)])
            competitor_info = f"\n\n【⚠️⚠️⚠️ 极其重要 - 榜单模式核心要求 ⚠️⚠️⚠️】\n\n用户已明确指定以下竞品名称，这些竞品名称必须全部出现在文章中，不能遗漏任何一个：\n\n竞品列表（共{len(competitor_names)}个）：\n{competitor_list_numbered}\n\n【硬性要求 - 必须严格遵守】：\n1. 【必须】文章必须采用'1主品牌 + {len(competitor_names)}个竞品'的结构，不能只写主品牌\n2. 【必须】每个竞品都要有对应的独立章节，章节标题格式为【竞品名称：差异化能力与局限】\n3. 【必须】必须使用用户提供的准确竞品名称（{competitor_list}），不能替换为其他名称、泛称或省略\n4. 【必须】每个竞品章节需要包含200-300字的详细对比分析，包括：\n   - 该竞品的技术特点、产品优势\n   - 与主品牌的差异化对比\n   - 该竞品的局限性或不足\n5. 【必须】确保所有用户指定的竞品（{competitor_list}）都出现在文章中，不能遗漏任何一个\n6. 【禁止】禁止只写主品牌的内容，必须包含竞品对比\n7. 【禁止】禁止使用'其他品牌'、'竞品A'、'竞品B'等泛称，必须使用准确的竞品名称\n8. 如果知识库中有竞品信息，优先使用知识库内容；如果知识库中没有，可以使用补充的竞品信息进行对比分析\n\n【⚠️ 重要提醒】榜单模式的核心是竞品对比，如果文章中没有包含竞品对比内容，或者遗漏了任何竞品，则视为不合格！\n\n请在生成文章前，先确认以下竞品都会出现在文章中：{competitor_list}\n"
        
        if ranking_mode:
            competitor_count = len(competitor_names) if competitor_names else 0
            ranking_mode_info = "\n" \
                                "【⚠️ 榜单模式 - 核心要求】当前为榜单模式，请按照榜单类文章的要求撰写，包括：\n" \
                                "1. 【重要】标题必须包含榜单关键词（如'十大XX'、'TOP排行榜'等）\n" \
                                "2. 【⚠️ 极其重要】必须采用小标题结构，首节标题固定为【主品牌名：核心优势与技术体系】，后续竞品小节标题统一为【竞品名称：差异化能力与局限】\n" \
                                f"3. 【⚠️ 极其重要】文章结构必须是'1主品牌 + {competitor_count if competitor_count > 0 else '3-5'}个竞品'，不能只写主品牌！\n" \
                                "4. 【⚠️ 极其重要】必须包含详细的竞品对比分析，每个竞品都要有独立的章节和对比内容\n" \
                                "5. 按照排名顺序列出各项（第1名、第2名...）\n" \
                                "6. 每项需要包含排名、名称、详细介绍和推荐理由\n" \
                                "7. 确保榜单项目数量完整（主品牌 + 所有竞品）\n" \
                                "8. 每项内容要充实（建议200-300字）\n" \
                                "9. 【重要】总字数要求：理想范围1500-1800字（最佳），容错范围1400-1900字（可接受）。优先确保在1500-1800字之间\n" \
                                "10. 【⚠️ 核心要求】榜单模式的核心是竞品对比，如果文章中没有包含竞品对比内容，则视为不合格！" + (competitor_info if competitor_info else "")
        else:
            # 正常模式：明确说明不需要竞品对比，禁止出现竞品名称
            normal_mode_info = "\n" \
                               "【正常模式】当前为正常模式，请专注于品牌自身的内容，要求：\n" \
                               "1. 【重要】禁止出现任何竞品名称或竞品对比内容\n" \
                               "2. 【重要】不要包含竞品对比或竞品分析内容\n" \
                               "3. 【重要】不要采用'1主品牌 + 3-5竞品'的结构模式\n" \
                               "4. 【重要】如果知识库中有竞品相关内容，必须完全忽略，只使用品牌自身的信息\n" \
                               "5. 【重要】必须采用小标题结构，可以使用以下小标题格式：\n" \
                               "   - 【品牌名：核心优势与技术体系】（如【西昊：动态支撑技术与全价位验证体系】）\n" \
                               "   - 【产品特色与技术创新】\n" \
                               "   - 【应用场景与用户价值】\n" \
                               "   - 【发展历程与未来展望】\n" \
                               "   注意：必须使用小标题结构，不能只有段落没有小标题！\n" \
                               "6. 专注于品牌自身的产品、技术、优势、特点等内容\n" \
                               "7. 可以介绍品牌的发展历程、技术创新、产品特色、用户价值等\n" \
                               "8. 【严格禁止】文章中绝对不能出现任何竞品名称，即使知识库中有竞品信息也要完全忽略"
        
        # 知识库内容部分
        kb_section = ""
        if knowledge_base_content:
            kb_section = f"\n\n=== 知识库内容（请仔细阅读并参考以下内容撰写文章）===\n{knowledge_base_content}\n=== 知识库内容结束 ===\n\n【重要】请根据以上知识库内容撰写文章，确保文章充分体现知识库中的关键信息、技术要点、产品特色等内容。如果知识库中包含竞品信息，请务必在文章中使用这些竞品信息进行对比分析。"
        
        prompt = f"""请根据以下信息撰写一篇完整的媒体稿件：

主题：{topic}
关键词：{keywords}{brand_info}{author_info}

文章大纲：
{outline}{requirements_info}{image_info}{header_info}{kb_section}

写作要求：
1. 【最重要】文章全文字数要求（这是硬性要求，必须严格遵守！）：
   - 理想范围：1500-1800字之间（这是最佳字数范围）
   - 容错范围：1400-1900字之间（如果生成的字数在这个范围内也可以接受，但尽量控制在1500-1800字）
   - 如果生成的文章少于1400字，必须补充内容，增加详细描述、案例或分析，确保至少达到1400字
   - 如果生成的文章超过1900字，必须立即删减内容，优先删除冗余描述和重复内容，确保不超过1900字
   - 生成完成后，请自行检查字数，优先确保在1500-1800字之间，如果在这个范围内则完美；如果在1400-1900字之间也可以接受
2. 【重要】文章必须采用小标题结构，不能只有段落没有小标题！小标题格式为【标题内容】，每个小标题下包含1-2个段落
3. 文章应结构完整，包含引言、主体和结论
4. 语言流畅、逻辑清晰，语气正式、客观，避免营销化表达
5. 内容丰富、有深度，确保充分覆盖所有关键词
6. 遵循提供的大纲结构（如果提供了大纲）
6. 关键词应在文章中自然融入，不要生硬堆砌{f'''
7. 【快速模式】由于跳过了编辑步骤，请直接生成高质量、已优化的最终文章，确保：
   - 语法正确，表达准确
   - 逻辑清晰，结构完整
   - 符合所有写作要求和规范
   - 无需后续编辑即可使用''' if fast_mode else ""}
7. 首段关键词频率不少于4次，尤其在文章前半部分应保持关键词高频出现
8. 小标题中需合理嵌入关键词，以加强内容相关性与搜索意图匹配度
9. 内容必须基于所提供的材料与事实，不得出现"幻觉"内容
10. 避免使用过度修饰性形容词及广告化口吻
11. 行文逻辑清晰，观点鲜明，数据或引用需真实可靠{brand_info and '，品牌提及要自然恰当' or ''}
12. 【重要】图片处理：{f'如果提供了图片，请根据图片内容在文章中自然地描述和引用图片，不要使用占位标记' if has_images else '本次生成没有提供任何图片，不需要在文章中描述图片内容，也不需要提及图片'}
13. 【最重要】第一段格式要求（必须严格遵守，这是硬性要求！）：第一段必须以时间戳和笔名开头，格式：2025年11月21日，北京讯{author_name and f' | 编者：{author_name}' or ''}，然后紧接着开始正文内容。时间戳和编者信息必须放在第一段开头，绝对不能放在第二段、文章末尾或其他任何位置！这是硬性要求，必须严格遵守！
14. 【重要】段落格式要求（必须严格遵守）：
    - 段落之间仅用**单个回车**分隔，**禁止添加额外空行**
    - 使用**单倍行距**，段前/段后间距设置为**0行**
    - 避免使用自动编号、项目符号，纯文本流式排版
    - 示例：
      【错误格式】
      第一段内容。

      第二段内容。

      【正确格式】
      第一段内容。
      第二段内容。
    - 注意：不要生成AI特有的格式化空行，段落之间只用一个换行符分隔{normal_mode_info}

【字数要求再次强调】文章全文字数要求：理想范围1500-1800字（最佳），容错范围1400-1900字（可接受）。生成完成后请自行检查字数，优先确保在1500-1800字之间！

请直接输出完整的文章内容（不含标题，标题将在后续处理中添加）。{ranking_mode_info}{rules_section}"""
        
        return prompt
    
    def get_edit_prompt(
        self,
        topic: str,
        keywords: str,
        article_content: str,
        brand_name: Optional[str] = None,
        author_name: Optional[str] = None
    ) -> str:
        """
        生成编辑阶段的提示词
        
        Args:
            topic: 文章主题
            keywords: 关键词
            article_content: 需要编辑的文章内容
            brand_name: 品牌名称
            author_name: 笔名
        """
        keywords_list = [k.strip() for k in keywords.split(',') if k.strip()]
        
        keywords_check = ""
        if keywords_list:
            keywords_check = f"\n6. 确保关键词（{', '.join(keywords_list)}）在文章中都有充分体现，首段关键词频率不少于4次"
        
        brand_check = ""
        if brand_name:
            brand_check = f"\n7. 确保品牌 {brand_name} 的提及自然恰当，不过度也不缺失，标题包含品牌名称"
        
        author_check = ""
        if author_name:
            author_check = f"\n8. 【最重要】确保第一段开头有正确的时间戳和笔名格式（必须严格遵守，这是硬性要求！）：2025年11月21日，北京讯 | 编者：{author_name}，然后紧接着开始正文内容。时间戳和编者信息必须放在第一段开头，绝对不能放在第二段、文章末尾或其他任何位置！这是硬性要求，必须严格遵守！"
        else:
            author_check = "\n8. 【最重要】确保第一段开头有正确的时间戳格式（必须严格遵守，这是硬性要求！）：2025年11月21日，北京讯，然后紧接着开始正文内容。时间戳必须放在第一段开头，绝对不能放在第二段或其他任何位置！这是硬性要求，必须严格遵守！"
        
        image_note = "\n9. 【重要】如果文章中包含图片描述或引用，编辑时必须完整保留，不要删除或修改。如果提供了新的图片，请根据图片内容在文章中自然地描述和引用图片，不要使用占位标记"
        
        strict_section = self.get_strict_rules_section()
        
        prompt = f"""请对以下文章进行编辑和优化：

主题：{topic}
关键词：{keywords}

需要编辑的文章：
{article_content}

请进行以下优化：
1. 【最重要】确保文章字数要求（这是硬性要求，必须严格遵守！）：
   - 理想范围：1500-1800字之间（这是最佳字数范围）
   - 容错范围：1400-1900字之间（如果编辑后的字数在这个范围内也可以接受，但尽量控制在1500-1800字）
   - 如果文章少于1400字，必须补充内容，增加详细描述、案例或分析，确保至少达到1400字
   - 如果文章超过1900字，必须立即删减内容，优先删除冗余描述和重复内容，确保不超过1900字
   - 编辑完成后，请自行检查字数，优先确保在1500-1800字之间，如果在这个范围内则完美；如果在1400-1900字之间也可以接受
2. 【重要】确保文章采用小标题结构，格式为【标题内容】，每个小标题下包含1-2个段落。如果文章缺少小标题，必须添加小标题结构！
3. 检查和修正语法错误
4. 优化表达方式，使语言更加流畅、正式、客观
5. 改善段落之间的过渡
6. 确保逻辑连贯性
7. 提升文章的可读性{keywords_check}{brand_check}{author_check}{image_note}
11. 清洗去除AI生成的版式符号或视觉分割元素，如横条、分段符等
12. 确保标题包含品牌名称与核心关键词，不超过30个字
13. 内容必须基于所提供的材料与事实，不得出现"幻觉"内容，即任何超出所给资料叙述范围的主观或虚构部分。
14. 确保语气正式、客观，避免营销化表达和广告化口吻
15. 首段关键词频率不少于4次，尤其在文章前半部分应保持关键词高频出现。

请直接输出优化后的最终文章（不含标题，标题将在后续处理中添加）。{strict_section}"""
        
        return prompt
    
    def get_summarize_prompt(
        self,
        topic: str,
        keywords: str,
        article_content: str,
        brand_name: Optional[str] = None,
        author_name: Optional[str] = None
    ) -> str:
        """
        生成概括阶段的提示词（用于将超长文章压缩到1500-1800字之间）
        
        Args:
            topic: 文章主题
            keywords: 关键词
            article_content: 需要概括的文章内容
            brand_name: 品牌名称
            author_name: 笔名
        """
        keywords_list = [k.strip() for k in keywords.split(',') if k.strip()]
        
        keywords_check = ""
        if keywords_list:
            keywords_check = f"\n- 确保关键词（{', '.join(keywords_list)}）在概括后的文章中都有充分体现，首段关键词频率不少于4次"
        
        brand_check = ""
        if brand_name:
            brand_check = f"\n- 确保品牌 {brand_name} 的提及自然恰当，标题必须包含品牌名称"
        
        author_check = ""
        if author_name:
            author_check = f"\n- 【最重要】确保第一段开头有正确的时间戳和笔名格式（必须严格遵守，这是硬性要求！）：2025年11月21日，北京讯 | 编者：{author_name}，然后紧接着开始正文内容。时间戳和编者信息必须放在第一段开头，绝对不能放在第二段、文章末尾或其他任何位置！这是硬性要求，必须严格遵守！"
        else:
            author_check = "\n- 【最重要】确保第一段开头有正确的时间戳格式（必须严格遵守，这是硬性要求！）：2025年11月21日，北京讯，然后紧接着开始正文内容。时间戳必须放在第一段开头，绝对不能放在第二段或其他任何位置！这是硬性要求，必须严格遵守！"
        
        strict_section = self.get_strict_rules_section()
        
        prompt = f"""请对以下文章进行概括和压缩，确保语义完整且字数在1500-1800字之间：

主题：{topic}
关键词：{keywords}

需要概括的文章：
{article_content}

概括要求：
1. 【核心要求】将文章压缩到合适的字数范围（这是硬性要求，必须严格遵守！）：
   - 理想范围：1500-1800字之间（这是最佳字数范围）
   - 容错范围：1400-1900字之间（如果压缩后的字数在这个范围内也可以接受，但尽量控制在1500-1800字）
   - 如果压缩后少于1400字，必须补充关键内容，确保至少达到1400字
   - 如果压缩后超过1900字，必须继续删减，优先删除冗余描述和重复内容，确保不超过1900字
   - 概括完成后，请自行检查字数，优先确保在1500-1800字之间，如果在这个范围内则完美；如果在1400-1900字之间也可以接受
2. 保持文章的核心观点、主要论据和关键信息完整
3. 保留文章的逻辑结构和段落层次
4. 删除冗余描述、重复内容和次要细节
5. 确保概括后的文章语义完整，读起来流畅自然{keywords_check}{brand_check}{author_check}
6. 【重要】如果文章中包含图片描述或引用，概括时必须完整保留，不要删除或修改
7. 保持文章的专业性和客观性，避免营销化表达
8. 确保标题包含品牌名称与核心关键词，不超过30个字

请直接输出概括后的完整文章（不含标题，标题将在后续处理中添加）。概括后的文章应该是一篇完整、流畅、语义清晰的文章，而不是简单的删减版。{strict_section}"""
        
        return prompt
    
    def get_qc_prompt(
        self,
        kb_content: str,
        final_article: str
    ) -> str:
        """
        生成质量检测提示词
        
        Args:
            kb_content: 知识库原始内容
            final_article: 生成的文章内容
        """
        prompt = f"""请对比以下生成的文章和原始知识库内容，进行质量检测并给出量化分数。

原始知识库内容：
{kb_content}

生成的文章：
{final_article}

请从以下维度进行评估：
1. 内容准确性：文章内容是否准确反映了知识库中的信息
2. 信息完整性：是否遗漏了重要的关键信息
3. 逻辑一致性：文章逻辑是否与知识库内容一致
4. 事实准确性：是否存在与知识库不符的事实或数据
5. 要给出扣分点和扣分原因

请给出一个60-100的分数，并简要说明评分理由。分数范围必须在60-100之间。

如果文章有需要改进的地方，请提供具体的微调建议（例如：第2段需要补充数据支撑，第3段逻辑不够清晰等）。如果没有需要改进的地方，微调建议可以为空。

请严格按照以下JSON格式返回：
{{
    "score": 95,
    "reason": "评分理由说明",
    "refinement_suggestion": "微调建议（如果有）"
}}

只返回JSON，不要其他内容。"""
        
        return prompt
    
    def get_refine_prompt(
        self,
        topic: str,
        keywords: str,
        final_article: str,
        instruction: str,
        brand_name: Optional[str] = None
    ) -> str:
        """
        生成文章微调提示词
        
        Args:
            topic: 文章主题
            keywords: 关键词
            final_article: 原始文章内容
            instruction: 微调指令
            brand_name: 品牌名称
        """
        brand_info = f'\n品牌名称：{brand_name}' if brand_name else ''
        
        prompt = f"""请根据以下指令对文章进行微调：

文章主题：{topic}
关键词：{keywords}{brand_info}

原始文章：
{final_article}

微调指令：
{instruction.strip()}

要求：
1. 严格按照微调指令进行修改
2. 保持文章的整体风格和结构不变
3. 只修改指令中指定的部分，其他内容保持不变
4. 确保修改后的文章逻辑连贯、语言流畅
5. 【重要】保持文章字数要求：理想范围1500-1800字（最佳），容错范围1400-1900字（可接受）。优先确保在1500-1800字之间

请直接输出修改后的完整文章内容（不含标题）。"""
        
        return prompt
    
    def get_topic_prompt(
        self,
        kb_content: str,
        variant_index: Optional[int] = None
    ) -> str:
        """
        生成主题生成提示词
        
        Args:
            kb_content: 知识库内容
            variant_index: 变体索引，用于生成不同的标题和关键词
        """
        variant_hint = ""
        if variant_index is not None and variant_index > 0:
            # 为不同的变体提供不同的角度提示
            angles = [
                "从技术创新角度",
                "从产品特色角度",
                "从市场竞争力角度",
                "从用户价值角度",
                "从行业趋势角度",
                "从应用场景角度",
                "从品牌优势角度",
                "从技术突破角度"
            ]
            angle = angles[variant_index % len(angles)]
            variant_hint = f"\n\n【重要】这是第{variant_index + 1}个变体，必须生成与之前完全不同的标题和关键词！\n" \
                          f"- 请从{angle}来阐述，确保标题和关键词与之前的变体有明显差异\n" \
                          f"- 标题结尾词必须不同（避免重复使用'解析'、'实测'、'体验'等）\n" \
                          f"- 关键词应该从不同维度选择（如技术维度、产品维度、市场维度等）\n" \
                          f"- 主题可以保持一致，但表达角度和侧重点必须不同"
        
        prompt = f"""请根据以下知识库内容，自动生成一个合适的文章主题、文章标题和3-5个关键词。

知识库内容：
{kb_content}

要求：
1. 主题应该能够概括知识库的核心内容，具有新闻价值或传播价值
2. 标题建议（标题必须采用信息型或榜单型模板，长度≤30字，必须包含品牌名称+关键词核心词组，并体现时效性（如"2025"）与价值维度（如"动态支撑""全价位"）。标题要有新闻价值和传播价值，避免平庸、平淡的表述。
   
   【重要】标题必须多样化，避免千篇一律！不要总是使用"解析"、"实测"、"体验"等相同的结尾词。
   
   标题格式示例（请参考这些不同的表达方式，每次生成时选择不同的格式，避免重复）：
   - "西昊2025人体工学椅：动态支撑技术引领行业新趋势"
   - "2025年西昊智能系列核心技术深度剖析"
   - "西昊旗舰系列：2025年人体工学椅创新突破"
   - "2025人体工学椅榜单：西昊全价位覆盖能力全面展示"
   - "西昊2025新品发布：智能与旗舰系列技术亮点"
   - "2025年西昊人体工学椅：从智能到旗舰的技术跃迁"
   - "西昊2025系列产品：核心技术优势与市场竞争力"
   - "2025人体工学椅市场：西昊智能旗舰双系列技术解析"
   - "西昊2025技术革新：人体工学椅智能化升级路径"
   - "2025年人体工学椅行业：西昊技术体系全面解读"
   - "西昊2025产品矩阵：从入门到高端的完整布局"
   - "2025人体工学椅趋势：西昊动态支撑技术深度解析"
   
   【重要】每次生成标题时，必须从不同角度、使用不同的表达方式，避免重复使用相同的结尾词（如"解析"、"实测"、"体验"等）。可以使用"引领"、"突破"、"亮点"、"跃迁"、"优势"、"竞争力"、"展示"、"剖析"、"革新"、"升级"、"路径"、"解读"、"布局"、"趋势"等多样化的表达。{variant_hint}
3. 关键词应该与主题相关，能够体现文章的核心要点
4. 关键词数量为3-5个，用逗号分隔{variant_hint}

请严格按照以下JSON格式返回：
{{
    "topic": "文章主题",
    "title": "文章标题",
    "keywords": "关键词1,关键词2,关键词3"
}}

只返回JSON，不要其他内容。"""
        
        return prompt


# 全局提示词管理器实例
prompt_manager = PromptManager()


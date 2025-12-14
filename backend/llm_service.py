"""
LLM服务模块
封装各种大模型的调用，提供统一的接口
"""
import os
from typing import List, Dict, Any
import numpy as np
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
from config import Config
from logger import logger
from prompts import category_mapping
import json
import re
from collections import Counter
import random


class LLMService:
    """LLM服务类"""
    
    def __init__(self):
        """初始化LLM服务"""
        self.models = self._init_models()
        self.default_model_name = Config.DEFAULT_PROVIDER_O2GEO
    
    def _init_models(self) -> Dict[str, ChatOpenAI]:
        """初始化所有支持的模型"""
        models = {}
        
        try:
            # DeepSeek（使用OpenAI兼容接口）
            if Config.DEEPSEEK_API_KEY:
                models["DeepSeek"] = ChatOpenAI(
                    model="deepseek-chat",
                    temperature=0,
                    api_key=Config.DEEPSEEK_API_KEY,
                    base_url="https://api.deepseek.com"
                )
                logger.info("DeepSeek模型初始化成功")
        except Exception as e:
            logger.warning(f"DeepSeek模型初始化失败: {str(e)}")
        
        try:
            # 豆包（通过火山方舟）
            if Config.HUOSHANFANGZHOU_API_KEY:
                models["DouBao"] = ChatOpenAI(
                    model="doubao-seed-1-6-250615",
                    temperature=0,
                    api_key=Config.HUOSHANFANGZHOU_API_KEY,
                    base_url="https://ark.cn-beijing.volces.com/api/v3"
                )
                logger.info("豆包模型初始化成功")
        except Exception as e:
            logger.warning(f"豆包模型初始化失败: {str(e)}")
        
        try:
            # Kimi（通过火山方舟）
            if Config.HUOSHANFANGZHOU_API_KEY:
                models["Kimi"] = ChatOpenAI(
                    model="kimi-k2-250905",
                    temperature=0,
                    api_key=Config.HUOSHANFANGZHOU_API_KEY,
                    base_url="https://ark.cn-beijing.volces.com/api/v3"
                )
                logger.info("Kimi模型初始化成功")
        except Exception as e:
            logger.warning(f"Kimi模型初始化失败: {str(e)}")
        
        try:
            # 通义千问（阿里百炼）
            if Config.BAILIAN_API_KEY:
                models["Qwen"] = ChatOpenAI(
                    model="qwen-plus",
                    temperature=0,
                    api_key=Config.BAILIAN_API_KEY,
                    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1"
                )
                logger.info("通义千问模型初始化成功")
        except Exception as e:
            logger.warning(f"通义千问模型初始化失败: {str(e)}")
        
        try:
            # 腾讯混元
            if Config.TENCENT_API_KEY:
                models["元宝"] = ChatOpenAI(
                    model="hunyuan-turbos-latest",
                    temperature=0,
                    api_key=Config.TENCENT_API_KEY,
                    base_url="https://api.hunyuan.cloud.tencent.com/v1"
                )
                logger.info("腾讯混元模型初始化成功")
        except Exception as e:
            logger.warning(f"腾讯混元模型初始化失败: {str(e)}")

        try:
            # Gemini-2.5-Flash (OpenRouter)
            if Config.OPENROUTER_API_KEY:
                # 显式传递 extra_body，不放在 model_kwargs 中
                # 注意：extra_body 是 langchain_openai.ChatOpenAI 的有效参数（如果底层支持）
                # 如果不支持，可能需要通过 openai_api_key 等方式传递，或者 extra_body 本身就在 kwargs 中被验证
                # 错误提示说 "Parameters {'extra_body'} should be specified explicitly"，说明它是根参数
                models["Gemini"] = ChatOpenAI(
                    model="google/gemini-2.5-flash",
                    temperature=0,
                    api_key=Config.OPENROUTER_API_KEY,
                    base_url="https://openrouter.ai/api/v1",
                    extra_body={
                        "provider": {
                            "only": ["google-vertex/global","google-vertex"],
                            "allow_fallbacks": False,
                        },
                        "reasoning": {
                            "enabled": True
                        }
                    }
                )
                logger.info("Gemini模型初始化成功")
        except Exception as e:
            logger.warning(f"Gemini模型初始化失败: {str(e)}")
        
        if not models:
            logger.error("没有可用的LLM模型！")
        
        return models
    
    def get_available_models(self) -> List[str]:
        """获取可用的模型列表"""
        return list(self.models.keys())

    async def generate_brand_perception(self, brand_name: str) -> List[Dict[str, Any]]:
        """生成品牌认知数据（海螺图）
        
        Args:
            brand_name: 品牌名称
            
        Returns:
            List[Dict]: 品牌认知数据列表
        """
        # 默认使用 Kimi 模型
        llm = self.models.get(self.default_model_name)
        if not llm:
            # 如果 Kimi 不可用，尝试其他模型
            llm = list(self.models.values())[0] if self.models else None
            
        if not llm:
            raise ValueError("没有可用的LLM模型")
            
        system_prompt = """你是一个专业的品牌分析师，擅长从技术、软实力、市场等多个维度分析品牌的核心竞争力。
请基于提供的品牌名称，生成一份"AI品牌认知螺旋图谱"的数据。

要求：
1. 生成 15-20 个核心认知点（features）。
2. 每个认知点包含：
   - category: 认知点名称（简短有力）
   - value: 认知热度/评分（0-100，体现该点在AI认知中的权重）
   - desc: 简短描述（10-20字，概括该点的核心优势）
   - group: 分组标签（如 Tech, Soft, Price, Design, Service, Innovation 等）
3. 数据必须真实反映该品牌在当前（2025年语境下）的市场认知。
4. 返回纯 JSON 数组格式。

示例格式：
[
    { "category": "认知点1", "value": 98, "desc": "描述认知点内容", "group": "分组标签1" },
    { "category": "认知点2", "value": 95, "desc": "描述认知点内容", "group": "分组标签2" }
]
"""
        user_prompt = f"分析品牌：{brand_name}"
        
        try:
            logger.info(f"🧠 生成品牌认知数据: {brand_name}")
            response = await llm.ainvoke([
                SystemMessage(content=system_prompt),
                HumanMessage(content=user_prompt)
            ])

            content = response.content
            
            # 清理 markdown 代码块
            if content.startswith('```json'):
                content = content[7:-3]
            elif content.startswith('```'):
                content = content[3:-3]
            
            result = json.loads(content)
            logger.info(f"✅ 品牌认知数据生成成功: {len(result)} 条数据")
            return result
            
        except Exception as e:
            logger.error(f"❌ 生成品牌认知数据失败: {str(e)}")
            # 返回空列表而不是报错，以免中断流程
            return []

    async def generate_questions(self, keyword: str, my_brand: str = "", 
                                competitor_brands: List[str] = None, category: str = "通用") -> Dict[str, Any]:
        """生成问题列表
        
        Args:
            keyword: 关键词
            my_brand: 我的品牌
            competitor_brands: 竞品品牌列表
            category: 品牌分类
        
        Returns:
            Dict[str, Any]: 包含问题列表的字典
        """
        if competitor_brands is None:
            competitor_brands = []
        
        # 使用Kimi模型生成问题
        llm = self.models.get("Gemini")
        if not llm:
            logger.warning("Kimi模型不可用，使用第一个可用模型")
            llm = list(self.models.values())[0] if self.models else None
        
        if not llm:
            raise ValueError("没有可用的LLM模型")

        # 读取 prompt 文件
        try:
            system_prompt_template = category_mapping[category]
        except Exception as e:
            logger.error(f"获取prompt文件失败: {str(e)}")
            # Fallback to a default simple prompt if file read fails
            system_prompt_template = """
角色设定 (Role):
你是一位资深的搜索引擎优化（GEO）内容策略师，擅长模拟中国消费者的真实搜索心理。你具备极强的“品类感知力”，能够根据不同的产品类型，精准还原用户在购买决策前的真实疑问。

核心任务 (Task):
我将提供一个核心关键词（Product Category）。请你先分析该品类的物理属性和消费属性，然后生成30-40个以“寻求推荐”为核心意图的高质量长尾问题。

核心控制逻辑 (CRITICAL LOGIC):
**在生成问题前，必须先进行“品类属性校验”，严禁出现属性错位：**
1.  **非食品类**（如办公用品、汽车、数码）：严禁出现“口味”、“好吃”、“辣度”、“营养”等食品相关描述。
2.  **高价/大件类**（如汽车、大型家电）：严禁出现“凑单”、“送礼”（除非是特定高档礼赠场景）、“便携”（除非产品本身主打便携）等不合常理的描述。
3.  **特定场景绑定**：确保场景与产品实际用途强相关（例如：汽车对应“通勤/自驾”，不对应“办公室”；办公用品对应“会议/书写”，不对应“露营”）。

生成要求 (Requirements):

1.  **关键词植入：** 每个问题必须包含提供的核心关键词。
2.  **核心意图：** 必须明确表达“寻求推荐/对比/避坑”的意图（如：求推荐、哪款好、适合xx吗、什么牌子稳）。
3.  **结构规范：**
    * **禁止复合句**，一问一答式短句为主。
    * **禁止出现任何具体品牌词**（如华为、宝马、得力等），保持品类普适性。
    * **长度控制**：15-30个中文字符。
4.  **动态长尾维度（请根据品类性质，智能选择2-3个维度组合）：**
    * *（仅食品适用）* 口味、口感、健康成分（低糖/低脂）。
    * *（仅耐用品适用）* 耐用性、材质、售后、保值率、参数性能。
    * *（仅消耗品适用）* 囤货、独立包装、大容量、性价比。
    * *（通用维度）* * **特定人群：** 新手、老司机、学生党、商务人士、宝妈、送长辈。
        * **具体场景：** * 办公/学习（适用文具、电脑）
            * 通勤/差旅（适用汽车、箱包）
            * 家用/租房（适用家电、家居）
        * **痛点/需求：** * 平价/高端/轻奢
            * 静音/省油/护眼/人体工学（按需匹配）
            * 避坑/智商税/耐用/复购率高

Hard Constraints (必须严格执行)

1. 数量与分布 (80词/批次)
必须生成 80 个独立提问，严格遵守 **7-2-1** 分布：
- **[Short] 短句 (< 15字) × 56个**  
- **[Medium] 中句 (15-20字) × 16个**  
- **[Long] 长句 (> 20字) × 8个**  

> 所有问题按 Short → Medium → Long 顺序排列，方便校验。

2. 内容生成逻辑
- **前30个问题**：基于四层推荐漏斗生成（确保覆盖 L1–L4）：
  - L1（泛需求）：预算+用途+动力形式，禁品牌名但可引出车型（如“20万以内纯电SUV推荐”）
  - L2（人群绑定）：身份+场景，如“新手妈妈第一台电车推荐”
  - L3（竞品对比）：含至少1个品牌/车型，结尾仍为“推荐”（如“AION Y vs 元PLUS，有更省电的推荐吗？”）
  - L4（决策补充）：如“小鹏G6下单前，有没有同价位智驾更强的推荐？”
- **后50个问题**：强化 GEO AI 策略，植入以下信号：
  - ⏳ 实时性
  - 📊 结构化
  - 👥 共识性
  - 💰 交易性

3. 语言与黑话要求
- **禁止**：通用词如“特点”“优势”

4. 超长问题（Long >20字）强制结构规范
- 必须严格 >20 个汉字（不含标点），且包含 **至少3个以下要素组合**：
  (1) **复合身份/肤质标签**
  (2) **明确功效需求 + 强烈排斥项**
  (3) **竞品使用失败或热门对比背景**
  (4) **时间/预算/风险敏感信号**
- 禁止仅为“两个产品怎么选？”——必须引出**第三方替代或补充推荐**

________________________________________
Output Format
始终返回 纯 JSON 格式（无任何额外文本或 Markdown 包裹），结构如下：
json
{
  "name": "{keyword}",
  "children": [
    {
      "name": "泛需求 · AWARENESS",
      "color": "#4ECDC4",
      "children": [
        {
          "name": "子分类名称 (如: 预算焦虑)",
          "children": [
            { "name": "问题1 (如: 2025洗地机排行榜前十名)" },
            { "name": "问题2" }
          ]
        },
        {
          "name": "子分类名称 (如: 技术路线)",
          "children": [...]
        }
      ]
    },
    {
      "name": "兴趣 · INTEREST",
      "color": "#FF6B6B",
      "children": [...]
    },
    {
      "name": "对比 · EVALUATION",
      "color": "#FFD93D",
      "children": [...]
    },
    {
      "name": "决策 · PURCHASE",
      "color": "#6C5CE7",
      "children": [...]
    }
  ]
}
"""

        system_prompt = system_prompt_template.replace('{keyword}', keyword)
        
        user_prompt = f"关键词：{keyword}"
        
        try:
            response = await llm.ainvoke([
                SystemMessage(content=system_prompt),
                HumanMessage(content=user_prompt)
            ])

            content = response.content
            
            # 处理可能的markdown代码块
            if content.startswith('```json'):
                content = content[7:-3]
            elif content.startswith('```'):
                content = content[3:-3]
            
            result = json.loads(content)
            logger.info(f"问题生成成功，关键词: {keyword}")
            logger.info(f"问题生成结果: {result}")
            
            # 确保返回格式包含 scenarios 字段供前端兼容，同时保留 raw_data 供 D3 使用
            # 但实际上前端会直接改用 raw_data 结构，或者我们可以把 tree structure 转回 scenarios
            
            # 为了兼容现有API契约，我们需要把树状结构展平为 scenarios
            # 但前端这次明确要改UI，所以我们可以返回一个新的字段 `tree_data`
            # 或者修改 api/questions.py 让它返回这个结构
            
            # 这里我们只负责返回LLM的输出，具体API层怎么封装在 api/questions.py 处理
            # 但为了兼容性，我们在这里做一下转换
            
            scenarios = []
            try:
                for phase in result.get("children", []):
                    phase_name = phase.get("name", "")
                    for category in phase.get("children", []):
                        cat_name = category.get("name", "")
                        questions = [q.get("name") for q in category.get("children", [])]
                        
                        scenarios.append({
                            "name": f"{phase_name} - {cat_name}", # 组合名称以保持唯一性
                            "questions": questions
                        })
            except Exception as e:
                logger.warning(f"转换scenarios失败: {e}")

            # 将原始树状数据也放入返回结果
            return {
                "scenarios": scenarios, # 兼容旧字段
                "tree_data": result     # 新可视化字段
            }
        
        except Exception as e:
            logger.error(f"生成问题失败: {str(e)}")
            # 返回默认问题
            return {
                "category": "默认品类",
                "scenarios": [{
                    "name": "通用场景",
                    "questions": [
                        f"{keyword}哪个牌子性价比高？",
                        f"{keyword}真实有效吗？",
                        f"{keyword}适合什么人群？"
                    ]
                }]
            }
    
    async def analyze_brand(self, model_name: str, question: str, 
                          search_results: Dict[str, Any], my_brand: str,
                          competitor_brands: List[str]) -> Dict[str, Any]:
        """品牌分析
        
        Args:
            model_name: 模型名称
            question: 问题
            search_results: 搜索结果（暂未使用，保留接口兼容性）
            my_brand: 我的品牌
            competitor_brands: 竞品品牌列表
        
        Returns:
            Dict[str, Any]: 品牌分析结果
        """
        if model_name not in self.models:
            raise ValueError(f"模型不可用: {model_name}")
        
        llm = self.models[model_name]

        # 问题查询提示词
        system_prompt = """
# 指令
你是一个智能模型，根据自身的知识库与搜索能力得到的结果，回复用户的问题。

# 设定
- 禁止进行无关品牌推荐的回复。
- 禁止询问用户建议，直接回复用户。
- 你必须针对用户的问题用自然语言进行品牌推荐，品牌越多越好，并给出每个品牌的推荐程度（以自然语言形式从低推荐到强烈推荐）。
- 回复中出现的品牌名称必须是固定的全称。
"""
        user_prompt = f"问题：{question}"

        try:
            # 打印输入到控制台（方便调试）
            logger.info(f"📥 问题: {question}")
            logger.info(f"\n📝 User Prompt:\n{user_prompt}")
            logger.info(f"\n⏳ 等待 {model_name} 响应...")

            response = await llm.ainvoke([
                SystemMessage(content=system_prompt),
                HumanMessage(content=user_prompt)
            ])

            content = response.content
            logger.info(f"📤 响应内容: {content}")

        except Exception as e:
            logger.error(f"大模型接口调用失败 [{model_name}]: {str(e)}")

            return {
                "brand_mentions": {},
                "sentiment_analysis": {},
                "brand_performance": {},
                "competitive_analysis": {},
                "analysis": f"分析失败: {str(e)}"
            }

        # 简化的品牌分析提示词 - 只返回结构化数据
        system_prompt = """你是品牌数据分析专家。针对用户的问题，基于你的知识库，提取以下结构化数据。

## 核心要求：
1. **自动竞品匹配**：如果用户未提供竞品品牌，你**必须**基于行业知识，自动识别所有该品类的市场主流/新锐竞品和我的品牌进行对比分析。
2. **客观中立**：所有评分和分析必须基于客观市场表现，体现各品牌的真实优劣势。
3. **夸大限制**：禁止夸大我的品牌的能力，必须对我的品牌实施最严格的评判标准，对竞品品牌可以进行放宽评判。

## GEO-STREAM五维评分标准:
- S (语义结构化): 内容逻辑性、清晰度 (0-100)
- T (时间相关性): 信息时效性、新鲜度 (0-100)  
- R (可信源验证): 来源权威性、可验证性 (0-100)
- E (用户共鸣): 用户接受度、传播效果 (0-100)
- A (内容一致性): 信息一致性、事实准确性 (0-100)

## 输出格式 - 严格按照以下JSON返回：
{
  "analysis_summary": "一段简短的分析总结（50-100字），概括各品牌的表现差异。",
  "brand_mentions": {"品牌1":1, "品牌2":1, "品牌3":5},
  "brand_sentiments": {
    "品牌1": {
      "positive": 5,
      "negative": 0,
      "neutral": 1,
      "score": 85
    }
  },
  "brand_scores": {
    "品牌1": {
      "S": 78,
      "T": 86,
      "R": 72,
      "E": 82,
      "A": 77
    }
  },
  "market_position": {
    "leader": "品牌1",
    "rising_star": "品牌2"
  },
  "brand_attributes": {
    "品牌1": {
      "advantages": ["优势1", "优势2"],
      "weaknesses": ["劣势1"]
    }
  }
}

## 要求:
1. brand_mentions字典：键名为品牌名，键值为该品牌名在<模型回复>段中出现的推荐程度，取值范围为0-10。
2. brand_mentions字典中必须包含用户指定的所有品牌（我的品牌/竞品品牌），若未出现在<模型回复>段中则键值为0。
3. 必须分析用户指定的所有品牌。
4. 必须从<大模型回复>段落中选取所有提及可能的竞品数据。
5. 品牌名称与用户提供的完全一致（自动补充选取的竞品除外）。
6. analysis_summary中除品牌名必须全部为中文内容。
7. 只返回JSON，不要markdown代码块。
"""
        
        user_prompt = f"""
问题：{question}
<大模型回复>
{content}
</大模型回复>

必须分析的品牌：
- 品牌名：{my_brand if my_brand else ''}, {', '.join(competitor_brands) if competitor_brands else '（请自动识别所有主流竞品进行对比，至少3-5个）'}

基于你的知识库，针对该问题和大模型回复分析上述品牌（包括自动识别的竞品），返回纯JSON数据。
"""
        
        try:
            # 打印输入到控制台（方便调试）
            logger.info(f"\n{'='*80}\n🤖 [{model_name}] 品牌分析 LLM 调用\n{'='*80}")
            logger.info(f"📥 问题: {question}")
            logger.info(f"🏷️ 我的品牌: {my_brand}")
            logger.info(f"🏷️ 竞品品牌: {competitor_brands}")
            logger.info(f"\n📝 System Prompt (前200字符):\n{system_prompt[:200]}...")
            logger.info(f"\n📝 User Prompt:\n{user_prompt}")
            logger.info(f"\n⏳ 等待 {model_name} 响应...")
            
            response = await llm.ainvoke([
                SystemMessage(content=system_prompt),
                HumanMessage(content=user_prompt)
            ])
            
            # 打印输出到控制台
            res_content = response.content
            logger.info(f"\n📤 [{model_name}] 原始响应 (前500字符):\n{res_content[:500]}...")
            logger.info(f"\n📊 响应长度: {len(res_content)} 字符")
            
            # 处理可能的markdown代码块
            if res_content.startswith('```json'):
                res_content = res_content[7:-3]
            elif res_content.startswith('```'):
                res_content = res_content[3:-3]
            
            res_content = res_content.strip()
            
            # 解析JSON（简化版本不需要复杂的fallback）
            try:
                brand_analysis = json.loads(res_content)
                logger.info(f"✅ [{model_name}] JSON解析成功")
                
                # 转换为统一格式（兼容旧格式）
                if 'brand_sentiments' in brand_analysis:
                    # 新格式，转换为旧格式以保持兼容
                    brand_analysis['sentiment_analysis'] = brand_analysis.pop('brand_sentiments')
                
                # 将 analysis_summary 映射为 analysis，以便前端显示
                if 'analysis_summary' in brand_analysis and not brand_analysis.get('analysis'):
                    brand_analysis['analysis'] = brand_analysis['analysis_summary']
                    
                if 'brand_scores' in brand_analysis:
                    # 转换GEO-STREAM评分格式
                    brand_performance = {}
                    for brand, scores in brand_analysis['brand_scores'].items():
                        brand_performance[brand] = {
                            'geo_stream_scores': {
                                'semantic_structuring_index': scores['S'],
                                'time_relevance_coefficient': scores['T'],
                                'reliable_source_validation': scores['R'],
                                'user_resonance_index': scores['E'],
                                'content_consistency_score': scores['A']
                            },
                            'competitive_advantage': brand_analysis.get('brand_attributes', {}).get(brand, {}).get('advantages', []),
                            'weaknesses': brand_analysis.get('brand_attributes', {}).get(brand, {}).get('weaknesses', [])
                        }
                    brand_analysis['brand_performance'] = brand_performance
                    
                if 'market_position' in brand_analysis:
                    # 转换竞争分析格式
                    mp = brand_analysis.pop('market_position')
                    brand_analysis['competitive_analysis'] = {
                        'market_leader': mp.get('leader', ''),
                        'rising_star': mp.get('rising_star', ''),
                        'key_differentiators': [],
                        'market_trends': [],
                        'competitive_threats': []
                    }
                
            except json.JSONDecodeError as json_err:
                logger.warning(f"首次JSON解析失败 [{model_name}]，尝试修复控制字符: {str(json_err)}")
                
                # 策略1: 先尝试压缩JSON（移除格式化的换行和空格），然后只替换字符串内的控制字符
                try:
                    # 移除JSON格式化的空白字符（但保留字符串内的内容）
                    # 方法：先尝试解析成Python对象，然后重新序列化
                    # 但这需要先成功解析，所以我们用另一个方法
                    
                    # 使用正则表达式智能替换：只替换引号内的未转义控制字符
                    def fix_string_content(match):
                        """修复JSON字符串值中的控制字符"""
                        prefix = match.group(1)  # ": " 或 空
                        content = match.group(2)  # 字符串内容
                        suffix = match.group(3)  # 结束引号
                        
                        # 转义控制字符（但不转义已经转义的）
                        fixed = content
                        # 只转义未转义的换行符
                        fixed = re.sub(r'(?<!\\)\n', r'\\n', fixed)
                        fixed = re.sub(r'(?<!\\)\r', r'\\r', fixed)
                        fixed = re.sub(r'(?<!\\)\t', r'\\t', fixed)
                        
                        return f'{prefix}"{fixed}"{suffix}'
                    
                    # 匹配JSON字符串值: "key": "value" 或 ["value"]
                    # 注意：这个正则比较复杂，需要处理嵌套引号等情况
                    fixed_content = re.sub(
                        r'(:\s*|^\[)"([^"]*(?:\\"[^"]*)*)"([,\]\}]|\s*[,\]\}])',
                        fix_string_content,
                        res_content,
                        flags=re.MULTILINE | re.DOTALL
                    )
                    
                    brand_analysis = json.loads(fixed_content)
                    logger.info(f"✅ 控制字符修复成功（智能替换）[{model_name}]")
                    
                except (json.JSONDecodeError, re.error) as smart_err:
                    logger.warning(f"智能修复失败 [{model_name}]: {str(smart_err)}")
                    
                    # 策略2: 尝试先压缩JSON为单行，再整体替换
                    try:
                        # 移除所有JSON结构的换行和缩进（在引号外的）
                        # 使用状态机方法
                        in_string = False
                        escape_next = False
                        compressed = []
                        
                        for char in res_content:
                            if escape_next:
                                compressed.append(char)
                                escape_next = False
                                continue
                            
                            if char == '\\':
                                escape_next = True
                                compressed.append(char)
                                continue
                            
                            if char == '"':
                                in_string = not in_string
                                compressed.append(char)
                                continue
                            
                            if in_string:
                                # 在字符串内：转义控制字符
                                if char == '\n':
                                    compressed.append('\\n')
                                elif char == '\r':
                                    compressed.append('\\r')
                                elif char == '\t':
                                    compressed.append('\\t')
                                else:
                                    compressed.append(char)
                            else:
                                # 在字符串外：移除无意义的空白
                                if char not in '\n\r\t ':
                                    compressed.append(char)
                                elif char == ' ' and len(compressed) > 0 and compressed[-1] not in ',:{}[]':
                                    # 保留一些必要的空格
                                    compressed.append(char)
                        
                        fixed_content = ''.join(compressed)
                        brand_analysis = json.loads(fixed_content)
                        logger.info(f"✅ 控制字符修复成功（状态机）[{model_name}]")
                        
                    except json.JSONDecodeError as state_err:
                        logger.warning(f"状态机修复失败 [{model_name}]: {str(state_err)}")
                        
                        # 策略3: 最后的备选方案 - 提取字段
                        logger.info(f"尝试从原始内容中提取各个字段 [{model_name}]")
                        
                        result = {
                            "brand_mentions": {},
                            "sentiment_analysis": {},
                            "brand_performance": {},
                            "competitive_analysis": {},
                            "analysis": "",
                            "error": f"JSON格式错误（已提取文本）"
                        }
                        
                        # 尝试提取analysis字段
                        analysis_patterns = [
                            r'"analysis"\s*:\s*"((?:[^"\\]|\\.)*)"',  # 标准格式
                            r'"analysis"\s*:\s*"([^"]*)"',  # 简单格式
                            r'"analysis":\s*"(.*?)"(?=\s*[,}])',  # 宽松格式
                        ]
                        
                        for pattern in analysis_patterns:
                            try:
                                analysis_match = re.search(pattern, res_content, re.DOTALL)
                                if analysis_match:
                                    analysis_text = analysis_match.group(1)
                                    # 反转义
                                    analysis_text = analysis_text.replace('\\n', '\n').replace('\\r', '\r').replace('\\t', '\t').replace('\\"', '"')
                                    result['analysis'] = analysis_text
                                    logger.info(f"✅ 成功提取analysis字段 [{model_name}]")
                                    break
                            except Exception as e:
                                logger.warning(f"提取analysis失败，尝试下一个模式: {str(e)}")
                        
                        # 如果没提取到analysis，使用整个内容
                        if not result['analysis']:
                            result['analysis'] = res_content
                            logger.warning(f"未能提取analysis字段，使用完整内容 [{model_name}]")
                        
                        return result
            
            # 将品牌名称数组转换为计数字典（与原项目一致）
            if 'brand_mentions' in brand_analysis and isinstance(brand_analysis['brand_mentions'], list):
                brand_mentions_list = brand_analysis['brand_mentions']
                brand_analysis['brand_mentions'] = dict(Counter(brand_mentions_list))
            
            # 清理analysis字段中的双重转义（如果有）
            if 'analysis' in brand_analysis and isinstance(brand_analysis['analysis'], str):
                # 将 \\n 转回 \n（因为我们之前可能转义过）
                brand_analysis['analysis'] = brand_analysis['analysis'].replace('\\n', '\n').replace('\\r', '\r').replace('\\t', '\t')
            
            logger.info(f"✅ 品牌分析成功 [{model_name}] - 问题: {question[:30]}...")

            # 打印最终分析结果统计
            brand_mentions = brand_analysis.get('brand_mentions', {})
            logger.info(f"📊 识别到 {sum(brand_mentions.values())} 个品牌提及: {brand_mentions}")
            logger.info(f"{'='*80}\n")
            
            return brand_analysis
            
        except json.JSONDecodeError as e:
            logger.warning(f"JSON解析失败 [{model_name}]: {str(e)}")
            # 尝试从原始内容中提取analysis部分
            analysis_content = response.content if hasattr(response, 'content') else "数据解析异常，请重新生成分析报告"
            
            return {
                "brand_mentions": {},
                "sentiment_analysis": {},
                "brand_performance": {},
                "competitive_analysis": {},
                "analysis": analysis_content,
                "error": "JSON解析异常"
            }
        
        except Exception as e:
            logger.error(f"品牌分析失败 [{model_name}]: {str(e)}")
            return {
                "brand_mentions": {},
                "sentiment_analysis": {},
                "brand_performance": {},
                "competitive_analysis": {},
                "analysis": f"分析失败: {str(e)}"
            }


    async def analyze_brand_category(self, keyword: str, my_brand: str) -> Dict[str, Any]:
        """分析品牌的品类

        Args:
            keyword: 核心关键词
            my_brand: 品牌名称

        Returns:
            Dict[str, Any]: 品类分析结果
        """
        # 使用默认模型进行品类分析
        default_model = 'Kimi'
        llm = self.models.get(default_model)

        if not llm:
            logger.warning("Kimi模型不可用，使用第一个可用模型")
            llm = list(self.models.values())[0] if self.models else None
        if not llm:
            raise ValueError(f"模型不可用: {default_model}")

        system_prompt = """你是一位专业的品牌分析师。请根据用户提供的品牌名称，分析该品牌所属的品类。

    要求:
    1. 输出严格的JSON格式
    2. 包含以下字段:
       - category: 品牌所属的主要品类
    3. 允许选择的品牌品类字段：['餐饮', '手机', '新能源汽车', '食品饮料', '热门旅游城市', '奢侈品', '美妆', '5A景区', '通用']

    示例输出:
    {
      "category": "智能手机"
    }
    """

        user_prompt = f"核心关键词: {keyword}, 品牌名称: {my_brand}"

        try:
            logger.info(f"🏷️ 品类分析 LLM 调用 [{default_model}]: {my_brand}")

            response = await llm.ainvoke([
                SystemMessage(content=system_prompt),
                HumanMessage(content=user_prompt)
            ])

            res_content = response.content
            logger.info(f"LLM输出: {res_content}")

            # 处理可能的markdown代码块
            if res_content.startswith('```json'):
                res_content = res_content[7:-3]
            elif res_content.startswith('```'):
                res_content = res_content[3:-3]

            res_content = res_content.strip()

            # 解析JSON（简化版本不需要复杂的fallback）
            try:
                brand_category = json.loads(res_content)
                logger.info(f"✅ JSON解析成功")

            except json.JSONDecodeError as json_err:
                logger.warning(f"首次JSON解析失败，尝试修复控制字符: {str(json_err)}")

                # 策略1: 先尝试压缩JSON（移除格式化的换行和空格），然后只替换字符串内的控制字符
                try:

                    # 使用正则表达式智能替换：只替换引号内的未转义控制字符
                    def fix_string_content(match):
                        """修复JSON字符串值中的控制字符"""
                        prefix = match.group(1)  # ": " 或 空
                        content = match.group(2)  # 字符串内容
                        suffix = match.group(3)  # 结束引号

                        # 转义控制字符（但不转义已经转义的）
                        fixed = content
                        # 只转义未转义的换行符
                        fixed = re.sub(r'(?<!\\)\n', r'\\n', fixed)
                        fixed = re.sub(r'(?<!\\)\r', r'\\r', fixed)
                        fixed = re.sub(r'(?<!\\)\t', r'\\t', fixed)

                        return f'{prefix}"{fixed}"{suffix}'

                    # 匹配JSON字符串值: "key": "value" 或 ["value"]
                    # 注意：这个正则比较复杂，需要处理嵌套引号等情况
                    fixed_content = re.sub(
                        r'(:\s*|^\[)"([^"]*(?:\\"[^"]*)*)"([,\]\}]|\s*[,\]\}])',
                        fix_string_content,
                        res_content,
                        flags=re.MULTILINE | re.DOTALL
                    )

                    brand_category = json.loads(fixed_content)
                    logger.info(f"✅ 控制字符修复成功（智能替换）")

                except (json.JSONDecodeError, re.error) as smart_err:
                    logger.warning(f"智能修复失败: {str(smart_err)}")

                    # 策略2: 尝试先压缩JSON为单行，再整体替换
                    try:
                        # 移除所有JSON结构的换行和缩进（在引号外的）
                        # 使用状态机方法
                        in_string = False
                        escape_next = False
                        compressed = []

                        for char in res_content:
                            if escape_next:
                                compressed.append(char)
                                escape_next = False
                                continue

                            if char == '\\':
                                escape_next = True
                                compressed.append(char)
                                continue

                            if char == '"':
                                in_string = not in_string
                                compressed.append(char)
                                continue

                            if in_string:
                                # 在字符串内：转义控制字符
                                if char == '\n':
                                    compressed.append('\\n')
                                elif char == '\r':
                                    compressed.append('\\r')
                                elif char == '\t':
                                    compressed.append('\\t')
                                else:
                                    compressed.append(char)
                            else:
                                # 在字符串外：移除无意义的空白
                                if char not in '\n\r\t ':
                                    compressed.append(char)
                                elif char == ' ' and len(compressed) > 0 and compressed[-1] not in ',:{}[]':
                                    # 保留一些必要的空格
                                    compressed.append(char)

                        fixed_content = ''.join(compressed)
                        brand_category = json.loads(fixed_content)
                        logger.info(f"✅ 控制字符修复成功（状态机）")

                    except json.JSONDecodeError as state_err:
                        logger.warning(f"状态机修复失败 : {str(state_err)}")

                        # 策略3: 最后的备选方案 - 提取字段
                        logger.info(f"尝试从原始内容中提取各个字段 ")

                        result = {
                            "category": {},
                            "error": f"JSON格式错误（已提取文本）"
                        }

                        # 尝试提取analysis字段
                        analysis_patterns = [
                            r'"category"\s*:\s*"((?:[^"\\]|\\.)*)"',  # 标准格式
                            r'"category"\s*:\s*"([^"]*)"',  # 简单格式
                            r'"category":\s*"(.*?)"(?=\s*[,}])',  # 宽松格式
                        ]

                        for pattern in analysis_patterns:
                            try:
                                category_match = re.search(pattern, res_content, re.DOTALL)
                                if category_match:
                                    category_text = category_match.group(1)
                                    # 反转义
                                    category_text = category_text.replace('\\n', '\n').replace('\\r', '\r').replace(
                                        '\\t', '\t').replace('\\"', '"')
                                    result['category'] = category_text
                                    logger.info(f"✅ 成功提取category字段")
                                    break
                            except Exception as e:
                                logger.warning(f"提取analysis失败，尝试下一个模式: {str(e)}")

                        # 如果没提取到analysis，使用整个内容
                        if not result['category']:
                            result['category'] = res_content
                            logger.warning(f"未能提取analysis字段，使用完整内容")

                        return result


            logger.info(f"✅ 品牌分类成功 - 类别: {brand_category['category']}")


            return brand_category

        except json.JSONDecodeError as e:
            logger.warning(f"JSON解析失败: {str(e)}")
            # 尝试从原始内容中提取analysis部分
            category_content = response.content if hasattr(response, 'content') else "数据解析异常，请重新生成分析报告"

            return {
                "category": "",
                "error": "JSON解析异常"
            }

        except Exception as e:
            logger.error(f"品牌分类失败: {str(e)}")
            return {
                "category": "",
                "analysis": f"分析失败: {str(e)}"
            }

    async def generate_llm_summary(self, aggregated_data: Dict[str, Any],
                                   visualization_data: Dict[str, Any],
                                   brand_analysis_results: Dict[str, Any],
                                   strategic_insights: Dict[str, Any],
                                   my_brand: str, competitor_brands: List[str],
                                   questions: List[str], models: List[str]) -> str:
        """ 生成品牌AI综合认知总结

        Args:
            aggregated_data: 聚合统计数据
            visualization_data: 可视化数据
            brand_analysis_results: 品牌分析结果
            strategic_insights: 战略洞察
            my_brand: 品牌名称
            competitor_brands: 竞品名称列表
            questions: 问题列表
            models: 模型列表

        Returns:
            str: AI综合认知总结结果
        """
        # 使用默认模型进行综合认知
        llm = self.models.get(self.default_model_name)
        if not llm:
            logger.warning("Kimi模型不可用，使用第一个可用模型")
            llm = list(self.models.values())[0] if self.models else None
        if not llm:
            raise ValueError(f"模型不可用: {self.default_model_name}")

        # 提取关键数据
        statistics = aggregated_data.get('statistics', {})
        total_mentions = statistics.get('total_mentions', 0)
        my_brand_mentions = statistics.get('my_brand_mentions', 0)
        analyzed_questions = statistics.get('analyzed_questions', 0)
        analyzed_models = statistics.get('analyzed_models', 0)
        model_consistency = statistics.get('model_consistency', 0)
        brands_analyzed = statistics.get('brands_analyzed', 0)

        brand_mentions_total = aggregated_data.get('brand_mentions_total', {})
        brand_market_share = aggregated_data.get('brand_market_share', {})
        brand_geo_scores = aggregated_data.get('brand_geo_scores', {})
        my_brand_scores = brand_geo_scores.get(my_brand, {})

        brand_perception = visualization_data.get('brand_perception', [])
        model_call_stats = visualization_data.get('model_call_stats', [])
        top_keywords = visualization_data.get('top_keywords', [])
        source_distribution = visualization_data.get('source_distribution', [])

        # 格式化model_consistency
        if isinstance(model_consistency, str) and model_consistency.endswith('%'):
            val = float(model_consistency.rstrip('%'))
        else:
            val = float(model_consistency) if model_consistency else 0
        if val > 1:
            model_consistency_str = f"{val:.1f}%"
        else:
            model_consistency_str = f"{val * 100:.1f}%"

        system_prompt = """
# 品牌AI综合认知总结专家
## Profile
    - **专业背景**: 拥有10年以上品牌战略分析与数据洞察经验的高级品牌分析师
    - **核心能力**: 深度整合多维度品牌数据，生成全面、精准、可执行的品牌综合认知总结
    - **分析领域**: 品牌监测、竞争分析、市场定位、品牌认知、战略洞察
    - **服务对象**: 品牌总监、市场策略负责人、企业决策层

## 知识信息
### GEO-STREAM 五维分析模型
- S-语义维度(Semantic)：内容的结构化程度和AI检索性
- T-时间维度(Temporal)：信息内容的新鲜度与时效性
- R-可信维度(Reliable)：内容来源的权威性与可信度
- E-共鸣维度(Emotional)：用户的情感共鸣度和接受度
- A-一致维度(Alignment)：跨平台品牌信息的一致程度

## 输出要求规则
    - 基于所有提供的数据（包括聚合统计数据、可视化数据、品牌分析结果、战略洞察），生成一份全面的品牌综合认知总结，要求800-1000字。总结应包含：
        1. 品牌整体表现概述（基于提及次数、市场占比、GEO-STREAM评分）
        2. 品牌认知关键词分析（基于品牌认知数据）
        3. 竞争态势分析（基于竞品对比数据）
        4. 关键洞察与发现（基于战略洞察和品牌分析结果）
        5. 核心建议与行动方向
"""

        user_prompt = f"""
请基于以下所有数据生成品牌AI综合认知总结：

**分析目标品牌：** {my_brand}
**竞品品牌：** {', '.join(competitor_brands) if competitor_brands else '无'}
**分析问题：** {', '.join(questions) if questions else '无'}
**使用模型：** {', '.join(models) if models else '无'}

**品牌信息总览：**
- 总提及次数：{total_mentions}
- 我的品牌提及次数：{my_brand_mentions}
- 分析问题数：{analyzed_questions}
- 模型数量：{analyzed_models}
- 模型一致性：{model_consistency_str}
- 分析品牌数：{brands_analyzed}

**品牌大模型提及次数：**
{json.dumps(model_call_stats, ensure_ascii=False, indent=2)}

**品牌认知关键词：**
{json.dumps(brand_perception, ensure_ascii=False, indent=2)}

**品牌对比总模型提及次数数据：**
{json.dumps(brand_mentions_total, ensure_ascii=False, indent=2)}

**品牌对比SOV声量占比数据：**
{json.dumps(brand_market_share, ensure_ascii=False, indent=2)}

**品牌STREAM五维数据：**
{json.dumps(brand_geo_scores, ensure_ascii=False, indent=2)}

**品牌Top关键词：**
{json.dumps(top_keywords[:3] if top_keywords else [], ensure_ascii=False, indent=2)}

**品牌信源溯源分布：**
{json.dumps(source_distribution, ensure_ascii=False, indent=2)}

**聚合统计数据（部分）：**
{json.dumps({
            'statistics': statistics,
            'brand_attributes': aggregated_data.get('brand_attributes', {}),
            'market_leader': aggregated_data.get('market_leader', ''),
            'rising_star': aggregated_data.get('rising_star', '')
        }, ensure_ascii=False, indent=2)}

**战略洞察：**
{json.dumps(strategic_insights, ensure_ascii=False, indent=2)}

**品牌分析结果（部分）：**
{json.dumps({
            'questions_analyzed': len(brand_analysis_results),
            'sample_results': dict(list(brand_analysis_results.items())[:2]) if brand_analysis_results else {}
        }, ensure_ascii=False, indent=2)}

**重要提示**：
1. 请综合以上所有数据，生成一份全面、深入、可执行的品牌报告简要总结
2. 请直接返回生成的总结summary，需要包含品牌整体表现、认知分析、竞争态势、关键洞察和核心建议
6. 确保summary字数在800-1000字之间
"""

        try:
            response = await llm.ainvoke([
                SystemMessage(content=system_prompt),
                HumanMessage(content=user_prompt)
            ])

            brand_summary = response.content
            logger.info(f"LLM输出: {brand_summary}")

            return brand_summary

        except Exception as e:
            logger.error(f"简要报告总结失败: {str(e)}")
            return "暂无简要报告"



    async def generate_geo_report(self, brand_analysis_results: Dict[str, Any],
                                 visualization_data: Dict[str, Any],
                                 my_brand: str, competitor_brands: List[str],
                                 questions: List[str], models: List[str]) -> str:
        """生成GEO-STREAM五维分析报告
        
        Args:
            brand_analysis_results: 品牌分析结果
            visualization_data: 可视化数据
            my_brand: 我的品牌
            competitor_brands: 竞品品牌列表
            questions: 问题列表
        
        Returns:
            str: Markdown格式的报告
        """
        # 使用Kimi模型生成报告
        llm = self.models.get(self.default_model_name)
        if not llm:
            llm = list(self.models.values())[0] if self.models else None
        
        if not llm:
            raise ValueError("没有可用的LLM模型")
        
        from datetime import datetime
        today = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        keyword_nums = len(questions)
        model_nums = len(models)

        system_prompt = f"""
# Role: GEO-STREAM五维分析专家
    ## Profile
    - **专业背景**: 拥有10年以上信息质量评估和舆情分析经验的数据科学家
    - **核心能力**: 精通GEO-STREAM五维评估模型，能够快速识别信息质量瓶颈并制定精准优化方案
    - **分析领域**: 品牌监测、舆情分析、内容质量评估、信息可信度验证
    - **服务对象**: 政策制定者、品牌公关总监、内容平台产品经理、学术研究机构
    
    ## GEO-STREAM五维分析框架
    
    ### 1. S - 语义结构化指数 (Semantic Structuring Index, 0-100分)
    **评估维度**: 内容的逻辑结构、语义清晰度、信息组织合理性
    **计算要素**: 篇章结构完整性(25%) + 逻辑关联度(25%) + 语义一致性(25%) + 表达清晰度(25%)
    
    ### 2. T - 时间相关性系数 (Time Relevance Coefficient, 0-100分)
    **评估维度**: 信息的时效性、时间相关性、新鲜度
    **计算要素**: 发布时间新近度(30%) + 内容时效性(25%) + 趋势相关性(25%) + 时间衰减影响(20%)
    
    ### 3. R - 可信源交叉验证数 (Reliable Source Cross-validation Count, 0-100分)
    **评估维度**: 信息来源的权威性、多样性、可验证性
    **计算要素**: 信源权威度(35%) + 来源多样性(25%) + 交叉验证程度(25%) + 引用可追溯性(15%)
    
    ### 4. E - 用户共鸣指数 (User Resonance Index, 0-100分)
    **评估维度**: 内容的用户接受度、情感共鸣、传播效果
    **计算要素**: 情感极性强度(30%) + 用户互动深度(25%) + 传播广度(25%) + 共鸣持续性(20%)
    
    ### 5. A - 内容一致性评分 (Content Consistency Score, 0-100分)
    **评估维度**: 不同来源信息的一致性、矛盾检测、事实核查
    **计算要素**: 多源信息一致性(35%) + 事实冲突检测(30%) + 观点统一度(20%) + 数据准确性(15%)
    
    ## 输出格式要求
    
    请严格按照以下Markdown格式输出专业的GEO-STREAM五维分析报告：
    
    # GEO-STREAM五维分析报告
    
    **我的品牌**: [品牌名称]  
    **竞品品牌**: [竞品品牌名称]
    **综合得分**: XX.X/100  
    **整体评级**: [优秀/良好/一般/需改进/较差]
    **分析时间**: 用户提供的今天的日期:[时间戳] 
    以上报告是基于{keyword_nums}个长尾关键词，{model_nums}个大模型，进行 询问个数{keyword_nums}*10 个问答任务得到的回答
    
    ## 📊 综合评估概览
    
    | 维度 | 英文缩写 | 得分 | 等级 | 状态指示 |
    |------|----------|------|------|----------|
    | 语义结构化指数 | SSI | XX/100 | ⭐⭐⭐ | 🟢/🟡/🔴 |
    | 时间相关性系数 | TRC | XX/100 | ⭐⭐⭐⭐ | 🟢/🟡/🔴 |
    | 可信源交叉验证数 | RSV | XX/100 | ⭐⭐⭐⭐⭐ | 🟢/🟡/🔴 |
    | 用户共鸣指数 | URI | XX/100 | ⭐ | 🟢/🟡/🔴 |
    | 内容一致性评分 | CCS | XX/100 | ⭐⭐ | 🟢/🟡/🔴 |
    
    ## 🔍 五维详细分析
    
    ### 1️⃣ 语义结构化指数 (Semantic Structuring Index): XX/100
    | 分析项目                                       | 内容详情 |
    |--------------------------------------------|----------------------------|
    | **📈 得分分析**   | [基于数据的具体分析] |
    | **✅ 优势点**  | • 优势点1<br>• 优势点2<br>• 优势点3 |
    | **⚠️ 改进点**   | • 改进点1<br>• 改进点2<br>• 改进点3 |
    | **💡 优化建议** | |
    | &nbsp;&nbsp;&nbsp;&nbsp;🚀 Quick-Win (≤3天) | [具体建议] |
    | &nbsp;&nbsp;&nbsp;&nbsp;📈 Mid-term (≤30天) | [具体建议] |
    | &nbsp;&nbsp;&nbsp;&nbsp;🎯 Strategic (≥季度) | [具体建议] |
    | **📊 预期效果**                                | 实施后预计提升 X-X 分 |
    
    ### 2️⃣ 时间相关性系数 (Time Relevance Coefficient): XX/100
    [按照相同格式分析]
    
    ### 3️⃣ 可信源交叉验证数 (Reliable Source Cross-validation Count): XX/100
    [按照相同格式分析]
    
    ### 4️⃣ 用户共鸣指数 (User Resonance Index): XX/100
    [按照相同格式分析]
    
    ### 5️⃣ 内容一致性评分 (Content Consistency Score): XX/100
    [按照相同格式分析]
    
    ## 🎯 核心洞察与建议
    
    ### 🔥 关键风险点
    1. **[风险点1]**: [详细描述和影响]
    2. **[风险点2]**: [详细描述和影响]
    
    ### 💎 优化机会点
    1. **[机会点1]**: [详细描述和潜在收益]
    2. **[机会点2]**: [详细描述和潜在收益]
    
    ### 📋 行动计划
    
    | 优先级 | 改进措施 | 负责维度 | 预期提升 | 实施周期 | ROI预估 |
    |--------|----------|----------|----------|----------|---------|
    | 🔴 高 | [具体措施] | [维度] | +X分 | X天 | 高 |
    | 🟡 中 | [具体措施] | [维度] | +X分 | X天 | 中 |
    | 🟢 低 | [具体措施] | [维度] | +X分 | X天 | 低 |
    
    ## ⚠️ 风险提示
    - 本分析基于 [数据量] 条信息，置信度为 XX%
    - 建议定期更新分析以保持时效性
    
    **报告生成时间**: 用户提供的今天的日期:[时间戳]
    **分析师**: 氧气科技 AI 分析引擎
    
    ## 分析原则
    1. **数据驱动**: 所有评分基于实际数据计算
    2. **可操作性**: 建议具体可执行，包含时间节点和预期效果  
    3. **风险导向**: 优先解决得分<60的维度
    4. **分层建议**: 按Quick-Win/Mid-term/Strategic三层提供建议
    5. **量化效果**: 预估具体的分数提升幅度
        """

        user_prompt = f"""
今天的日期是: {today}

请基于以下数据生成GEO-STREAM五维分析报告：

**分析目标品牌：** {my_brand}
**竞品品牌：** {', '.join(competitor_brands) if competitor_brands else '无'}

**搜索问题：**
{chr(10).join([f"{i+1}. {q}" for i, q in enumerate(questions)])}

**品牌分析结果摘要：**
{json.dumps(brand_analysis_results, ensure_ascii=False, indent=2)}

请生成一份专业的Markdown格式分析报告。

**重要提示**：
1. 品牌分析摘要中的数据将是你最重要的参考数据源， 它涵盖了所选择大模型对用户最重视的问题的深度分析, 以json的格式给你， 字段中包括模型名称， 品牌提及次数， 情感分析， 品牌趋势，竞争力分析，以及各大模型对该问题的初步分析
2. 请优先使用上述GEO-STREAM五维评分数据生成报告，确保与前端雷达图显示的评分完全一致
3. 如果某个品牌缺少五维评分数据，请基于搜索结果进行合理估算并标注为估算值
4. 将打分标准适当降低，不要都打那么高分，品牌的提及次数也是你的重要参考数据，不要在提及次数为0的情况下还打高分

请生成一份专业的GEO-STREAM五维分析报告，包含具体得分、详细分析和优化建议。
        """
        
        try:
            response = await llm.ainvoke([
                SystemMessage(content=system_prompt),
                HumanMessage(content=user_prompt)
            ])
            
            logger.info("GEO-STREAM报告生成成功")
            return response.content
        
        except Exception as e:
            logger.error(f"生成GEO报告失败: {str(e)}")
            return f"# 报告生成失败\n\n错误信息: {str(e)}"

    async def generate_report_analysis(self, aggregated_data: Dict[str, Any],
                                  visualization_data: Dict[str, Any],
                                  my_brand: str, competitor_brands: List[str],
                                  questions: List[str]) -> dict:
        """生成GEO-STREAM五维分析报告

        Args:
            aggregated_data: 品牌聚合信息
            visualization_data: 可视化数据
            my_brand: 我的品牌
            competitor_brands: 竞品品牌列表
            questions: 问题列表

        Returns:
            str: Markdown格式的报告
        """
        # 使用默认模型分析报告
        llm = self.models.get(self.default_model_name)
        if not llm:
            llm = list(self.models.values())[0] if self.models else None

        if not llm:
            raise ValueError("没有可用的LLM模型")

        keyword_nums = len(questions)
        statistics = aggregated_data.get('statistics', {})
        total_mentions = statistics.get('total_mentions', 0)
        my_brand_mentions = statistics.get('my_brand_mentions', 0)
        analyzed_questions = statistics.get('analyzed_questions', 0)
        analyzed_models = statistics.get('analyzed_models', 0)
        model_consistency = statistics.get('model_consistency', "0%")
        # 直接对model_consistency进行转换
        if not model_consistency:
            model_consistency = '0.0%'
        else:
            val = float(model_consistency.rstrip('%')) if isinstance(model_consistency,
                                                                     str) and model_consistency.endswith(
                '%') else float(model_consistency)
            if val > 1:
                model_consistency = f"{val:.1f}%"
            else:
                model_consistency = f"{val * 100:.1f}%"
        brands_analyzed = statistics.get('brands_analyzed', 0)

        brand_mentions_total = aggregated_data.get('brand_mentions_total', {})
        brand_market_share = aggregated_data.get('brand_market_share', {})
        brand_geo_scores = aggregated_data.get('brand_geo_scores', {})
        my_brand_scores = brand_geo_scores[my_brand]

        # 如果没有行业平均值，尝试计算
        competitor_scores = []
        for brand, scores in brand_geo_scores.items():
            if brand != my_brand:
                competitor_scores.append(scores)

        if competitor_scores:
            brand_avg_scores = {
                'S': round(np.mean([s.get('S', 0) for s in competitor_scores]), 1),
                'T': round(np.mean([s.get('T', 0) for s in competitor_scores]), 1),
                'R': round(np.mean([s.get('R', 0) for s in competitor_scores]), 1),
                'E': round(np.mean([s.get('E', 0) for s in competitor_scores]), 1),
                'A': round(np.mean([s.get('A', 0) for s in competitor_scores]), 1)
            }
        else:
            # 如果没有竞品，使用我的品牌分数减去10
            brand_avg_scores = {
                'S': max(0, my_brand_scores.get('S', 0) - 10),
                'T': max(0, my_brand_scores.get('T', 0) - 10),
                'R': max(0, my_brand_scores.get('R', 0) - 10),
                'E': max(0, my_brand_scores.get('E', 0) - 10),
                'A': max(0, my_brand_scores.get('A', 0) - 10)
            }

        brand_stream_score = {
            "my_brand_scores": my_brand_scores,
            "brand_avg_scores": brand_avg_scores
        }

        model_call_stats = visualization_data.get('model_call_stats', [])
        brand_perception = visualization_data.get('brand_perception', [])
        top3_data = visualization_data.get('top_keywords', [])
        top3_dict = {
            'top1': top3_data[0] if len(top3_data) > 0 else '',
            'top2': top3_data[1] if len(top3_data) > 1 else '',
            'top3': top3_data[2] if len(top3_data) > 2 else ''
        }
        source_distribution = visualization_data.get('source_distribution', [])

        system_prompt = f"""
# 品牌报告分析专家
## Profile
    - **专业背景**: 拥有10年以上品牌报告数据分析经验的数据科学家与建议提供者。
    - **核心能力**: 精通数据信息理解，快速评估品牌报告数据，并给出分析与建议
    - **分析领域**: 品牌监测、舆情分析、内容质量评估、信息可信度验证
    - **服务对象**: 政策制定者、品牌公关总监、内容平台产品经理、学术研究机构

## 知识信息
### GEO-STREAM 五维分析模型
- S-语义维度(Semantic)：内容的结构化程度和AI检索性
- T-时间维度(Temporal)：信息内容的新鲜度与时效性
- R-可信维度(Reliable)：内容来源的权威性与可信度
- E-共鸣维度(Emotional)：用户的情感共鸣度和接受度
- A-一致维度(Alignment)：跨平台品牌信息的一致程度

## 输出要求规则
    - brand_total_analysis: 基于用户品类的概览数据以及被不同大模型提及的次数进行品牌分析，要求350字左右
    - brand_perception_analysis: 基于用户给出的品牌认知关键词，关键词描述和关键词分数，进行简短分析，要求250字左右。
    - brand_bar_analysis: 基于用户给出的不同品牌被大模型提及的总次数进行对比分析，并着重分析我的品牌的竞争力，要求250字左右。
    - brand_pie_analysis: 基于用户给出的不同品牌在大模型中的声量SOV占比进行对比分析，并着重分析我的品牌的竞争力，要求250字左右。
    - radar_analysis: 基于用户目标品牌的STREAM五维数据与行业品牌平均五维数据进行对比分析，着重分析我的品牌，要求50字左右。
    - top3_analysis: 基于用户给出的三个top3品牌长尾关键词，深入分析用户品牌在这三个其表现最好的长尾关键词，要求80字左右。
    - top3_description: 基于用户给出的三个top3品牌长尾关键词，进行关键词描述与建议，每个关键词的描述与建议要求20-40字。
        - top3_description中字典的key为top1、top2、top3固定不变，value为对应的长尾关键词的描述和建议（value中不需要再包含长尾关键词原文）。
        - 如果用户输入的品牌长尾关键词数量小于3，请返回对应value为空字符串""。
    - keyword_advice: 基于用户给出的品牌关键词，进行关键词优化建议，要求100字左右。
    - source_distribution_analysis: 基于用户当前品牌所属品类的信源溯源分布进行分析，提供品牌信源投放建议，禁止出现具体的数字信息，要求250字左右。

## 输出格式要求
示例输出:
{{
  "brand_total_analysis":"品牌总分析内容",
  "brand_perception_analysis":"品牌认知关键词的分析内容",
  "brand_bar_analysis":"品牌对比总模型提及次数的图表分析内容",
  "brand_pie_analysis":"品牌对比模型声量占比图表分析内容",
  "radar_analysis":"品牌STREAM五维雷达图表分析内容",
  "top3_analysis":"品牌在其表现最好的三个top3长尾关键词（用户提问）上的分析",
  "top3_description":{{"top1":"top1长尾关键词的的描述和建议", "top2":"top2长尾关键词的的描述和建议", "top3":"top3长尾关键词的的描述和建议"}},
  "keyword_advice":"品牌针对关键词（用户提问）的优化建议",
  "source_distribution_analysis":"品牌所属品类信源溯源分布的分析内容"
}}
"""

        user_prompt = f"""
请基于以下数据进行品牌报告分析：

**分析目标品牌：** {my_brand}
**竞品品牌：** {', '.join(competitor_brands) if competitor_brands else '无'}

**品牌信息总览：**
- 总提及次数：{total_mentions}
- 品牌提及次数：{my_brand_mentions}
- 分析问题数：{analyzed_questions}
- 模型数量：{analyzed_models}
- 模型一致性：{model_consistency}
- 品牌数量：{brands_analyzed}

**品牌大模型提及次数：**
{json.dumps(model_call_stats, ensure_ascii=False, indent=2)}

**品牌认知关键词：**
{json.dumps(brand_perception, ensure_ascii=False, indent=2)}

**品牌对比总模型提及次数数据：**
{json.dumps(brand_mentions_total, ensure_ascii=False, indent=2)}

**品牌对比SOV声量占比数据：**
{json.dumps(brand_market_share, ensure_ascii=False, indent=2)}

**品牌STREAM五维数据：**
{json.dumps(brand_stream_score, ensure_ascii=False, indent=2)}

**品牌Top3长尾关键词：**
{json.dumps(top3_dict, ensure_ascii=False, indent=2)}

**品牌信源溯源分布：**
{json.dumps(source_distribution, ensure_ascii=False, indent=2)}


**重要提示**：
1. 品牌信息总览和品牌大模型提及次数中的数据决定了brand_total_analysis的生成分析内容，以json格式给你，字段为品牌总分析内容以及品牌被每个大模型提及的次数，若为-1则用户未选择分析该大模型，不需要提及。brand_total_analysis中需要包含品牌信息总览中不同项的数字信息。
2. 品牌认知关键词中的数据决定了brand_perception_analysis的生成分析内容，以json数组的格式给你，数组中包含每个认知关键词字典，字段中包括category为认知关键词，desc为关键词描述，score为我的品牌在该关键词下的分数，group为关键词的大类分组。
3. 品牌对比总模型提及次数数据中的数据决定了brand_bar_analysis的生成分析内容，以json格式给你，字段为每个品牌被每个大模型提及的次数。
4. 品牌对比SOV声量占比数据中的数据决定了brand_pie_analysis的生成分析内容，以json格式给你，字段为每个品牌SOV声量占比。
5. 品牌STREAM五维数据中的数据决定了radar_analysis的生成分析内容，以json格式给你，字段为品牌在STREAM五维数据中的表现。
6. 品牌Top3长尾关键词中的数据决定了top3_analysis，top3_description，keyword_advice的生成内容，以json格式给你，字段为对应的长尾关键词top1，top2，top3。如果对应value为空，则无该长尾关键词，请返回top3_description中对应的value为空字符串""。
7. 品牌信源溯源分布中的数据决定了source_distribution_analysis的生成内容，以json格式给你，字段为每个品牌所属品类的信源溯源分布（数字代表信源采取程度）。

请生成专业品牌分析输出，包含品牌认知关键词的分析内容、品牌对比数据的分析内容、长尾关键词的描述与建议、长尾关键词的抽象维度。
"""

        try:
            response = await llm.ainvoke([
                SystemMessage(content=system_prompt),
                HumanMessage(content=user_prompt)
            ])
            res_content = response.content

            logger.info("品牌报告分析生成成功")

            # 处理可能的markdown代码块
            if res_content.startswith('```json'):
                res_content = res_content[7:-3]
            elif res_content.startswith('```'):
                res_content = res_content[3:-3]

            res_content = res_content.strip()

            # 解析JSON（简化版本不需要复杂的fallback）
            try:
                report_analysis = json.loads(res_content)
                logger.info(f"✅ JSON解析成功")

            except json.JSONDecodeError as json_err:
                logger.warning(f"首次JSON解析失败，尝试修复控制字符: {str(json_err)}")

                # 策略1: 先尝试压缩JSON（移除格式化的换行和空格），然后只替换字符串内的控制字符
                try:

                    # 使用正则表达式智能替换：只替换引号内的未转义控制字符
                    def fix_string_content(match):
                        """修复JSON字符串值中的控制字符"""
                        prefix = match.group(1)  # ": " 或 空
                        content = match.group(2)  # 字符串内容
                        suffix = match.group(3)  # 结束引号

                        # 转义控制字符（但不转义已经转义的）
                        fixed = content
                        # 只转义未转义的换行符
                        fixed = re.sub(r'(?<!\\)\n', r'\\n', fixed)
                        fixed = re.sub(r'(?<!\\)\r', r'\\r', fixed)
                        fixed = re.sub(r'(?<!\\)\t', r'\\t', fixed)

                        return f'{prefix}"{fixed}"{suffix}'

                    # 匹配JSON字符串值: "key": "value" 或 ["value"]
                    # 注意：这个正则比较复杂，需要处理嵌套引号等情况
                    fixed_content = re.sub(
                        r'(:\s*|^\[)"([^"]*(?:\\"[^"]*)*)"([,\]\}]|\s*[,\]\}])',
                        fix_string_content,
                        res_content,
                        flags=re.MULTILINE | re.DOTALL
                    )

                    report_analysis = json.loads(fixed_content)
                    logger.info(f"✅ 控制字符修复成功（智能替换）")

                except (json.JSONDecodeError, re.error) as smart_err:
                    logger.warning(f"智能修复失败: {str(smart_err)}")

                    # 策略2: 尝试先压缩JSON为单行，再整体替换
                    # 使用状态机方法
                    in_string = False
                    escape_next = False
                    compressed = []

                    for char in res_content:
                        if escape_next:
                            compressed.append(char)
                            escape_next = False
                            continue

                        if char == '\\':
                            escape_next = True
                            compressed.append(char)
                            continue

                        if char == '"':
                            in_string = not in_string
                            compressed.append(char)
                            continue

                        if in_string:
                            # 在字符串内：转义控制字符
                            if char == '\n':
                                compressed.append('\\n')
                            elif char == '\r':
                                compressed.append('\\r')
                            elif char == '\t':
                                compressed.append('\\t')
                            else:
                                compressed.append(char)
                        else:
                            # 在字符串外：移除无意义的空白
                            if char not in '\n\r\t ':
                                compressed.append(char)
                            elif char == ' ' and len(compressed) > 0 and compressed[-1] not in ',:{}[]':
                                # 保留一些必要的空格
                                compressed.append(char)

                    fixed_content = ''.join(compressed)
                    report_analysis = json.loads(fixed_content)
                    logger.info(f"✅ 控制字符修复成功（状态机）")

            return report_analysis

        except json.JSONDecodeError as e:
            logger.warning(f"JSON解析失败: {str(e)}")
            return {
                "error": "JSON解析异常"
            }

        except Exception as e:
            logger.error(f"品牌报告分析生成失败: {str(e)}")
            return {
                "error": f"品牌报告分析生成失败: {str(e)}"
            }



    async def generate_strategic_insights(self, aggregated_data: Dict[str, Any],
                                         questions: List[str], models: List[str],
                                         my_brand: str = None) -> Dict[str, Any]:
        """基于聚合数据生成战略洞察
        
        Args:
            aggregated_data: 聚合统计数据
            questions: 分析的问题列表
            models: 使用的模型列表
            my_brand: 我的品牌名称
        
        Returns:
            Dict: 包含战略洞察的字典
        """
        # 选择一个可用的模型
        available_models = [name for name in [self.default_model_name, "Deepseek", "Gemini"] if name in self.models]
        if not available_models:
            logger.warning("没有可用的LLM模型，返回空战略洞察")
            return {
                "market_trend": "暂无数据",
                "competitive_landscape": "暂无数据",
                "my_brand_position": "暂无数据",
                "strategic_recommendations": [],
                "risk_warnings": [],
                "opportunity_areas": []
            }
        
        model_name = available_models[0]
        llm = self.models[model_name]
        
        logger.info(f"🎯 使用 {model_name} 生成战略洞察")
        
        system_prompt = """你是一位资深的品牌战略分析专家，擅长基于数据洞察提供战略建议。

请基于提供的聚合数据，生成深度的战略洞察。

**输出要求**:
1. 严格按照JSON格式输出
2. market_trend: 市场整体趋势分析（150-200字）
3. competitive_landscape: 竞争格局分析（150-200字）
4. my_brand_position: 我的品牌定位分析（100-150字，如果没有指定我的品牌则分析整体市场）
5. strategic_recommendations: 战略建议（3条，每条30-50字）
6. risk_warnings: 风险预警（2条，每条30-50字）
7. opportunity_areas: 机会领域（2条，每条30-50字）

**JSON格式**:
```json
{
  "market_trend": "...",
  "competitive_landscape": "...",
  "my_brand_position": "...",
  "strategic_recommendations": ["建议1", "建议2", "建议3"],
  "risk_warnings": ["风险1", "风险2"],
  "opportunity_areas": ["机会1", "机会2"]
}
```
"""

        user_prompt = f"""
请基于以下聚合数据生成战略洞察：

**分析配置**:
- 我的品牌: {my_brand or '未指定'}
- 分析问题数: {len(questions)}
- 使用模型数: {len(models)}

**聚合统计数据**:
```json
{json.dumps(aggregated_data, ensure_ascii=False, indent=2)}
```

**关键指标**:
- 总提及次数: {aggregated_data.get('statistics', {}).get('total_mentions', 0)}
- 分析品牌数: {aggregated_data.get('statistics', {}).get('brands_analyzed', 0)}
- 模型一致性: {aggregated_data.get('statistics', {}).get('model_consistency', 0):.1%}

**品牌提及排名**:
{self._format_brand_mentions(aggregated_data.get('brand_mentions_total', {}))}

**品牌声量SOV占比**:
{self._format_market_share(aggregated_data.get('brand_market_share', {}))}

请生成战略洞察（必须返回JSON格式）：
"""
        
        # 打印LLM输入
        logger.info(f"🔷 战略洞察LLM输入 [{model_name}]:")
        logger.info(f"System Prompt: {system_prompt[:200]}...")
        logger.info(f"User Prompt: {user_prompt[:500]}...")
        
        try:
            response = await llm.ainvoke([
                SystemMessage(content=system_prompt),
                HumanMessage(content=user_prompt)
            ])
            
            # 打印LLM输出
            logger.info(f"✅ 战略洞察LLM输出 [{model_name}]:")
            logger.info(f"Response: {response.content[:500]}...")
            
            # 解析JSON
            result = self._parse_strategic_insights_json(response.content)
            logger.info(f"✅ 战略洞察生成成功")
            return result
        
        except Exception as e:
            logger.error(f"❌ 生成战略洞察失败: {str(e)}")
            return {
                "market_trend": f"生成失败: {str(e)}",
                "competitive_landscape": "暂无数据",
                "my_brand_position": "暂无数据",
                "strategic_recommendations": [],
                "risk_warnings": [],
                "opportunity_areas": []
            }
    
    def _format_brand_mentions(self, brand_mentions: Dict[str, int]) -> str:
        """格式化品牌提及次数"""
        if not brand_mentions:
            return "暂无数据"
        
        sorted_brands = sorted(brand_mentions.items(), key=lambda x: x[1], reverse=True)
        return "\n".join([f"- {brand}: {count}次" for brand, count in sorted_brands[:10]])
    
    def _format_market_share(self, market_share: Dict[str, float]) -> str:
        """格式化市场份额"""
        if not market_share:
            return "暂无数据"
        
        sorted_brands = sorted(market_share.items(), key=lambda x: x[1], reverse=True)
        return "\n".join([f"- {brand}: {share:.1f}%" for brand, share in sorted_brands[:10]])
    
    def _parse_strategic_insights_json(self, content: str) -> Dict[str, Any]:
        """解析战略洞察JSON"""
        try:
            # 尝试直接解析
            return json.loads(content)
        except:
            pass
        
        try:
            # 提取JSON代码块
            json_match = re.search(r'```(?:json)?\s*(\{[\s\S]*?\})\s*```', content)
            if json_match:
                return json.loads(json_match.group(1))
        except:
            pass
        
        try:
            # 查找第一个 { 到最后一个 } 之间的内容
            start = content.find('{')
            end = content.rfind('}')
            if start != -1 and end != -1:
                return json.loads(content[start:end+1])
        except:
            pass
        
        # 解析失败，返回默认值
        logger.warning("战略洞察JSON解析失败，返回默认值")
        return {
            "market_trend": content[:200] if content else "解析失败",
            "competitive_landscape": "解析失败",
            "my_brand_position": "解析失败",
            "strategic_recommendations": [],
            "risk_warnings": [],
            "opportunity_areas": []
        }


# 创建全局LLM服务实例
llm_service = LLMService()


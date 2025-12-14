"""
文章生成智能体 API
集成 articlesAgent 功能到 Flask 后端
"""
from flask import Blueprint, request, jsonify, send_file, Response, current_app
import os
import json
import asyncio
from typing import Optional, List
import uuid
import urllib.parse

# 导入文章生成智能体
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from article_agent.core.agent import ArticleAgent
from article_agent.knowledge_base.manager import kb_manager
from article_agent.file_handlers.converter import convert_file
from article_agent.file_handlers.reader import read_knowledge_base_files
from article_agent.file_handlers.image_manager import image_manager
# history_manager 已移除，现在使用数据库存储
from article_agent.utils.llm import get_llm
from article_agent.prompts.manager import prompt_manager
from article_agent.core.config import Config
from logger import logger

articles_bp = Blueprint('articles', __name__)

# 全局智能体实例
agent_instance: Optional[ArticleAgent] = None


def get_agent() -> ArticleAgent:
    """获取智能体实例（单例模式）"""
    global agent_instance
    if agent_instance is None:
        agent_instance = ArticleAgent()
    return agent_instance


@articles_bp.route('/health', methods=['GET'])
def health_check():
    """健康检查接口"""
    return jsonify({'status': 'ok', 'message': '文章智能体服务正常运行'})


@articles_bp.route('/generate', methods=['POST'])
def generate_article():
    """
    生成文章接口（兼容旧版本，返回最终结果）
    """
    import time
    start_time = time.time()
    logger.info("[API] [生成文章] 收到生成请求")
    
    try:
        data = request.get_json()
        if not data:
            return jsonify({'success': False, 'error': '请求数据为空'}), 400
        
        topic = data.get('topic', '').strip()
        # 主题不再必选，如果没有主题，将从知识库生成
        
        keywords = data.get('keywords', '').strip()
        brand_name = data.get('brand_name')
        article_requirements = data.get('article_requirements')
        author_name = data.get('author_name')
        knowledge_bases = data.get('knowledge_bases')
        images = data.get('images')
        deep_thinking = data.get('deep_thinking', False)
        ranking_mode = data.get('ranking_mode', False)
        competitor_names = data.get('competitor_names', [])  # 竞品名称列表（榜单模式使用）
        
        # 处理竞品名称：如果是字符串，转换为列表（支持中英文逗号）
        if isinstance(competitor_names, str):
            # 支持中英文逗号分隔：先替换中文逗号为英文逗号，然后分割
            competitor_names = competitor_names.replace('，', ',').replace('、', ',')
            competitor_names = [name.strip() for name in competitor_names.split(',') if name.strip()]
        elif competitor_names is None:
            competitor_names = []
        
        # 正常模式下清空竞品名称，确保不会影响新闻稿
        if not ranking_mode:
            competitor_names = []
        
        logger.info(f"[API] [生成文章] 主题: {topic}")
        logger.info(f"[API] [生成文章] 关键词: {keywords or '(无)'}")
        logger.info(f"[API] [生成文章] 知识库文件: {knowledge_bases or '(无)'}")
        logger.info(f"[API] [生成文章] 图片数量: {len(images) if images else 0}")
        logger.info(f"[API] [生成文章] 竞品名称: {competitor_names or '(无)'} (榜单模式: {ranking_mode})")
        
        # 获取当前用户ID（用于知识库权限验证）
        current_user_id = None
        try:
            from models import db, User
            import jwt
            from config import Config
            token = request.headers.get('Authorization')
            if token and token.startswith('Bearer '):
                token = token[7:]
                token_data = jwt.decode(token, Config.JWT_SECRET_KEY, algorithms=['HS256'])
                user_id_from_token = token_data.get('user_id')
                if user_id_from_token:
                    user = User.query.get(user_id_from_token)
                    if user:
                        current_user_id = user.id
                        logger.info(f"[API] 单篇生成获取用户ID: {current_user_id} (用户名: {user.username})")
        except Exception as e:
            logger.warning(f"[API] 单篇生成获取用户ID失败: {str(e)}")
            pass
        
        # 为每个请求生成唯一的 thread_id
        thread_id = str(uuid.uuid4())
        logger.info(f"[API] [生成文章] 使用 thread_id: {thread_id}")
        
        agent = get_agent()
        
        # 使用 asyncio 运行异步函数
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        try:
            result = loop.run_until_complete(
                agent.generate(
                    topic=topic,
                    keywords=keywords if keywords else "",
                    brand_name=brand_name.strip() if brand_name else None,
                    article_requirements=article_requirements.strip() if article_requirements else None,
                    author_name=author_name.strip() if author_name else None,
                    knowledge_bases=knowledge_bases if knowledge_bases else None,
                    images=images if images else None,
                    thread_id=thread_id,
                    deep_thinking=deep_thinking,
                    ranking_mode=ranking_mode,
                    user_id=current_user_id,
                    competitor_names=competitor_names if (ranking_mode and competitor_names) else None
                )
            )
        finally:
            loop.close()
        
        logger.info("[API] [生成文章] agent.generate() 执行完成")
        
        # 检查是否有最终文章
        has_final_article = result.get("final_article") and len(result.get("final_article", "").strip()) > 0
        
        if result.get("error") and not has_final_article:
            logger.error(f"[API] [生成文章] 生成失败: {result.get('error')}")
            return jsonify({
                'success': False,
                'error': result["error"],
                'current_stage': result.get("current_stage")
            }), 500
        
        # 保存历史记录和数据库
        if has_final_article:
            article_length = len(result.get("final_article", ""))
            logger.info(f"[API] [生成文章] 开始保存历史记录")
            
            images_list = result.get("images", [])
            if images_list:
                logger.info(f"[API] [生成文章] 保存图片信息: {len(images_list)} 张图片")
            
            # 保存到 MySQL 数据库
            try:
                from models import db, Article
                
                article = Article(
                    user_id=current_user_id,
                    topic=result.get("topic", ""),
                    keywords=result.get("keywords", ""),
                    brand_name=result.get("brand_name"),
                    outline=result.get("outline"),
                    article_content=result.get("article_content"),
                    final_article=result.get("final_article", ""),
                    knowledge_bases=json.dumps(result.get("knowledge_bases", [])) if result.get("knowledge_bases") else None,
                    images=json.dumps(images_list) if images_list else None,
                    deep_thinking=deep_thinking,
                    ranking_mode=ranking_mode
                )
                article.update_length()
                article.update_keyword_count()
                db.session.add(article)
                db.session.commit()
                logger.info(f"[API] ✅ 文章已保存到数据库，ID: {article.id}, user_id: {current_user_id}, topic: {article.topic}")
            except Exception as db_error:
                logger.error(f"[API] ❌ 保存到数据库失败: {str(db_error)}")
                import traceback
                logger.error(traceback.format_exc())
        
        total_time = time.time() - start_time
        logger.info(f"[API] [生成文章] 请求处理完成，总耗时: {total_time:.2f} 秒")
        
        final_article = result.get("final_article", "").strip()
        if not final_article:
            return jsonify({
                'success': False,
                'error': '文章生成失败：最终文章内容为空',
                'current_stage': result.get("current_stage")
            }), 500
        
        return jsonify({
            'success': True,
            'data': {
                'topic': result.get("topic"),
                'outline': result.get("outline"),
                'article_content': result.get("article_content"),
                'final_article': final_article,
            },
            'current_stage': result.get("current_stage")
        })
        
    except Exception as e:
        total_time = time.time() - start_time
        logger.error(f"[API] [生成文章] 异常捕获，耗时: {total_time:.2f} 秒")
        logger.error(f"[API] [生成文章] 异常信息: {str(e)}")
        import traceback
        logger.error(f"[API] [生成文章] 异常堆栈:\n{traceback.format_exc()}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@articles_bp.route('/generate-stream', methods=['POST'])
def generate_article_stream():
    """
    生成文章接口（流式版本，使用Server-Sent Events推送实时进度）
    """
    # 在进入异步函数之前先获取请求数据，避免 request context 错误
    request_data = request.get_json()
    if not request_data:
        return Response(
            f"data: {json.dumps({'type': 'error', 'error': '请求数据为空'})}\n\n",
            mimetype='text/event-stream'
        ), 400
    
    # 获取用户ID（在同步上下文中）- 从JWT token中获取，然后验证是否存在于数据库中
    current_user_id = None
    try:
        from models import db, User
        import jwt
        from config import Config
        token = request.headers.get('Authorization')
        if token and token.startswith('Bearer '):
            token = token[7:]
            token_data = jwt.decode(token, Config.JWT_SECRET_KEY, algorithms=['HS256'])
            user_id_from_token = token_data.get('user_id')
            # 验证用户是否存在于数据库中（确保是geo_users表中的id）
            if user_id_from_token:
                user = User.query.get(user_id_from_token)
                if user:
                    current_user_id = user.id  # 使用数据库中的用户ID
                    logger.info(f"[API] 获取用户ID: {current_user_id} (用户名: {user.username})")
                else:
                    logger.warning(f"[API] Token中的user_id {user_id_from_token} 在数据库中不存在")
    except Exception as e:
        logger.warning(f"[API] 获取用户ID失败: {str(e)}")
        pass
    
    async def async_event_generator():
        try:
            # 使用外部传入的数据，而不是在异步函数中访问 request
            data = request_data
            if not data:
                yield f"data: {json.dumps({'type': 'error', 'error': '请求数据为空'})}\n\n"
                return
            
            topic = data.get('topic', '').strip()
            knowledge_bases = data.get('knowledge_bases')
            
            # 如果有知识库，优先从知识库自动生成主题（覆盖用户输入的主题）
            if knowledge_bases and len(knowledge_bases) > 0:
                try:
                    # 在异步函数中直接使用 await，不要创建新的事件循环
                    kb_content = await read_knowledge_base_files(
                        knowledge_bases,
                        kb_manager,
                        user_id=current_user_id,
                        max_files_for_full_read=3,
                        max_length_per_file_when_many=3000
                    )
                    
                    if kb_content:
                        # 从知识库自动生成主题（覆盖用户输入的主题）
                        topic_prompt = prompt_manager.get_topic_prompt(
                            kb_content=kb_content,
                            variant_index=0
                        )
                        default_provider = Config.DEFAULT_PROVIDER or "doubao"
                        llm = get_llm(default_provider)
                        response = await llm.ainvoke(topic_prompt)
                        result_text = response.content if hasattr(response, 'content') else str(response)
                        
                        # 解析主题
                        import re
                        json_match = re.search(r'\{[^{}]*"topic"[^{}]*\}', result_text, re.DOTALL)
                        if json_match:
                            topic_data = json.loads(json_match.group())
                            topic = topic_data.get("topic", "")
                            if not data.get('keywords'):
                                keywords = topic_data.get("keywords", "")
                                if keywords:
                                    data['keywords'] = keywords
                        else:
                            topic_match = re.search(r'主题[：:]\s*([^\n]+)', result_text)
                            if topic_match:
                                topic = topic_match.group(1).strip()
                        
                        logger.info(f"[API] 从知识库自动生成主题: {topic}")
                except Exception as e:
                    logger.warning(f"从知识库生成主题失败: {str(e)}")
                    # 如果生成失败，使用用户提供的主题（如果有）
            
            # 如果仍然没有主题，返回错误
            if not topic:
                yield f"data: {json.dumps({'type': 'error', 'error': '主题不能为空，请提供主题或选择知识库文件'})}\n\n"
                return
            
            keywords = data.get('keywords', '').strip()
            brand_name = data.get('brand_name')
            article_requirements = data.get('article_requirements')
            author_name = data.get('author_name')
            knowledge_bases = data.get('knowledge_bases')
            images = data.get('images')
            deep_thinking = data.get('deep_thinking', False)
            ranking_mode = data.get('ranking_mode', False)
            competitor_names = data.get('competitor_names', [])  # 竞品名称列表（榜单模式使用）
            
            # 处理竞品名称：如果是字符串，转换为列表（支持中英文逗号）
            if isinstance(competitor_names, str):
                # 支持中英文逗号分隔：先替换中文逗号为英文逗号，然后分割
                competitor_names = competitor_names.replace('，', ',').replace('、', ',')
                competitor_names = [name.strip() for name in competitor_names.split(',') if name.strip()]
            elif competitor_names is None:
                competitor_names = []
            
            # 正常模式下清空竞品名称，确保不会影响新闻稿
            if not ranking_mode:
                competitor_names = []
            
            agent = get_agent()
            
            # 准备生成参数
            initial_state = {
                "topic": topic,
                "keywords": keywords if keywords else "",
                "brand_name": brand_name.strip() if brand_name else None,
                "article_requirements": article_requirements.strip() if article_requirements else None,
                "author_name": author_name.strip() if author_name else None,
                "knowledge_bases": knowledge_bases if knowledge_bases else None,
                "user_id": current_user_id,  # 用户ID，用于知识库权限验证
                "images": images if images else None,
                "model_providers": ["qwen", "doubao", "deepseek", "claude"],
                "deep_thinking": deep_thinking,
                "ranking_mode": ranking_mode,
                "competitor_names": competitor_names if (ranking_mode and competitor_names) else None,
                "outline": None,
                "article_content": None,
                "final_article": None,
                "current_stage": "start",
                "error": None,
                "messages": []
            }
            
            thread_id = str(uuid.uuid4())
            config = {"configurable": {"thread_id": thread_id}}
            
            # 阶段映射
            stage_progress_map = {
                "start": 0,
                "outline": 10,
                "outline_completed": 20,
                "write": 30,
                "write_completed": 60,
                "edit": 70,
                "edit_completed": 85,
                "summary": 90,
                "completed": 100
            }
            
            final_result = None
            last_state = None
            
            # 发送开始事件
            yield f"data: {json.dumps({'type': 'start', 'stage': 'start', 'progress': 0, 'message': '正在初始化...'})}\n\n"
            
            try:
                async for state in agent.app.astream(initial_state, config):
                    last_state = state
                    
                    for node_name, node_state in state.items():
                        if isinstance(node_state, dict):
                            current_stage = node_state.get("current_stage", "unknown")
                            
                            if node_state.get("error"):
                                error_msg = node_state.get("error")
                                logger.error(f"[API] ❌ 节点 {node_name} 出错: {error_msg}")
                                yield f"data: {json.dumps({'type': 'error', 'error': error_msg})}\n\n"
                                return
                            
                            if current_stage != "unknown":
                                progress = stage_progress_map.get(current_stage, 0)
                                
                                messages = {
                                    "outline": "📝 正在分析知识库内容，生成文章大纲...",
                                    "outline_completed": "✓ 大纲生成完成！正在准备撰写文章内容...",
                                    "write": "✍️ 正在撰写文章正文，整合知识库信息...",
                                    "write_completed": "✓ 文章正文撰写完成！正在优化和编辑...",
                                    "edit": "✨ 正在优化文章结构，润色语言表达...",
                                    "edit_completed": "✓ 编辑优化完成！正在检查文章质量...",
                                    "summary": "📊 文章较长，正在生成摘要概括...",
                                    "completed": "🎉 文章生成完成！所有步骤已完成"
                                }
                                
                                message = messages.get(current_stage, f"处理中: {current_stage}")
                                
                                try:
                                    yield f"data: {json.dumps({'type': 'progress', 'stage': current_stage, 'progress': progress, 'message': message, 'node': node_name})}\n\n"
                                except Exception as e:
                                    logger.error(f"[API] 前端连接已断开，无法发送进度: {str(e)}")
                                
                                if current_stage == "completed":
                                    merged_state = initial_state.copy()
                                    for n_name, n_output in state.items():
                                        if isinstance(n_output, dict):
                                            merged_state.update(n_output)
                                    final_result = merged_state
            except Exception as stream_error:
                logger.error(f"[API] [生成文章-流式] ⚠️ 流式传输出错: {str(stream_error)}")
            
            # 如果工作流正常结束但没有到达completed阶段
            if not final_result and last_state:
                merged_state = initial_state.copy()
                for node_name, node_output in last_state.items():
                    if isinstance(node_output, dict):
                        merged_state.update(node_output)
                
                if merged_state.get("final_article"):
                    final_result = merged_state
                elif merged_state.get("article_content"):
                    merged_state["final_article"] = merged_state.get("article_content", "")
                    final_result = merged_state
            
            # 保存到数据库
            if final_result and final_result.get("final_article"):
                try:
                    images_list = final_result.get("images", [])
                    
                    # 保存到 MySQL 数据库（需要在应用上下文中）
                    from models import db, Article, User
                    
                    # 使用应用上下文保存数据库
                    with current_app.app_context():
                        # 使用外部传入的 current_user_id（已在同步上下文中获取）
                        article = Article(
                            user_id=current_user_id,
                            topic=final_result.get("topic", ""),
                            keywords=final_result.get("keywords", ""),
                            brand_name=final_result.get("brand_name"),
                            outline=final_result.get("outline"),
                            article_content=final_result.get("article_content"),
                            final_article=final_result.get("final_article", ""),
                            knowledge_bases=json.dumps(final_result.get("knowledge_bases", [])) if final_result.get("knowledge_bases") else None,
                            images=json.dumps(images_list) if images_list else None,
                            deep_thinking=deep_thinking,
                            ranking_mode=ranking_mode
                        )
                        article.update_length()
                        article.update_keyword_count()
                        db.session.add(article)
                        db.session.commit()
                        # 保存文章ID到final_result中，以便在complete事件中返回
                        final_result['article_id'] = article.id
                        logger.info(f"[API] ✅ 文章已保存到数据库，ID: {article.id}, user_id: {current_user_id}, topic: {article.topic}")
                except Exception as save_error:
                    logger.error(f"[API] ❌ 保存失败: {str(save_error)}")
                    import traceback
                    logger.error(traceback.format_exc())
            
            # 发送完成事件
            if final_result:
                try:
                    complete_data = {
                        'id': final_result.get('article_id'),  # 数据库ID
                        'topic': final_result.get('topic'),
                        'outline': final_result.get('outline'),
                        'article_content': final_result.get('article_content'),
                        'final_article': final_result.get('final_article')
                    }
                    yield f"data: {json.dumps({'type': 'complete', 'data': complete_data, 'stage': 'completed'})}\n\n"
                except Exception as e:
                    logger.error(f"[API] 前端连接已断开，无法发送完成消息: {str(e)}")
            else:
                try:
                    yield f"data: {json.dumps({'type': 'error', 'error': '生成失败，未返回结果'})}\n\n"
                except Exception as e:
                    logger.error(f"[API] 前端连接已断开，无法发送错误消息: {str(e)}")
                    
        except Exception as e:
            error_msg = str(e)
            logger.error(f"[API] ❌ 文章生成任务出错: {error_msg}")
            try:
                yield f"data: {json.dumps({'type': 'error', 'error': error_msg})}\n\n"
            except:
                logger.error(f"[API] 前端连接已断开，无法发送错误消息")
    
    def event_generator():
        """同步包装器，将异步生成器转换为同步生成器"""
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            async_gen = async_event_generator()
            while True:
                try:
                    item = loop.run_until_complete(async_gen.__anext__())
                    yield item
                except StopAsyncIteration:
                    break
        finally:
            loop.close()
    
    return Response(
        event_generator(),
        mimetype='text/event-stream',
        headers={
            'Cache-Control': 'no-cache',
            'Connection': 'keep-alive',
            'X-Accel-Buffering': 'no'
        }
    )


# 知识库管理API
@articles_bp.route('/knowledge-bases/groups', methods=['GET'])
def list_knowledge_base_groups():
    """获取当前用户的知识库组列表（需要登录）"""
    try:
        from api.auth import token_required
        from models import User
        import jwt
        from config import Config
        
        # 获取当前用户ID
        current_user_id = None
        token = request.headers.get('Authorization')
        if token:
            try:
                if token.startswith('Bearer '):
                    token = token[7:]
                token_data = jwt.decode(token, Config.JWT_SECRET_KEY, algorithms=['HS256'])
                user_id_from_token = token_data.get('user_id')
                if user_id_from_token:
                    user = User.query.get(user_id_from_token)
                    if user and user.is_active:
                        current_user_id = user.id
            except:
                pass  # Token无效，继续执行
        
        if not current_user_id:
            return jsonify({
                "success": False,
                "error": "需要登录才能查看知识库"
            }), 401
        
        # 只返回当前用户的知识库组
        groups = kb_manager.list_groups(user_id=current_user_id)
        return jsonify({
            "success": True,
            "data": groups
        })
    except Exception as e:
        logger.error(f"获取知识库组列表失败: {str(e)}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@articles_bp.route('/knowledge-bases/groups/<group_id>', methods=['GET'])
def get_knowledge_base_group(group_id: str):
    """获取知识库组详情（需要登录，只能查看自己的组）"""
    try:
        from models import User
        import jwt
        from config import Config
        
        # 获取当前用户ID
        current_user_id = None
        token = request.headers.get('Authorization')
        if token:
            try:
                if token.startswith('Bearer '):
                    token = token[7:]
                token_data = jwt.decode(token, Config.JWT_SECRET_KEY, algorithms=['HS256'])
                user_id_from_token = token_data.get('user_id')
                if user_id_from_token:
                    user = User.query.get(user_id_from_token)
                    if user and user.is_active:
                        current_user_id = user.id
            except:
                pass
        
        if not current_user_id:
            return jsonify({
                "success": False,
                "error": "需要登录才能查看知识库"
            }), 401
        
        group_info = kb_manager.get_group(group_id, user_id=current_user_id)
        if not group_info:
            return jsonify({
                "success": False,
                "error": "知识库组不存在或无权限访问"
            }), 404
        
        files = kb_manager.list_files(group_id, user_id=current_user_id)
        group_info["files"] = files
        
        return jsonify({
            "success": True,
            "data": group_info
        })
    except Exception as e:
        logger.error(f"获取知识库组详情失败: {str(e)}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@articles_bp.route('/knowledge-bases/groups', methods=['POST'])
def create_knowledge_base_group():
    """创建知识库组（需要登录）"""
    try:
        from models import User
        import jwt
        from config import Config
        
        # 获取当前用户ID
        current_user_id = None
        token = request.headers.get('Authorization')
        if token:
            try:
                if token.startswith('Bearer '):
                    token = token[7:]
                token_data = jwt.decode(token, Config.JWT_SECRET_KEY, algorithms=['HS256'])
                user_id_from_token = token_data.get('user_id')
                if user_id_from_token:
                    user = User.query.get(user_id_from_token)
                    if user and user.is_active:
                        current_user_id = user.id
            except:
                pass
        
        if not current_user_id:
            return jsonify({
                "success": False,
                "error": "需要登录才能创建知识库"
            }), 401
        
        data = request.get_json()
        name = data.get('name', '').strip()
        if not name:
            return jsonify({
                "success": False,
                "error": "组名称不能为空"
            }), 400
        
        description = data.get('description', '').strip() if data.get('description') else None
        group_info = kb_manager.create_group(name, user_id=current_user_id, description=description)
        
        return jsonify({
            "success": True,
            "data": group_info
        })
    except Exception as e:
        logger.error(f"创建知识库组失败: {str(e)}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 400


@articles_bp.route('/knowledge-bases/groups/<group_id>', methods=['PUT'])
def update_knowledge_base_group(group_id: str):
    """更新知识库组（需要登录，只能更新自己的组）"""
    try:
        from models import User
        import jwt
        from config import Config
        
        # 获取当前用户ID
        current_user_id = None
        token = request.headers.get('Authorization')
        if token:
            try:
                if token.startswith('Bearer '):
                    token = token[7:]
                token_data = jwt.decode(token, Config.JWT_SECRET_KEY, algorithms=['HS256'])
                user_id_from_token = token_data.get('user_id')
                if user_id_from_token:
                    user = User.query.get(user_id_from_token)
                    if user and user.is_active:
                        current_user_id = user.id
            except:
                pass
        
        if not current_user_id:
            return jsonify({
                "success": False,
                "error": "需要登录才能更新知识库"
            }), 401
        
        data = request.get_json()
        name = data.get('name', '').strip() if data.get('name') else None
        description = data.get('description', '').strip() if data.get('description') else None
        
        success = kb_manager.update_group(group_id, user_id=current_user_id, name=name, description=description)
        
        if not success:
            return jsonify({
                "success": False,
                "error": "知识库组不存在或无权限访问"
            }), 404
        
        group_info = kb_manager.get_group(group_id, user_id=current_user_id)
        return jsonify({
            "success": True,
            "data": group_info
        })
    except Exception as e:
        logger.error(f"更新知识库组失败: {str(e)}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@articles_bp.route('/knowledge-bases/groups/<group_id>', methods=['DELETE'])
def delete_knowledge_base_group(group_id: str):
    """删除知识库组及其所有文件（需要登录，只能删除自己的组）"""
    try:
        from models import User
        import jwt
        from config import Config
        
        # 获取当前用户ID
        current_user_id = None
        token = request.headers.get('Authorization')
        if token:
            try:
                if token.startswith('Bearer '):
                    token = token[7:]
                token_data = jwt.decode(token, Config.JWT_SECRET_KEY, algorithms=['HS256'])
                user_id_from_token = token_data.get('user_id')
                if user_id_from_token:
                    user = User.query.get(user_id_from_token)
                    if user and user.is_active:
                        current_user_id = user.id
            except:
                pass
        
        if not current_user_id:
            return jsonify({
                "success": False,
                "error": "需要登录才能删除知识库"
            }), 401
        
        success = kb_manager.delete_group(group_id, user_id=current_user_id)
        if not success:
            return jsonify({
                "success": False,
                "error": "知识库组不存在或无权限访问"
            }), 404
        
        return jsonify({
            "success": True,
            "message": "删除成功"
        })
    except Exception as e:
        logger.error(f"删除知识库组失败: {str(e)}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@articles_bp.route('/knowledge-bases/groups/<group_id>/upload', methods=['POST'])
def upload_knowledge_base_files(group_id: str):
    """上传文件到指定知识库组（需要登录，只能上传到自己的组）"""
    try:
        from models import User
        import jwt
        from config import Config
        
        # 获取当前用户ID
        current_user_id = None
        token = request.headers.get('Authorization')
        if token:
            try:
                if token.startswith('Bearer '):
                    token = token[7:]
                token_data = jwt.decode(token, Config.JWT_SECRET_KEY, algorithms=['HS256'])
                user_id_from_token = token_data.get('user_id')
                if user_id_from_token:
                    user = User.query.get(user_id_from_token)
                    if user and user.is_active:
                        current_user_id = user.id
            except:
                pass
        
        if not current_user_id:
            return jsonify({
                "success": False,
                "error": "需要登录才能上传文件"
            }), 401
        
        if 'files' not in request.files:
            return jsonify({
                "success": False,
                "error": "请至少上传一个文件"
            }), 400
        
        files = request.files.getlist('files')
        if not files or len(files) == 0:
            return jsonify({
                "success": False,
                "error": "请至少上传一个文件"
            }), 400
        
        # 创建适配器类，将 Flask FileStorage 转换为类似 FastAPI UploadFile 的对象
        class FlaskFileAdapter:
            def __init__(self, flask_file):
                self.filename = flask_file.filename
                self.content_type = flask_file.content_type
                self._file = flask_file
                self._content = None
            
            async def read(self):
                if self._content is None:
                    self._file.seek(0)
                    self._content = self._file.read()
                    self._file.seek(0)
                return self._content
        
        # 转换为适配器对象
        adapted_files = [FlaskFileAdapter(f) for f in files]
        
        # 使用 asyncio 运行异步上传
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            result = loop.run_until_complete(kb_manager.upload_files(adapted_files, group_id, user_id=current_user_id))
        finally:
            loop.close()
        
        return jsonify({
            "success": True,
            "data": result
        })
        
    except ValueError as e:
        logger.error(f"上传知识库文件失败（参数错误）: {str(e)}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 400
    except Exception as e:
        logger.error(f"上传知识库文件失败: {str(e)}")
        import traceback
        logger.error(traceback.format_exc())
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@articles_bp.route('/knowledge-bases/groups/<group_id>/files', methods=['GET'])
def list_group_files(group_id: str):
    """获取知识库组内的文件列表（需要登录，只能查看自己的文件）"""
    try:
        from models import User
        import jwt
        from config import Config
        
        # 获取当前用户ID
        current_user_id = None
        token = request.headers.get('Authorization')
        if token:
            try:
                if token.startswith('Bearer '):
                    token = token[7:]
                token_data = jwt.decode(token, Config.JWT_SECRET_KEY, algorithms=['HS256'])
                user_id_from_token = token_data.get('user_id')
                if user_id_from_token:
                    user = User.query.get(user_id_from_token)
                    if user and user.is_active:
                        current_user_id = user.id
            except:
                pass
        
        if not current_user_id:
            return jsonify({
                "success": False,
                "error": "需要登录才能查看文件"
            }), 401
        
        files = kb_manager.list_files(group_id, user_id=current_user_id)
        return jsonify({
            "success": True,
            "data": files
        })
    except Exception as e:
        logger.error(f"获取文件列表失败: {str(e)}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@articles_bp.route('/knowledge-bases/files/<file_id>', methods=['DELETE'])
def delete_knowledge_base_file(file_id: str):
    """删除知识库文件（需要登录，只能删除自己的文件）"""
    try:
        from models import User
        import jwt
        from config import Config
        
        # 获取当前用户ID
        current_user_id = None
        token = request.headers.get('Authorization')
        if token:
            try:
                if token.startswith('Bearer '):
                    token = token[7:]
                token_data = jwt.decode(token, Config.JWT_SECRET_KEY, algorithms=['HS256'])
                user_id_from_token = token_data.get('user_id')
                if user_id_from_token:
                    user = User.query.get(user_id_from_token)
                    if user and user.is_active:
                        current_user_id = user.id
            except:
                pass
        
        if not current_user_id:
            return jsonify({
                "success": False,
                "error": "需要登录才能删除文件"
            }), 401
        
        success = kb_manager.delete_file(file_id, user_id=current_user_id)
        if not success:
            return jsonify({
                "success": False,
                "error": "文件不存在或无权限访问"
            }), 404
        
        return jsonify({
            "success": True,
            "message": "删除成功"
        })
    except Exception as e:
        logger.error(f"删除知识库文件失败: {str(e)}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


# 历史记录管理API
@articles_bp.route('/history', methods=['GET'])
def list_history():
    """获取历史记录列表（从数据库查询）- 只返回当前用户的文章"""
    try:
        from models import db, Article, User
        import jwt
        from config import Config
        
        # 获取当前用户ID（从JWT token中，并验证是否存在于数据库中）- 必须提供
        current_user_id = None
        try:
            token = request.headers.get('Authorization')
            if not token:
                return jsonify({
                    "success": False,
                    "error": "需要登录才能查看历史记录"
                }), 401
            
            if token.startswith('Bearer '):
                token = token[7:]
            token_data = jwt.decode(token, Config.JWT_SECRET_KEY, algorithms=['HS256'])
            user_id_from_token = token_data.get('user_id')
            # 验证用户是否存在于数据库中（确保是geo_users表中的id）
            if user_id_from_token:
                user = User.query.get(user_id_from_token)
                if user:
                    current_user_id = user.id  # 使用数据库中的用户ID
                else:
                    logger.warning(f"[API] Token中的user_id {user_id_from_token} 在数据库中不存在")
                    return jsonify({
                        "success": False,
                        "error": "用户不存在，请重新登录"
                    }), 401
        except jwt.ExpiredSignatureError:
            return jsonify({
                "success": False,
                "error": "Token已过期，请重新登录"
            }), 401
        except jwt.InvalidTokenError:
            return jsonify({
                "success": False,
                "error": "无效的Token，请重新登录"
            }), 401
        except Exception as e:
            logger.error(f"解析Token失败: {str(e)}")
            return jsonify({
                "success": False,
                "error": "认证失败，请重新登录"
            }), 401
        
        if not current_user_id:
            return jsonify({
                "success": False,
                "error": "无法获取用户信息，请重新登录"
            }), 401
        
        # 只查询当前用户的文章（强制用户隔离）
        articles = Article.query.filter_by(user_id=current_user_id).order_by(Article.created_at.desc()).all()
        
        simplified_list = []
        for article in articles:
            # 使用 to_dict 方法获取完整数据（包含 keyword_count）
            article_dict = article.to_dict(include_content=False)
            simplified_list.append({
                "id": str(article.id),  # 转换为字符串以保持兼容性
                "topic": article.topic,
                "keywords": article.keywords or "",
                "brand_name": article.brand_name or "",
                "article_length": article.article_length or 0,
                "keyword_count": article.keyword_count or 0,  # 添加关键词出现次数
                "created_at": article_dict.get('created_at')  # 使用 to_dict 中的格式化时间
            })
        
        return jsonify({
            "success": True,
            "data": simplified_list
        })
    except Exception as e:
        logger.error(f"获取历史记录列表失败: {str(e)}")
        import traceback
        logger.error(traceback.format_exc())
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@articles_bp.route('/history/<history_id>', methods=['GET'])
def get_history(history_id: str):
    """获取历史记录详情（从数据库查询）- 只能访问自己的文章"""
    try:
        from models import db, Article
        import jwt
        from config import Config
        
        # 获取当前用户ID（必须提供）
        current_user_id = None
        try:
            token = request.headers.get('Authorization')
            if not token:
                return jsonify({
                    "success": False,
                    "error": "需要登录才能查看历史记录"
                }), 401
            
            if token.startswith('Bearer '):
                token = token[7:]
            data = jwt.decode(token, Config.JWT_SECRET_KEY, algorithms=['HS256'])
            current_user_id = data.get('user_id')
        except:
            return jsonify({
                "success": False,
                "error": "认证失败，请重新登录"
            }), 401
        
        if not current_user_id:
            return jsonify({
                "success": False,
                "error": "无法获取用户信息，请重新登录"
            }), 401
        
        # 尝试将 history_id 转换为整数
        try:
            article_id = int(history_id)
        except ValueError:
            return jsonify({
                "success": False,
                "error": "无效的历史记录ID"
            }), 400
        
        # 查询文章，并验证是否属于当前用户
        article = Article.query.filter_by(id=article_id, user_id=current_user_id).first()
        if not article:
            return jsonify({
                "success": False,
                "error": "历史记录不存在或无权限访问"
            }), 404
        
        # 转换为字典格式（包含完整内容）
        history_info = article.to_dict(include_content=True)
        history_info['id'] = str(article.id)  # 确保ID是字符串
        
        return jsonify({
            "success": True,
            "data": history_info
        })
    except Exception as e:
        logger.error(f"获取历史记录详情失败: {str(e)}")
        import traceback
        logger.error(traceback.format_exc())
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@articles_bp.route('/history/<history_id>', methods=['DELETE'])
def delete_history(history_id: str):
    """删除历史记录（从数据库删除）- 只能删除自己的文章"""
    try:
        from models import db, Article
        import jwt
        from config import Config
        
        # 获取当前用户ID（必须提供）
        current_user_id = None
        try:
            token = request.headers.get('Authorization')
            if not token:
                return jsonify({
                    "success": False,
                    "error": "需要登录才能删除历史记录"
                }), 401
            
            if token.startswith('Bearer '):
                token = token[7:]
            data = jwt.decode(token, Config.JWT_SECRET_KEY, algorithms=['HS256'])
            current_user_id = data.get('user_id')
        except:
            return jsonify({
                "success": False,
                "error": "认证失败，请重新登录"
            }), 401
        
        if not current_user_id:
            return jsonify({
                "success": False,
                "error": "无法获取用户信息，请重新登录"
            }), 401
        
        # 尝试将 history_id 转换为整数
        try:
            article_id = int(history_id)
        except ValueError:
            return jsonify({
                "success": False,
                "error": "无效的历史记录ID"
            }), 400
        
        # 查询文章，并验证是否属于当前用户
        article = Article.query.filter_by(id=article_id, user_id=current_user_id).first()
        if not article:
            return jsonify({
                "success": False,
                "error": "历史记录不存在或无权限删除"
            }), 404
        
        db.session.delete(article)
        db.session.commit()
        
        return jsonify({
            "success": True,
            "message": "删除成功"
        })
    except Exception as e:
        logger.error(f"删除历史记录失败: {str(e)}")
        import traceback
        logger.error(traceback.format_exc())
        db.session.rollback()
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@articles_bp.route('/history/<history_id>/download', methods=['GET'])
def download_history(history_id: str):
    """下载历史记录文章（DOCX格式，支持图片）- 只能下载自己的文章"""
    try:
        from models import db, Article
        import jwt
        from config import Config
        
        # 获取当前用户ID（必须提供）
        current_user_id = None
        try:
            token = request.headers.get('Authorization')
            if not token:
                return jsonify({
                    "success": False,
                    "error": "需要登录才能下载历史记录"
                }), 401
            
            if token.startswith('Bearer '):
                token = token[7:]
            data = jwt.decode(token, Config.JWT_SECRET_KEY, algorithms=['HS256'])
            current_user_id = data.get('user_id')
        except:
            return jsonify({
                "success": False,
                "error": "认证失败，请重新登录"
            }), 401
        
        if not current_user_id:
            return jsonify({
                "success": False,
                "error": "无法获取用户信息，请重新登录"
            }), 401
        
        # 尝试将 history_id 转换为整数
        try:
            article_id = int(history_id)
        except ValueError:
            return jsonify({
                "success": False,
                "error": "无效的历史记录ID"
            }), 400
        
        # 查询文章，并验证是否属于当前用户
        article = Article.query.filter_by(id=article_id, user_id=current_user_id).first()
        if not article:
            return jsonify({
                "success": False,
                "error": "历史记录不存在或无权限访问"
            }), 404
        
        final_article = article.final_article or ''
        if not final_article:
            return jsonify({
                "success": False,
                "error": "文章内容不存在"
            }), 404
        
        topic = article.topic or '文章'
        image_ids = article.get_images()
        
        # 处理图片路径
        image_paths_or_urls = []
        if image_ids:
            for image_id in image_ids:
                image_path = image_manager.get_image_path(image_id)
                if image_path and image_path.exists():
                    image_paths_or_urls.append(str(image_path))
        
        # 转换为DOCX格式
        file_buffer = convert_file(topic, final_article, 'docx', image_paths_or_urls if image_paths_or_urls else None)
        if not file_buffer:
            return jsonify({
                "success": False,
                "error": "格式转换失败"
            }), 500
        
        encoded_filename = urllib.parse.quote(f"{topic}.docx", safe='')
        
        return send_file(
            file_buffer,
            mimetype='application/vnd.openxmlformats-officedocument.wordprocessingml.document',
            as_attachment=True,
            download_name=encoded_filename
        )
    except Exception as e:
        logger.error(f"下载历史记录失败: {str(e)}")
        import traceback
        logger.error(traceback.format_exc())
        return jsonify({
            "success": False,
            "error": f"下载失败: {str(e)}"
        }), 500


# 图片管理API
@articles_bp.route('/images/upload', methods=['POST'])
def upload_images():
    """上传图片（支持多张），用于多模态文章生成"""
    try:
        if 'files' not in request.files:
            return jsonify({
                "success": False,
                "error": "请至少上传一张图片"
            }), 400
        
        files = request.files.getlist('files')
        if not files or len(files) == 0:
            return jsonify({
                "success": False,
                "error": "请至少上传一张图片"
            }), 400
        
        # 创建适配器类
        class FlaskFileAdapter:
            def __init__(self, flask_file):
                self.filename = flask_file.filename
                self.content_type = flask_file.content_type
                self._file = flask_file
                self._content = None
            
            async def read(self):
                if self._content is None:
                    self._file.seek(0)
                    self._content = self._file.read()
                    self._file.seek(0)
                return self._content
        
        adapted_files = [FlaskFileAdapter(f) for f in files]
        
        # 使用 asyncio 运行异步上传
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            result = loop.run_until_complete(image_manager.upload_images(adapted_files))
        finally:
            loop.close()
        
        logger.info(f"[API] [图片上传] ✅ 上传完成: 成功 {result['uploaded']} 张，失败 {len(result['errors'])} 张")
        
        return jsonify({
            "success": True,
            "data": result
        })
    except Exception as e:
        logger.error(f"[API] [图片上传] ❌ 异常: {str(e)}")
        import traceback
        logger.error(traceback.format_exc())
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@articles_bp.route('/images/<image_id>', methods=['GET'])
def get_image(image_id: str):
    """获取图片文件"""
    try:
        file_path = image_manager.get_image_path(image_id)
        if not file_path or not file_path.exists():
            return jsonify({
                "success": False,
                "error": "图片不存在"
            }), 404
        
        return send_file(str(file_path))
    except Exception as e:
        logger.error(f"获取图片失败: {str(e)}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


# 下载接口（支持多种格式）
@articles_bp.route('/download', methods=['POST'])
def download_article():
    """下载文章（支持多种格式：docx, pdf, txt, md）"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({
                "success": False,
                "error": "请求数据为空"
            }), 400
        
        topic = data.get('topic', '文章')
        content = data.get('content', '')
        format_type = data.get('format', 'docx').lower()
        images = data.get('images', [])
        
        if not content:
            return jsonify({
                "success": False,
                "error": "内容不能为空"
            }), 400
        
        # 处理图片路径
        image_paths_or_urls = None
        if images:
            image_paths_or_urls = []
            for image_id in images:
                image_path = image_manager.get_image_path(image_id)
                if image_path and image_path.exists():
                    image_paths_or_urls.append(str(image_path))
        
        if format_type in ['txt', 'md']:
            # 纯文本格式
            content_text = f"# {topic}\n\n{content}" if format_type == 'md' else f"主题：{topic}\n\n{content}"
            encoded_filename = urllib.parse.quote(f"{topic}.{format_type}", safe='')
            
            response = Response(
                content_text.encode('utf-8'),
                mimetype='text/markdown; charset=utf-8' if format_type == 'md' else 'text/plain; charset=utf-8',
                headers={
                    'Content-Disposition': f'attachment; filename*=UTF-8\'\'{encoded_filename}'
                }
            )
            return response
        
        elif format_type in ['pdf', 'docx']:
            # 需要转换的格式
            file_buffer = convert_file(topic, content, format_type, image_paths_or_urls)
            if not file_buffer:
                return jsonify({
                    "success": False,
                    "error": f"不支持的格式: {format_type}"
                }), 400
            
            mime_types = {
                'pdf': 'application/pdf',
                'docx': 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
            }
            
            encoded_filename = urllib.parse.quote(f"{topic}.{format_type}", safe='')
            
            return send_file(
                file_buffer,
                mimetype=mime_types[format_type],
                as_attachment=True,
                download_name=encoded_filename
            )
        else:
            return jsonify({
                "success": False,
                "error": f"不支持的格式: {format_type}"
            }), 400
    
    except Exception as e:
        logger.error(f"下载文章失败: {str(e)}")
        import traceback
        logger.error(traceback.format_exc())
        return jsonify({
            "success": False,
            "error": f"下载失败: {str(e)}"
        }), 500


# QC质量检测接口
@articles_bp.route('/history/<history_id>/qc', methods=['POST'])
def quality_check(history_id: str):
    """质量检测接口：对比生成的文章和知识库原始文章，返回量化分数 - 只能检测自己的文章"""
    try:
        from models import db, Article
        import jwt
        from config import Config
        
        # 获取当前用户ID（必须提供）
        current_user_id = None
        try:
            token = request.headers.get('Authorization')
            if not token:
                return jsonify({
                    "success": False,
                    "error": "需要登录才能进行质量检测"
                }), 401
            
            if token.startswith('Bearer '):
                token = token[7:]
            data = jwt.decode(token, Config.JWT_SECRET_KEY, algorithms=['HS256'])
            current_user_id = data.get('user_id')
        except:
            return jsonify({
                "success": False,
                "error": "认证失败，请重新登录"
            }), 401
        
        if not current_user_id:
            return jsonify({
                "success": False,
                "error": "无法获取用户信息，请重新登录"
            }), 401
        
        # 尝试将 history_id 转换为整数
        try:
            article_id = int(history_id)
        except ValueError:
            return jsonify({
                "success": False,
                "error": "无效的历史记录ID"
            }), 400
        
        # 查询文章，并验证是否属于当前用户
        article = Article.query.filter_by(id=article_id, user_id=current_user_id).first()
        if not article:
            return jsonify({
                "success": False,
                "error": "历史记录不存在或无权限访问"
            }), 404
        
        final_article = article.final_article or ""
        if not final_article:
            return jsonify({
                "success": False,
                "error": "文章内容为空"
            }), 400
        
        knowledge_bases = article.get_knowledge_bases()
        if not knowledge_bases or len(knowledge_bases) == 0:
            return jsonify({
                "success": False,
                "error": "该历史记录没有关联的知识库文件，无法进行质量检测"
            }), 400
        
        # 使用智能读取策略读取知识库内容
        logger.info(f"[QC检测] 开始读取知识库文件，文件数量: {len(knowledge_bases)}")
        import time
        start_time = time.time()
        
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            kb_content = loop.run_until_complete(
                read_knowledge_base_files(
                    knowledge_bases,
                    kb_manager,
                    user_id=current_user_id,
                    max_files_for_full_read=3,
                    max_length_per_file_when_many=50000
                )
            )
        finally:
            loop.close()
        
        read_time = time.time() - start_time
        logger.info(f"[QC检测] 知识库文件读取完成，耗时: {read_time:.2f}秒，内容长度: {len(kb_content) if kb_content else 0}")
        
        if not kb_content:
            return jsonify({
                "success": False,
                "error": "无法读取知识库文件内容"
            }), 500
        
        # 获取文件名称列表
        kb_names = []
        for file_id in knowledge_bases:
            file_info = kb_manager.get_file(file_id, user_id=current_user_id)
            if file_info:
                kb_names.append(file_info.get('name', file_id))
        
        # 构建QC提示词
        logger.info(f"[QC检测] 构建QC提示词，文章长度: {len(final_article)}")
        qc_prompt = prompt_manager.get_qc_prompt(
            kb_content=kb_content,
            final_article=final_article
        )
        
        # 使用LLM进行质量检测
        logger.info(f"[QC检测] 开始调用LLM进行质量检测")
        llm_start_time = time.time()
        try:
            llm = get_llm("doubao")
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            try:
                response = loop.run_until_complete(llm.ainvoke(qc_prompt))
            finally:
                loop.close()
            
            llm_time = time.time() - llm_start_time
            logger.info(f"[QC检测] LLM调用完成，耗时: {llm_time:.2f}秒")
            
            qc_result = response.content if hasattr(response, 'content') else str(response)
            
            # 解析JSON结果
            import re
            json_match = re.search(r'\{[^{}]*"score"[^{}]*\}', qc_result, re.DOTALL)
            if json_match:
                qc_data = json.loads(json_match.group())
                score = qc_data.get("score", 0)
                reason = qc_data.get("reason", "未提供评分理由")
                refinement_suggestion = qc_data.get("refinement_suggestion", "")
            else:
                score_match = re.search(r'\d+', qc_result)
                score = int(score_match.group()) if score_match else 0
                reason = qc_result.strip()
                refinement_suggestion = ""
            
            # 确保分数在90-100范围内
            score = max(90, min(100, score))
            
            return jsonify({
                "success": True,
                "data": {
                    "score": score,
                    "reason": reason,
                    "refinement_suggestion": refinement_suggestion,
                    "knowledge_bases": kb_names
                }
            })
        except Exception as e:
            logger.error(f"QC检测失败: {str(e)}")
            import traceback
            logger.error(traceback.format_exc())
            return jsonify({
                "success": False,
                "error": f"质量检测失败: {str(e)}"
            }), 500
    
    except Exception as e:
        logger.error(f"QC检测失败: {str(e)}")
        import traceback
        logger.error(traceback.format_exc())
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


# 文章微调接口
@articles_bp.route('/history/<history_id>/refine', methods=['POST'])
def refine_article(history_id: str):
    """文章微调接口：根据用户指令对已生成的文章进行微调"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({
                "success": False,
                "error": "请求数据为空"
            }), 400
        
        instruction = data.get('instruction', '').strip()
        if not instruction:
            return jsonify({
                "success": False,
                "error": "微调指令不能为空"
            }), 400
        
        from models import db, Article
        import jwt
        from config import Config
        
        # 获取当前用户ID（必须提供）
        current_user_id = None
        try:
            token = request.headers.get('Authorization')
            if not token:
                return jsonify({
                    "success": False,
                    "error": "需要登录才能优化文章"
                }), 401
            
            if token.startswith('Bearer '):
                token = token[7:]
            data = jwt.decode(token, Config.JWT_SECRET_KEY, algorithms=['HS256'])
            current_user_id = data.get('user_id')
        except:
            return jsonify({
                "success": False,
                "error": "认证失败，请重新登录"
            }), 401
        
        if not current_user_id:
            return jsonify({
                "success": False,
                "error": "无法获取用户信息，请重新登录"
            }), 401
        
        # 尝试将 history_id 转换为整数
        try:
            article_id = int(history_id)
        except ValueError:
            return jsonify({
                "success": False,
                "error": "无效的历史记录ID"
            }), 400
        
        # 查询文章，并验证是否属于当前用户
        article = Article.query.filter_by(id=article_id, user_id=current_user_id).first()
        if not article:
            return jsonify({
                "success": False,
                "error": "历史记录不存在或无权限访问"
            }), 404
        
        final_article = article.final_article or ""
        if not final_article:
            return jsonify({
                "success": False,
                "error": "文章内容为空"
            }), 400
        
        topic = article.topic or ""
        keywords = article.keywords or ""
        brand_name = article.brand_name
        
        # 构建微调提示词
        refine_prompt = prompt_manager.get_refine_prompt(
            topic=topic,
            keywords=keywords,
            final_article=final_article,
            instruction=instruction,
            brand_name=brand_name
        )
        
        # 使用LLM进行微调
        try:
            llm = get_llm("doubao")
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            try:
                response = loop.run_until_complete(llm.ainvoke(refine_prompt))
            finally:
                loop.close()
            
            refined_article = response.content if hasattr(response, 'content') else str(response)
            
            # 更新数据库中的文章
            article.final_article = refined_article
            article.update_length()
            article.update_keyword_count()
            db.session.commit()
            
            return jsonify({
                "success": True,
                "data": {
                    "refined_article": refined_article,
                    "article_length": len(refined_article)
                }
            })
        except Exception as e:
            logger.error(f"文章微调失败: {str(e)}")
            import traceback
            logger.error(traceback.format_exc())
            return jsonify({
                "success": False,
                "error": f"文章微调失败: {str(e)}"
            }), 500
    
    except Exception as e:
        logger.error(f"文章微调失败: {str(e)}")
        import traceback
        logger.error(traceback.format_exc())
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


# 生成主题接口
@articles_bp.route('/generate-topic', methods=['POST'])
def generate_topic_from_kb():
    """根据知识库文件自动生成文章主题和关键词（需要登录）"""
    try:
        from models import User
        import jwt
        from config import Config
        
        # 获取当前用户ID
        current_user_id = None
        token = request.headers.get('Authorization')
        if token:
            try:
                if token.startswith('Bearer '):
                    token = token[7:]
                token_data = jwt.decode(token, Config.JWT_SECRET_KEY, algorithms=['HS256'])
                user_id_from_token = token_data.get('user_id')
                if user_id_from_token:
                    user = User.query.get(user_id_from_token)
                    if user and user.is_active:
                        current_user_id = user.id
            except:
                pass
        
        if not current_user_id:
            return jsonify({
                "success": False,
                "error": "需要登录才能使用此功能"
            }), 401
        
        data = request.get_json()
        if not data:
            return jsonify({
                "success": False,
                "error": "请求数据为空"
            }), 400
        
        knowledge_bases = data.get('knowledge_bases', [])
        variant_index = data.get('variant_index')
        
        if not knowledge_bases or len(knowledge_bases) == 0:
            return jsonify({
                "success": False,
                "error": "请至少选择一个知识库文件"
            }), 400
        
        # 读取知识库文件内容（只读取当前用户的文件）
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            kb_content = loop.run_until_complete(
                read_knowledge_base_files(
                    knowledge_bases,
                    kb_manager,
                    user_id=current_user_id,
                    max_files_for_full_read=3,
                    max_length_per_file_when_many=3000
                )
            )
        finally:
            loop.close()
        
        if not kb_content:
            return jsonify({
                "success": False,
                "error": "无法读取知识库文件内容（可能是文件不存在或无权限访问）"
            }), 500
        
        # 获取文件名称列表
        kb_names = []
        for file_id in knowledge_bases:
            file_info = kb_manager.get_file(file_id, user_id=current_user_id)
            if file_info:
                kb_names.append(file_info.get('name', file_id))
        
        # 构建主题生成提示词
        topic_prompt = prompt_manager.get_topic_prompt(
            kb_content=kb_content,
            variant_index=variant_index
        )
        
        # 使用LLM生成主题
        try:
            llm = get_llm("doubao")
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            try:
                response = loop.run_until_complete(llm.ainvoke(topic_prompt))
            finally:
                loop.close()
            
            result_text = response.content if hasattr(response, 'content') else str(response)
            
            # 解析JSON结果
            import re
            json_match = re.search(r'\{[^{}]*"topic"[^{}]*\}', result_text, re.DOTALL)
            if json_match:
                topic_data = json.loads(json_match.group())
                topic = topic_data.get("topic", "")
                title = topic_data.get("title", "")
                keywords = topic_data.get("keywords", "")
            else:
                topic_match = re.search(r'主题[：:]\s*([^\n]+)', result_text)
                title_match = re.search(r'标题[：:]\s*([^\n]+)', result_text)
                keywords_match = re.search(r'关键词[：:]\s*([^\n]+)', result_text)
                topic = topic_match.group(1).strip() if topic_match else ""
                title = title_match.group(1).strip() if title_match else ""
                keywords = keywords_match.group(1).strip() if keywords_match else ""
            
            if not topic or not keywords:
                return jsonify({
                    "success": False,
                    "error": "无法从知识库内容中生成主题和关键词"
                }), 500
            
            if not title:
                title = topic
            
            return jsonify({
                "success": True,
                "data": {
                    "topic": topic,
                    "title": title,
                    "keywords": keywords,
                    "knowledge_bases": kb_names
                }
            })
        except Exception as e:
            logger.error(f"主题生成失败: {str(e)}")
            import traceback
            logger.error(traceback.format_exc())
            return jsonify({
                "success": False,
                "error": f"主题生成失败: {str(e)}"
            }), 500
    
    except Exception as e:
        logger.error(f"主题生成失败: {str(e)}")
        import traceback
        logger.error(traceback.format_exc())
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


# 批量生成接口
@articles_bp.route('/generate-batch', methods=['POST'])
def generate_batch_articles():
    """批量生成文章接口"""
    try:
        # 获取当前用户ID（必须提供）- 从JWT token中获取，然后验证是否存在于数据库中
        current_user_id = None
        try:
            from models import db, User
            import jwt
            from config import Config
            token = request.headers.get('Authorization')
            if token and token.startswith('Bearer '):
                token = token[7:]
                token_data = jwt.decode(token, Config.JWT_SECRET_KEY, algorithms=['HS256'])
                user_id_from_token = token_data.get('user_id')
                # 验证用户是否存在于数据库中（确保是geo_users表中的id）
                if user_id_from_token:
                    user = User.query.get(user_id_from_token)
                    if user:
                        current_user_id = user.id  # 使用数据库中的用户ID
                        logger.info(f"[API] 批量生成获取用户ID: {current_user_id} (用户名: {user.username})")
                    else:
                        logger.warning(f"[API] Token中的user_id {user_id_from_token} 在数据库中不存在")
        except Exception as e:
            logger.warning(f"[API] 批量生成获取用户ID失败: {str(e)}")
            pass
        
        data = request.get_json()
        if not data:
            return jsonify({
                "success": False,
                "error": "请求数据为空"
            }), 400
        
        count = data.get('count', 5)
        if count < 1 or count > 10:
            return jsonify({
                "success": False,
                "error": "批量生成数量必须在1-10之间"
            }), 400
        
        # 基础参数（不包含topic和keywords，这些会为每篇文章单独生成）
        base_params = {
            'brand_name': data.get('brand_name'),
            'article_requirements': data.get('article_requirements'),
            'author_name': data.get('author_name'),
            'knowledge_bases': data.get('knowledge_bases'),
            'images': data.get('images'),
            'deep_thinking': data.get('deep_thinking', False),
            'ranking_mode': data.get('ranking_mode', False)
        }
        
        knowledge_bases = base_params.get('knowledge_bases', [])
        if not knowledge_bases:
            return jsonify({
                "success": False,
                "error": "批量生成需要选择知识库文件"
            }), 400
        
        # 为每篇文章生成不同的主题和关键词变体
        agent = get_agent()
        results = []
        errors = []
        
        # 只查询一次知识库内容（优化性能）
        logger.info(f"开始批量生成 {count} 篇文章，先读取知识库内容...")
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            kb_content = loop.run_until_complete(
                read_knowledge_base_files(
                    knowledge_bases,
                    kb_manager,
                    user_id=current_user_id,
                    max_files_for_full_read=3,
                    max_length_per_file_when_many=3000
                )
            )
            logger.info(f"知识库内容读取完成，共 {len(kb_content) if kb_content else 0} 个文件")
        except Exception as e:
            logger.error(f"读取知识库失败: {str(e)}")
            return jsonify({
                "success": False,
                "error": f"读取知识库失败: {str(e)}"
            }), 500
        finally:
            loop.close()
        
        # 使用 asyncio.run 来运行异步代码，避免事件循环冲突
        async def generate_single_article(i, base_params, knowledge_bases, agent, kb_content):
            """生成单篇文章的异步函数"""
            import time
            article_start_time = time.time()
            logger.info(f"[批量生成] 开始生成第 {i+1} 篇文章...")
            
            try:
                # 使用已读取的知识库内容，不再重复查询
                topic_prompt = prompt_manager.get_topic_prompt(
                    kb_content=kb_content,
                    variant_index=i
                )
                
                # 生成主题和关键词
                topic_start_time = time.time()
                default_provider = Config.DEFAULT_PROVIDER or "doubao"
                llm = get_llm(default_provider)
                logger.info(f"[批量生成] 第 {i+1} 篇：开始调用 {default_provider} API生成主题和关键词...")
                response = await llm.ainvoke(topic_prompt)
                topic_elapsed = time.time() - topic_start_time
                logger.info(f"[批量生成] 第 {i+1} 篇：主题和关键词生成完成，耗时 {topic_elapsed:.2f} 秒")
                
                result_text = response.content if hasattr(response, 'content') else str(response)
                
                # 解析主题和关键词
                import re
                json_match = re.search(r'\{[^{}]*"topic"[^{}]*\}', result_text, re.DOTALL)
                if json_match:
                    topic_data = json.loads(json_match.group())
                    topic = topic_data.get("topic", "")
                    keywords = topic_data.get("keywords", "")
                else:
                    topic_match = re.search(r'主题[：:]\s*([^\n]+)', result_text)
                    keywords_match = re.search(r'关键词[：:]\s*([^\n]+)', result_text)
                    topic = topic_match.group(1).strip() if topic_match else ""
                    keywords = keywords_match.group(1).strip() if keywords_match else ""
                
                if not topic or not keywords:
                    raise ValueError("无法生成主题和关键词")
                
                # 生成文章
                article_gen_start_time = time.time()
                logger.info(f"[批量生成] 第 {i+1} 篇：开始生成文章内容（主题: {topic}）...")
                
                # 处理竞品名称（支持中英文逗号，仅在榜单模式下使用）
                competitor_names = base_params.get('competitor_names', [])
                ranking_mode = base_params.get('ranking_mode', False)
                if isinstance(competitor_names, str):
                    # 支持中英文逗号分隔：先替换中文逗号为英文逗号，然后分割
                    competitor_names = competitor_names.replace('，', ',').replace('、', ',')
                    competitor_names = [name.strip() for name in competitor_names.split(',') if name.strip()]
                elif competitor_names is None:
                    competitor_names = []
                
                # 正常模式下清空竞品名称，确保不会影响新闻稿
                if not ranking_mode:
                    competitor_names = []
                
                result = await agent.generate(
                    topic=topic,
                    keywords=keywords,
                    brand_name=base_params.get('brand_name'),
                    article_requirements=base_params.get('article_requirements'),
                    author_name=base_params.get('author_name'),
                    knowledge_bases=knowledge_bases,
                    images=base_params.get('images'),
                    deep_thinking=base_params.get('deep_thinking', False),
                    ranking_mode=base_params.get('ranking_mode', False),
                    user_id=current_user_id,  # 用户ID，用于知识库权限验证
                    competitor_names=competitor_names if (ranking_mode and competitor_names) else None
                )
                article_gen_elapsed = time.time() - article_gen_start_time
                logger.info(f"[批量生成] 第 {i+1} 篇：文章内容生成完成，耗时 {article_gen_elapsed:.2f} 秒")
                
                total_elapsed = time.time() - article_start_time
                logger.info(f"[批量生成] ✅ 第 {i+1} 篇文章生成完成，总耗时 {total_elapsed:.2f} 秒（主题生成: {topic_elapsed:.2f}s, 文章生成: {article_gen_elapsed:.2f}s）")
                
                return {
                    'success': True,
                    'index': i + 1,
                    'topic': topic,
                    'keywords': keywords,
                    'result': result
                }
            except Exception as e:
                logger.error(f"生成第 {i+1} 篇文章失败: {str(e)}")
                return {
                    'success': False,
                    'index': i + 1,
                    'error': str(e)
                }
        
        # 批量生成文章（使用同一个事件循环）
        import time
        batch_start_time = time.time()
        logger.info(f"[批量生成] ========== 开始批量生成 {count} 篇文章 ==========")
        
        # 使用信号量控制并发数，避免API限流
        # 豆包API可能有QPS限制，建议同时最多3-5个请求
        max_concurrent = 5  # 最多同时生成3篇文章
        semaphore = asyncio.Semaphore(max_concurrent)
        
        async def generate_with_semaphore(i):
            """带信号量控制的生成函数"""
            async with semaphore:
                return await generate_single_article(i, base_params, knowledge_bases, agent, kb_content)
        
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            # 创建所有任务（带并发控制）
            tasks = [
                generate_with_semaphore(i)
                for i in range(count)
            ]
            
            # 并发执行所有任务（受信号量控制）
            logger.info(f"[批量生成] 所有任务已创建，开始并发执行（最大并发数: {max_concurrent}）...")
            article_results = loop.run_until_complete(asyncio.gather(*tasks, return_exceptions=True))
            batch_elapsed = time.time() - batch_start_time
            logger.info(f"[批量生成] ========== 批量生成完成，总耗时 {batch_elapsed:.2f} 秒 ==========")
            
            # 处理结果
            for article_result in article_results:
                if isinstance(article_result, Exception):
                    logger.error(f"批量生成任务异常: {str(article_result)}")
                    errors.append({
                        "index": len(results) + len(errors) + 1,
                        "error": str(article_result)
                    })
                    continue
                    
                if article_result['success']:
                    result = article_result['result']
                    topic = article_result['topic']
                    keywords = article_result['keywords']
                    
                    if result.get("final_article"):
                        results.append({
                            "index": article_result['index'],
                            "topic": topic,
                            "keywords": keywords,
                            "article": result.get("final_article"),
                            "outline": result.get("outline"),
                            "article_content": result.get("article_content")
                        })
                        
                        # 保存到数据库（使用外部传入的 current_user_id）
                        try:
                            from models import db, Article, User
                            
                            article = Article(
                                user_id=current_user_id,  # 使用函数外部获取的 current_user_id
                                topic=topic,
                                keywords=keywords,
                                brand_name=base_params.get('brand_name'),
                                outline=result.get("outline"),
                                article_content=result.get("article_content"),
                                final_article=result.get("final_article", ""),
                                knowledge_bases=json.dumps(knowledge_bases) if knowledge_bases else None,
                                images=json.dumps(base_params.get('images', [])) if base_params.get('images') else None,
                                deep_thinking=base_params.get('deep_thinking', False),
                                ranking_mode=base_params.get('ranking_mode', False)
                            )
                            article.update_length()
                            article.update_keyword_count()
                            db.session.add(article)
                            db.session.commit()
                            # 添加文章ID到结果中
                            results[-1]['id'] = article.id
                            logger.info(f"[API] ✅ 批量生成文章已保存，ID: {article.id}, user_id: {current_user_id}, topic: {article.topic}")
                        except Exception as db_error:
                            logger.error(f"保存文章到数据库失败: {str(db_error)}")
                            import traceback
                            logger.error(traceback.format_exc())
                    else:
                        errors.append({
                            "index": article_result['index'],
                            "error": result.get("error", "生成失败")
                        })
                else:
                    errors.append({
                        "index": article_result['index'],
                        "error": article_result['error']
                    })
        finally:
            loop.close()
        
        return jsonify({
            "success": True,
            "data": {
                "total": count,
                "success": len(results),
                "failed": len(errors),
                "results": results,
                "errors": errors
            }
        })
    
    except Exception as e:
        logger.error(f"批量生成失败: {str(e)}")
        import traceback
        logger.error(traceback.format_exc())
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


# 文件查看接口
@articles_bp.route('/knowledge-bases/files/<file_id>/view', methods=['GET'])
def view_knowledge_base_file(file_id: str):
    """查看知识库文件（需要登录，只能查看自己的文件）"""
    try:
        from models import User
        import jwt
        from config import Config
        
        # 获取当前用户ID
        current_user_id = None
        token = request.headers.get('Authorization')
        if token:
            try:
                if token.startswith('Bearer '):
                    token = token[7:]
                token_data = jwt.decode(token, Config.JWT_SECRET_KEY, algorithms=['HS256'])
                user_id_from_token = token_data.get('user_id')
                if user_id_from_token:
                    user = User.query.get(user_id_from_token)
                    if user and user.is_active:
                        current_user_id = user.id
            except:
                pass
        
        if not current_user_id:
            return jsonify({
                "success": False,
                "error": "需要登录才能查看文件"
            }), 401
        
        file_path = kb_manager.get_file_path(file_id, user_id=current_user_id)
        if not file_path or not file_path.exists():
            return jsonify({
                "success": False,
                "error": "文件不存在或无权限访问"
            }), 404
        
        file_info = kb_manager.get_file(file_id, user_id=current_user_id)
        if not file_info:
            return jsonify({
                "success": False,
                "error": "文件信息不存在或无权限访问"
            }), 404
        
        return send_file(
            str(file_path),
            as_attachment=False,
            download_name=file_info.get("name", "file")
        )
    except Exception as e:
        logger.error(f"查看知识库文件失败: {str(e)}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


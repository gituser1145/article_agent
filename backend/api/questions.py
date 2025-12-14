"""
问题生成API
"""
from flask import Blueprint, request, jsonify
from api.auth import token_required
from models import db
from llm_service import llm_service
from logger import logger
import asyncio

questions_bp = Blueprint('questions', __name__)


@questions_bp.route('/generate', methods=['POST'])
@token_required
def generate_questions(current_user):
    """生成问题列表"""
    try:
        # 检查用户生成次数
        if current_user.generation_count <= 0:
            logger.warning(f"用户 {current_user.username} 生成次数已用完")
            return jsonify({
                'error': 'limit_exhausted',
                'message': '您已使用完 3 次免费体验机会，如需继续使用请联系微信智能客服。',
                'generation_count': current_user.generation_count,
            }), 429
        
        data = request.get_json()
        
        # 验证必填字段
        keyword = data.get('keyword', '').strip()
        if not keyword:
            return jsonify({'error': '关键词不能为空'}), 400
        
        my_brand = data.get('myBrand', '').strip()
        competitor_brands = data.get('competitorBrands', [])
        
        logger.info(f"用户 {current_user.username} 请求生成问题，关键词: {keyword}，剩余次数: {current_user.generation_count}")

        # 调用LLM获取分类
        try:
            result = asyncio.run(
                llm_service.analyze_brand_category(
                    keyword, my_brand
                )
            )
            category = result.get('category', '通用')
        except Exception as llm_error:
            # LLM调用失败，不扣除次数
            logger.error(f"LLM分类失败: {str(llm_error)}")
            db.session.rollback()
            return jsonify({
                'error': f'生成问题失败: {str(llm_error)}',
                'generation_count': current_user.generation_count  # 返回当前次数（未扣除）
            }), 500


        # 调用LLM生成问题
        try:
            result = asyncio.run(
                llm_service.generate_questions(
                    keyword, my_brand, competitor_brands, category
                )
            )
        except Exception as llm_error:
            # LLM调用失败，不扣除次数
            logger.error(f"LLM生成问题失败: {str(llm_error)}")
            db.session.rollback()
            return jsonify({
                'error': f'生成问题失败: {str(llm_error)}',
                'generation_count': current_user.generation_count  # 返回当前次数（未扣除）
            }), 500
        
        # 提取问题列表
        scenarios = result.get('scenarios', [])
        all_questions = []
        for scenario in scenarios:
            all_questions.extend(scenario.get('questions', []))
        
        # 只有在成功生成问题后才减少生成次数
        current_user.generation_count -= 1
        db.session.commit()
        
        logger.info(f"问题生成成功，共 {len(all_questions)} 个问题，用户剩余次数: {current_user.generation_count}")
        
        return jsonify({
            'keyword': keyword,
            'category': category,
            'scenarios': scenarios,
            'questions': all_questions,
            'structured_data': result,
            'tree_data': result.get('tree_data'), # 显式返回D3所需的树状数据
            'generation_count': current_user.generation_count  # 返回剩余次数
        }), 200
    
    except Exception as e:
        logger.error(f"生成问题失败: {str(e)}", exc_info=True)
        db.session.rollback()  # 确保不扣除次数
        
        # 返回错误，不扣除生成次数
        return jsonify({
            'error': f'生成问题失败: {str(e)}',
            'generation_count': current_user.generation_count  # 返回当前次数（未扣除）
        }), 500


@questions_bp.route('/models', methods=['GET'])
@token_required
def get_available_models(current_user):
    """获取可用的模型列表"""
    try:
        models = llm_service.get_available_models()
        
        return jsonify({
            'models': models
        }), 200
    
    except Exception as e:
        logger.error(f"获取模型列表失败: {str(e)}")
        return jsonify({'error': str(e)}), 500


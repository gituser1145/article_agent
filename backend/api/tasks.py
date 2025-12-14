"""
任务管理API - 新架构
支持主任务和子任务管理
"""
from flask import Blueprint, request, jsonify
from api.auth import token_required
from task_manager import task_manager
from logger import logger

tasks_bp = Blueprint('tasks', __name__)


@tasks_bp.route('/create', methods=['POST'])
@token_required
def create_task(current_user):
    """创建新任务"""
    try:
        data = request.get_json()
        
        # 验证必填字段
        keyword = data.get('keyword', '').strip()
        questions = data.get('questions', [])
        
        if not keyword:
            return jsonify({'error': '关键词不能为空'}), 400
        
        if not questions or len(questions) < 1:
            return jsonify({'error': '至少需要一个问题'}), 400
        
        my_brand = data.get('my_brand', '').strip()
        competitor_brands = data.get('competitor_brands', [])
        selected_models = data.get('selected_models', ['DeepSeek'])
        keyword_category = data.get('keyword_category', '通用')
        
        # 创建任务
        task_id = task_manager.create_task(
            user_id=current_user.id,
            keyword=keyword,
            keyword_category=keyword_category,
            my_brand=my_brand,
            competitor_brands=competitor_brands,
            questions=questions,
            selected_models=selected_models,
            task_data=data
        )
        
        logger.info(f"用户 {current_user.username} 创建任务: {task_id}")
        
        return jsonify({
            'message': '任务创建成功',
            'task_id': task_id,
            'status': 'pending'
        }), 201
    
    except Exception as e:
        logger.error(f"创建任务失败: {str(e)}", exc_info=True)
        return jsonify({'error': f'创建任务失败: {str(e)}'}), 500


@tasks_bp.route('/<task_id>', methods=['GET'])
@token_required
def get_task(current_user, task_id):
    """获取主任务详情"""
    try:
        task = task_manager.get_main_task(task_id)
        
        if not task:
            return jsonify({'error': '任务不存在'}), 404
        
        # 验证任务所属用户
        if task['user_id'] != current_user.id and not current_user.is_admin:
            return jsonify({'error': '无权访问此任务'}), 403
        
        return jsonify({'task': task}), 200
    
    except Exception as e:
        logger.error(f"获取任务失败: {str(e)}")
        return jsonify({'error': str(e)}), 500


@tasks_bp.route('/<task_id>/subtasks', methods=['GET'])
@token_required
def get_subtasks(current_user, task_id):
    """获取子任务列表"""
    try:
        # 验证主任务权限
        main_task = task_manager.get_main_task(task_id)
        if not main_task:
            return jsonify({'error': '任务不存在'}), 404
        
        if main_task['user_id'] != current_user.id and not current_user.is_admin:
            return jsonify({'error': '无权访问此任务'}), 403
        
        # 获取查询参数
        task_type = request.args.get('type')  # analysis 或 aggregation
        status = request.args.get('status')
        
        # 获取子任务列表
        subtasks = task_manager.get_subtasks(task_id, task_type, status)
        
        return jsonify({
            'main_task_id': task_id,
            'subtasks': subtasks,
            'total': len(subtasks)
        }), 200
    
    except Exception as e:
        logger.error(f"获取子任务列表失败: {str(e)}")
        return jsonify({'error': str(e)}), 500


@tasks_bp.route('/subtasks/<subtask_id>', methods=['GET'])
@token_required
def get_subtask_detail(current_user, subtask_id):
    """获取单个子任务详情"""
    try:
        subtask = task_manager.get_subtask(subtask_id)
        
        if not subtask:
            return jsonify({'error': '子任务不存在'}), 404
        
        # 验证主任务权限
        main_task = task_manager.get_main_task(subtask['main_task_id'])
        if main_task['user_id'] != current_user.id and not current_user.is_admin:
            return jsonify({'error': '无权访问此子任务'}), 403
        
        return jsonify({'subtask': subtask}), 200
    
    except Exception as e:
        logger.error(f"获取子任务详情失败: {str(e)}")
        return jsonify({'error': str(e)}), 500


@tasks_bp.route('/subtasks/<subtask_id>/retry', methods=['POST'])
@token_required
def retry_subtask(current_user, subtask_id):
    """重试失败的子任务"""
    try:
        subtask = task_manager.get_subtask(subtask_id)
        
        if not subtask:
            return jsonify({'error': '子任务不存在'}), 404
        
        # 验证主任务权限
        main_task = task_manager.get_main_task(subtask['main_task_id'])
        if main_task['user_id'] != current_user.id and not current_user.is_admin:
            return jsonify({'error': '无权操作此子任务'}), 403
        
        # 只能重试失败的任务
        if subtask['status'] != 'failed':
            return jsonify({'error': '只能重试失败的任务'}), 400
        
        # 执行重试
        success = task_manager.retry_subtask(subtask_id)
        
        if success:
            return jsonify({
                'message': '子任务已重新加入队列',
                'subtask_id': subtask_id,
                'status': 'pending'
            }), 200
        else:
            return jsonify({'error': '重试失败'}), 500
    
    except Exception as e:
        logger.error(f"重试子任务失败: {str(e)}")
        return jsonify({'error': str(e)}), 500


@tasks_bp.route('/<task_id>/cancel', methods=['POST'])
@token_required
def cancel_task(current_user, task_id):
    """取消任务"""
    try:
        task = task_manager.get_main_task(task_id)
        
        if not task:
            return jsonify({'error': '任务不存在'}), 404
        
        # 验证任务所属用户
        if task['user_id'] != current_user.id and not current_user.is_admin:
            return jsonify({'error': '无权取消此任务'}), 403
        
        # 只能取消pending或processing状态的任务
        if task['status'] not in ['pending', 'processing']:
            return jsonify({'error': f"无法取消{task['status']}状态的任务"}), 400
        
        # 更新任务状态
        success = task_manager.update_main_task_status(task_id, 'cancelled')
        
        if success:
            return jsonify({
                'message': '任务已取消',
                'task_id': task_id
            }), 200
        else:
            return jsonify({'error': '取消失败'}), 500
    
    except Exception as e:
        logger.error(f"取消任务失败: {str(e)}")
        return jsonify({'error': str(e)}), 500


@tasks_bp.route('/list', methods=['GET'])
@token_required
def get_task_list(current_user):
    """获取任务列表"""
    try:
        # 获取查询参数
        page = int(request.args.get('page', 1))
        page_size = int(request.args.get('page_size', 20))
        status = request.args.get('status')
        
        # 非管理员只能看自己的任务
        user_id = current_user.id if not current_user.is_admin else None
        
        result = task_manager.get_task_list(
            user_id=user_id,
            status=status,
            page=page,
            page_size=page_size
        )
        
        return jsonify(result), 200
    
    except Exception as e:
        logger.error(f"获取任务列表失败: {str(e)}")
        return jsonify({'error': str(e)}), 500


@tasks_bp.route('/<task_id>/retry', methods=['POST'])
@token_required
def retry_task(current_user, task_id):
    """基于现有任务创建新任务（继续创作）"""
    try:
        task = task_manager.get_main_task(task_id)
        
        if not task:
            return jsonify({'error': '任务不存在'}), 404
        
        # 验证任务所属用户
        if task['user_id'] != current_user.id and not current_user.is_admin:
            return jsonify({'error': '无权操作此任务'}), 403
        
        # 创建新任务（复制配置）
        new_task_id = task_manager.create_task(
            user_id=current_user.id,
            keyword=task['keyword'],
            keyword_category=task['keyword_category'],
            my_brand=task['my_brand'],
            competitor_brands=task['competitor_brands'],
            questions=task['questions'],
            selected_models=task['selected_models']
        )
        
        logger.info(f"用户 {current_user.username} 基于任务 {task_id} 创建新任务: {new_task_id}")
        
        return jsonify({
            'message': '新任务创建成功',
            'task_id': new_task_id,
            'original_task_id': task_id
        }), 201
    
    except Exception as e:
        logger.error(f"继续创作失败: {str(e)}")
        return jsonify({'error': str(e)}), 500

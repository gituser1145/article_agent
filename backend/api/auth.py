"""
认证API
用户注册、登录、Token验证等
"""
import re
from flask import Blueprint, request, jsonify
from models import db, User
from logger import logger
import jwt
from datetime import datetime, timedelta
from config import Config
from functools import wraps

auth_bp = Blueprint('auth', __name__)


def token_required(f):
    """Token验证装饰器"""
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get('Authorization')
        
        if not token:
            return jsonify({'error': '缺少认证Token'}), 401
        
        try:
            # 移除 "Bearer " 前缀
            if token.startswith('Bearer '):
                token = token[7:]
            
            # 验证Token
            data = jwt.decode(token, Config.JWT_SECRET_KEY, algorithms=['HS256'])
            current_user = User.query.get(data['user_id'])
            
            if not current_user:
                return jsonify({'error': '用户不存在'}), 401
            
            if not current_user.is_active:
                return jsonify({'error': '用户已被禁用'}), 401
        
        except jwt.ExpiredSignatureError:
            return jsonify({'error': 'Token已过期'}), 401
        except jwt.InvalidTokenError:
            return jsonify({'error': '无效的Token'}), 401
        
        return f(current_user, *args, **kwargs)
    
    return decorated


def validate_phone(phone):
    """验证手机号格式（中国手机号：11位数字，以1开头）"""
    if not phone:
        return False, '手机号不能为空'
    
    # 移除空格和特殊字符
    phone = phone.strip().replace(' ', '').replace('-', '')
    
    # 验证格式：11位数字，以1开头
    pattern = r'^1[3-9]\d{9}$'
    if not re.match(pattern, phone):
        return False, '手机号格式不正确，请输入11位有效手机号（以1开头）'
    
    return True, phone


def validate_email(email):
    """验证邮箱格式"""
    if not email or not email.strip():
        return True, None  # 邮箱是可选的，空值视为有效
    
    email = email.strip()
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    if not re.match(pattern, email):
        return False, '邮箱格式不正确，请输入有效的邮箱地址'
    
    return True, email


@auth_bp.route('/register', methods=['POST'])
def register():
    """用户注册"""
    try:
        data = request.get_json()
        
        # 验证必填字段
        if not data.get('username') or not data.get('phone') or not data.get('password'):
            return jsonify({'error': '用户名、手机号和密码不能为空'}), 400
        
        # 验证微信号（必填）
        wechat_id = data.get('wechat_id', '').strip()
        if not wechat_id:
            return jsonify({'error': '微信号不能为空'}), 400
        
        # 验证公司名称（必填）
        company_name = data.get('company_name', '').strip()
        if not company_name:
            return jsonify({'error': '公司名称不能为空'}), 400
        
        # 验证邀请码
        invite_code = data.get('invite_code', '').strip()
        if not invite_code:
            return jsonify({'error': '请输入邀请码'}), 400
        
        if invite_code != Config.REGISTRATION_INVITE_CODE:
            logger.warning(f"注册失败：邀请码错误 - {invite_code}")
            return jsonify({'error': '邀请码不正确，无法注册'}), 403
        
        # 验证手机号格式
        is_valid, phone_result = validate_phone(data['phone'])
        if not is_valid:
            return jsonify({'error': phone_result}), 400
        
        phone = phone_result
        
        # 验证邮箱格式（如果提供了）
        if data.get('email'):
            is_valid_email, email_result = validate_email(data['email'])
            if not is_valid_email:
                return jsonify({'error': email_result}), 400
        
        # 检查用户名是否已存在
        if User.query.filter_by(username=data['username']).first():
            return jsonify({'error': '用户名已存在'}), 400
        
        # 检查手机号是否已存在
        if User.query.filter_by(phone=phone).first():
            return jsonify({'error': '手机号已被注册'}), 400
        
        # 创建新用户
        user = User(
            username=data['username'],
            phone=phone,
            wechat_id=wechat_id,
            company_name=company_name,
            email=data.get('email') if data.get('email') else None
        )
        user.set_password(data['password'])
        
        db.session.add(user)
        db.session.commit()
        
        logger.info(f"新用户注册成功: {user.username} (手机号: {phone})")
        
        return jsonify({
            'message': '注册成功',
            'user': user.to_dict()
        }), 201
    
    except Exception as e:
        db.session.rollback()
        logger.error(f"用户注册失败: {str(e)}")
        return jsonify({'error': f'注册失败: {str(e)}'}), 500


@auth_bp.route('/register-admin', methods=['POST'])
def register_admin():
    """管理员注册"""
    try:
        data = request.get_json()
        
        # 验证必填字段
        if not data.get('username') or not data.get('phone') or not data.get('password'):
            return jsonify({'error': '用户名、手机号和密码不能为空'}), 400
        
        # 验证微信号（必填）
        wechat_id = data.get('wechat_id', '').strip()
        if not wechat_id:
            return jsonify({'error': '微信号不能为空'}), 400
        
        # 验证公司名称（必填）
        company_name = data.get('company_name', '').strip()
        if not company_name:
            return jsonify({'error': '公司名称不能为空'}), 400
        
        # 验证管理员码
        admin_code = data.get('admin_code', '').strip()
        if not admin_code:
            return jsonify({'error': '请输入管理员码'}), 400
        
        if admin_code != Config.ADMIN_CODE:
            logger.warning(f"管理员注册失败：管理员码错误 - {admin_code}")
            return jsonify({'error': '管理员码不正确，无法注册管理员账号'}), 403
        
        # 验证手机号格式
        is_valid, phone_result = validate_phone(data['phone'])
        if not is_valid:
            return jsonify({'error': phone_result}), 400
        
        phone = phone_result
        
        # 验证邮箱格式（如果提供了）
        if data.get('email'):
            is_valid_email, email_result = validate_email(data['email'])
            if not is_valid_email:
                return jsonify({'error': email_result}), 400
        
        # 检查用户名是否已存在
        if User.query.filter_by(username=data['username']).first():
            return jsonify({'error': '用户名已存在'}), 400
        
        # 检查手机号是否已存在
        if User.query.filter_by(phone=phone).first():
            return jsonify({'error': '手机号已被注册'}), 400
        
        # 创建新管理员用户
        user = User(
            username=data['username'],
            phone=phone,
            wechat_id=wechat_id,
            company_name=company_name,
            email=data.get('email') if data.get('email') else None,
            is_admin=True  # 设置为管理员
        )
        user.set_password(data['password'])
        
        db.session.add(user)
        db.session.commit()
        
        logger.info(f"新管理员注册成功: {user.username} (手机号: {phone})")
        
        return jsonify({
            'message': '管理员注册成功',
            'user': user.to_dict()
        }), 201
    
    except Exception as e:
        db.session.rollback()
        logger.error(f"管理员注册失败: {str(e)}")
        return jsonify({'error': f'注册失败: {str(e)}'}), 500


@auth_bp.route('/login', methods=['POST'])
def login():
    """用户登录"""
    try:
        data = request.get_json()
        
        # 验证必填字段
        if not data.get('phone') or not data.get('password'):
            return jsonify({'error': '手机号和密码不能为空'}), 400
        
        # 验证手机号格式
        is_valid, phone_result = validate_phone(data['phone'])
        if not is_valid:
            return jsonify({'error': phone_result}), 400
        
        phone = phone_result
        
        # 查找用户
        user = User.query.filter_by(phone=phone).first()
        
        if not user:
            return jsonify({'error': '手机号或密码错误'}), 401
        
        if not user.check_password(data['password']):
            return jsonify({'error': '手机号或密码错误'}), 401
        
        if not user.is_active:
            return jsonify({'error': '用户已被禁用'}), 401
        
        # 生成Token
        token = jwt.encode({
            'user_id': user.id,
            'exp': datetime.utcnow() + timedelta(seconds=Config.JWT_ACCESS_TOKEN_EXPIRES)
        }, Config.JWT_SECRET_KEY, algorithm='HS256')
        
        logger.info(f"用户登录成功: {user.username}")
        
        return jsonify({
            'message': '登录成功',
            'token': token,
            'user': user.to_dict()
        }), 200
    
    except Exception as e:
        logger.error(f"用户登录失败: {str(e)}")
        return jsonify({'error': f'登录失败: {str(e)}'}), 500


@auth_bp.route('/me', methods=['GET'])
@token_required
def get_current_user(current_user):
    """获取当前用户信息"""
    return jsonify({
        'user': current_user.to_dict()
    }), 200


@auth_bp.route('/logout', methods=['POST'])
@token_required
def logout(current_user):
    """用户登出（客户端删除Token即可）"""
    logger.info(f"用户登出: {current_user.username}")
    return jsonify({'message': '登出成功'}), 200


@auth_bp.route('/send-reset-code', methods=['POST'])
def send_reset_code():
    """发送重置密码验证码"""
    try:
        data = request.get_json()
        if not data.get('phone'):
            return jsonify({'error': '手机号不能为空'}), 400
            
        user = User.query.filter_by(phone=data['phone']).first()
        if not user:
            return jsonify({'error': '该手机号未注册'}), 404
            
        if not user.is_active:
            return jsonify({'error': '用户已被禁用'}), 401
            
        # 模拟发送验证码，实际场景应调用短信服务
        logger.info(f"发送重置验证码给用户 {user.username} (手机: {data['phone']}): 9999")
        
        return jsonify({
            'message': '验证码已发送'
        }), 200
        
    except Exception as e:
        logger.error(f"发送验证码失败: {str(e)}")
        return jsonify({'error': f'发送失败: {str(e)}'}), 500


@auth_bp.route('/reset-password', methods=['POST'])
def reset_password():
    """重置密码"""
    try:
        data = request.get_json()
        phone = data.get('phone')
        code = data.get('code')
        new_password = data.get('new_password')
        
        if not all([phone, code, new_password]):
            return jsonify({'error': '请提供完整信息'}), 400
            
        # 验证验证码 (模拟)
        if code != '9999':
            return jsonify({'error': '验证码错误'}), 400
            
        user = User.query.filter_by(phone=phone).first()
        if not user:
            return jsonify({'error': '该手机号未注册'}), 404
            
        user.set_password(new_password)
        db.session.commit()
        
        logger.info(f"用户 {user.username} 密码重置成功")
        
        return jsonify({
            'message': '密码重置成功，请使用新密码登录'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        logger.error(f"密码重置失败: {str(e)}")
        return jsonify({'error': f'重置失败: {str(e)}'}), 500

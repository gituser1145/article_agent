"""
Flask应用主文件
"""
from flask import Flask
from flask_cors import CORS
from config import get_config
from models import db
from logger import logger
from task_manager import task_manager
import os


def create_app(config_name=None):
    """创建Flask应用实例
    
    Args:
        config_name: 配置名称
    
    Returns:
        Flask: Flask应用实例
    """
    app = Flask(__name__)
    
    # 加载配置
    if config_name is None:
        config_name = os.getenv('FLASK_ENV', 'development')
    
    config_class = get_config(config_name)
    app.config.from_object(config_class)
    config_class.init_app(app)
    
    # 初始化扩展
    db.init_app(app)
    CORS(app, resources={
        r"/api/*": {
            "origins": app.config['CORS_ORIGINS'],
            "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
            "allow_headers": ["Content-Type", "Authorization"]
        }
    })
    
    # 初始化任务管理器
    task_manager.init_app(app)
    
    # 创建数据库表
    with app.app_context():
        db.create_all()
        logger.info("数据库表创建/检查完成")
    
    # 注册蓝图
    from api.auth import auth_bp
    from api.tasks import tasks_bp
    from api.reports import reports_bp
    from api.questions import questions_bp
    from api.articles import articles_bp
    
    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(tasks_bp, url_prefix='/api/tasks')
    app.register_blueprint(reports_bp, url_prefix='/api/reports')
    app.register_blueprint(questions_bp, url_prefix='/api/questions')
    app.register_blueprint(articles_bp, url_prefix='/api/articles')
    
    # 健康检查端点
    @app.route('/api/health', methods=['GET'])
    def health_check():
        return {'status': 'ok', 'message': '服务运行正常'}
    
    # 启动Worker线程（生产环境可能需要独立进程）
    if not app.config['TESTING']:
        # 启动3个Worker线程
        max_workers = config_class.MAX_WORKERS
        task_manager.start_workers(num_workers=max_workers)
        logger.info("任务Worker线程已启动")
    
    logger.info(f"Flask应用创建完成 [{config_name}]")
    return app


if __name__ == '__main__':
    app = create_app()
    app.run(
        host='0.0.0.0',
        port=5001,
        debug=app.config['DEBUG']
    )


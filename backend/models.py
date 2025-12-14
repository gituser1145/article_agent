"""
数据模型定义
新架构：主任务 + 子任务模式
"""
import json
from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash  # type: ignore

db = SQLAlchemy()


class User(db.Model):
    """用户模型"""
    __tablename__ = 'geo_users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False, index=True)
    phone = db.Column(db.String(20), unique=True, index=True)
    wechat_id = db.Column(db.String(64), nullable=False)  # 必填
    company_name = db.Column(db.String(128), nullable=False)  # 必填
    email = db.Column(db.String(128), nullable=True, index=True)  # 选填
    password_hash = db.Column(db.String(256), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)
    is_active = db.Column(db.Boolean, default=True)
    generation_count = db.Column(db.Integer, default=3, nullable=False)  # 生成次数，默认3次
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # 关系
    main_tasks = db.relationship('MainTask', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    reports = db.relationship('Report', backref='user', lazy='dynamic', cascade='all, delete-orphan')

    def set_password(self, password):
        """设置密码（加密存储）"""
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        """验证密码"""
        return check_password_hash(self.password_hash, password)

    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'username': self.username,
            'phone': self.phone,
            'wechat_id': self.wechat_id,
            'company_name': self.company_name,
            'email': self.email,
            'is_admin': self.is_admin,
            'is_active': self.is_active,
            'generation_count': self.generation_count,  # 包含生成次数
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class MainTask(db.Model):
    """主任务模型"""
    __tablename__ = 'geo_main_tasks'

    id = db.Column(db.Integer, primary_key=True)
    task_id = db.Column(db.String(64), unique=True, nullable=False, index=True)
    user_id = db.Column(db.Integer, db.ForeignKey('geo_users.id'), nullable=False, index=True)

    # 任务基本信息
    task_type = db.Column(db.String(32), default='brand_analysis')
    keyword = db.Column(db.String(256), nullable=False)
    keyword_category = db.Column(db.String(256), nullable=False, default='通用')
    my_brand = db.Column(db.String(128))
    competitor_brands = db.Column(db.Text)  # JSON数组

    # 任务配置
    questions = db.Column(db.Text, nullable=False)  # JSON数组
    selected_models = db.Column(db.Text, nullable=False)  # JSON数组

    # 任务统计
    total_subtasks = db.Column(db.Integer, default=0)
    completed_subtasks = db.Column(db.Integer, default=0)
    failed_subtasks = db.Column(db.Integer, default=0)

    # 任务状态
    status = db.Column(db.String(32), default='pending', index=True)
    progress = db.Column(db.Integer, default=0)
    error_message = db.Column(db.Text)

    # 时间记录
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    started_at = db.Column(db.DateTime)
    completed_at = db.Column(db.DateTime)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # 关系
    sub_tasks = db.relationship('SubTask', backref='main_task', lazy='dynamic', cascade='all, delete-orphan')
    report = db.relationship('Report', backref='main_task', uselist=False, cascade='all, delete-orphan')

    def get_competitor_brands(self):
        """获取竞品品牌列表"""
        if self.competitor_brands:
            try:
                return json.loads(self.competitor_brands)
            except:
                return []
        return []

    def set_competitor_brands(self, brands):
        """设置竞品品牌列表"""
        self.competitor_brands = json.dumps(brands, ensure_ascii=False)

    def get_questions(self):
        """获取问题列表"""
        if self.questions:
            try:
                return json.loads(self.questions)
            except:
                return []
        return []

    def set_questions(self, questions):
        """设置问题列表"""
        self.questions = json.dumps(questions, ensure_ascii=False)

    def get_selected_models(self):
        """获取选择的模型列表"""
        if self.selected_models:
            try:
                return json.loads(self.selected_models)
            except:
                return []
        return []

    def set_selected_models(self, models):
        """设置选择的模型列表"""
        self.selected_models = json.dumps(models, ensure_ascii=False)

    def calculate_progress(self):
        """计算进度"""
        if self.total_subtasks > 0:
            return int((self.completed_subtasks / self.total_subtasks) * 100)
        return 0

    def to_dict(self, include_subtasks=False):
        """转换为字典"""
        result = {
            'id': self.id,
            'task_id': self.task_id,
            'user_id': self.user_id,
            'task_type': self.task_type,
            'keyword': self.keyword,
            'keyword_category': self.keyword_category,
            'my_brand': self.my_brand,
            'competitor_brands': self.get_competitor_brands(),
            'questions': self.get_questions(),
            'selected_models': self.get_selected_models(),
            'total_subtasks': self.total_subtasks,
            'completed_subtasks': self.completed_subtasks,
            'failed_subtasks': self.failed_subtasks,
            'status': self.status,
            'progress': self.progress,
            'error_message': self.error_message,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'started_at': self.started_at.isoformat() if self.started_at else None,
            'completed_at': self.completed_at.isoformat() if self.completed_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

        if include_subtasks:
            result['sub_tasks'] = [st.to_dict() for st in self.sub_tasks.all()]

        return result


class SubTask(db.Model):
    """子任务模型"""
    __tablename__ = 'geo_sub_tasks'

    id = db.Column(db.Integer, primary_key=True)
    subtask_id = db.Column(db.String(64), unique=True, nullable=False, index=True)
    main_task_id = db.Column(db.String(64), db.ForeignKey('geo_main_tasks.task_id'), nullable=False, index=True)

    # 子任务类型
    task_type = db.Column(db.String(32), nullable=False, index=True)  # analysis, aggregation

    # 分析子任务字段
    question = db.Column(db.Text)
    question_index = db.Column(db.Integer, index=True)
    model_name = db.Column(db.String(32))

    # 执行结果
    result = db.Column(db.Text)  # JSON格式

    # 任务状态
    status = db.Column(db.String(32), default='pending', index=True)
    retry_count = db.Column(db.Integer, default=0)
    error_message = db.Column(db.Text)

    # 时间记录
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    started_at = db.Column(db.DateTime)
    completed_at = db.Column(db.DateTime)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # 索引
    __table_args__ = (
        db.Index('idx_type_status', 'task_type', 'status'),
        db.Index('idx_main_question', 'main_task_id', 'question_index'),
        db.Index('idx_pending_analysis', 'status', 'task_type'),
    )

    def get_result(self):
        """获取结果（JSON格式）"""
        if self.result:
            try:
                return json.loads(self.result)
            except:
                return {}
        return {}

    def set_result(self, result_data):
        """设置结果"""
        if result_data:
            self.result = json.dumps(result_data, ensure_ascii=False)
        else:
            self.result = None

    def get_duration(self):
        """获取执行时长（秒）"""
        if self.started_at and self.completed_at:
            delta = self.completed_at - self.started_at
            return round(delta.total_seconds(), 2)
        return None

    def to_dict(self, include_result=True):
        """转换为字典"""
        result = {
            'id': self.id,
            'subtask_id': self.subtask_id,
            'main_task_id': self.main_task_id,
            'task_type': self.task_type,
            'question': self.question,
            'question_index': self.question_index,
            'model_name': self.model_name,
            'status': self.status,
            'retry_count': self.retry_count,
            'error_message': self.error_message,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'started_at': self.started_at.isoformat() if self.started_at else None,
            'completed_at': self.completed_at.isoformat() if self.completed_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'duration': self.get_duration()
        }

        if include_result:
            result['result'] = self.get_result()

        return result


class Report(db.Model):
    """报告模型"""
    __tablename__ = 'geo_reports'

    id = db.Column(db.Integer, primary_key=True)
    task_id = db.Column(db.String(64), db.ForeignKey('geo_main_tasks.task_id'), unique=True, nullable=False, index=True)
    user_id = db.Column(db.Integer, db.ForeignKey('geo_users.id'), nullable=False, index=True)

    # 报告内容
    report_content = db.Column(db.Text)  # Markdown格式
    visualization_data = db.Column(db.Text)  # JSON格式
    brand_analysis_results = db.Column(db.Text)  # JSON格式 - 品牌分析详情（原始数据）
    aggregated_data = db.Column(db.Text)  # JSON格式 - 聚合统计数据
    strategic_insights = db.Column(db.Text)  # JSON格式 - 战略洞察

    # 报告元信息
    report_title = db.Column(db.String(256))
    report_type = db.Column(db.String(32), default='geo_stream')

    # 统计信息
    view_count = db.Column(db.Integer, default=0)
    download_count = db.Column(db.Integer, default=0)

    # 时间记录
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def get_visualization_data(self):
        """获取可视化数据"""
        if self.visualization_data:
            try:
                return json.loads(self.visualization_data)
            except:
                return {}
        return {}

    def set_visualization_data(self, data):
        """设置可视化数据"""
        if data:
            self.visualization_data = json.dumps(data, ensure_ascii=False)
        else:
            self.visualization_data = None

    def get_brand_analysis_results(self):
        """获取品牌分析详情"""
        if self.brand_analysis_results:
            try:
                return json.loads(self.brand_analysis_results)
            except:
                return {}
        return {}

    def set_brand_analysis_results(self, data):
        """设置品牌分析详情"""
        if data:
            self.brand_analysis_results = json.dumps(data, ensure_ascii=False)
        else:
            self.brand_analysis_results = None

    def get_aggregated_data(self):
        """获取聚合统计数据"""
        if self.aggregated_data:
            try:
                return json.loads(self.aggregated_data)
            except:
                return {}
        return {}

    def set_aggregated_data(self, data):
        """设置聚合统计数据"""
        if data:
            self.aggregated_data = json.dumps(data, ensure_ascii=False)
        else:
            self.aggregated_data = None

    def get_strategic_insights(self):
        """获取战略洞察"""
        if self.strategic_insights:
            try:
                return json.loads(self.strategic_insights)
            except:
                return {}
        return {}

    def set_strategic_insights(self, data):
        """设置战略洞察"""
        if data:
            self.strategic_insights = json.dumps(data, ensure_ascii=False)
        else:
            self.strategic_insights = None

    def increment_view_count(self):
        """增加查看次数"""
        self.view_count += 1
        db.session.commit()

    def increment_download_count(self):
        """增加下载次数"""
        self.download_count += 1
        db.session.commit()

    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'task_id': self.task_id,
            'user_id': self.user_id,
            'report_content': self.report_content,
            'visualization_data': self.get_visualization_data(),
            'brand_analysis_results': self.get_brand_analysis_results(),
            'aggregated_data': self.get_aggregated_data(),  # 新增
            'strategic_insights': self.get_strategic_insights(),  # 新增
            'report_title': self.report_title,
            'report_type': self.report_type,
            'view_count': self.view_count,
            'download_count': self.download_count,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }


class CategorySourceDistribution(db.Model):
    """分类信源分布模型"""
    __tablename__ = 'geo_category_source_distributions'

    id = db.Column(db.Integer, primary_key=True)
    category = db.Column(db.String(128), nullable=False, index=True, unique=True)
    source_distribution = db.Column(db.Text, nullable=False)  # JSON格式存储信源分布数据
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    __table_args__ = (
        db.Index('idx_category', 'category'),
        db.Index('idx_created_at', 'created_at'),
        {'comment': '分类信源分布表'}
    )

    def get_source_distribution(self):
        """获取信源分布数据"""
        if self.source_distribution:
            try:
                return json.loads(self.source_distribution)
            except:
                return []
        return []

    def set_source_distribution(self, data):
        """设置信源分布数据"""
        if data:
            self.source_distribution = json.dumps(data, ensure_ascii=False)
        else:
            self.source_distribution = None

    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'category': self.category,
            'source_distribution': self.get_source_distribution(),
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }


class Article(db.Model):
    """文章模型（文章智能体生成的文章）"""
    __tablename__ = 'geo_articles'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('geo_users.id'), nullable=True, index=True)
    topic = db.Column(db.String(512), nullable=False, index=True)
    keywords = db.Column(db.Text)
    brand_name = db.Column(db.String(128))
    outline = db.Column(db.Text)  # 文章大纲
    article_content = db.Column(db.Text)  # 文章内容（初稿）
    final_article = db.Column(db.Text, nullable=False)  # 最终文章
    knowledge_bases = db.Column(db.Text)  # 知识库ID列表（JSON数组）
    images = db.Column(db.Text)  # 图片ID列表（JSON数组）
    deep_thinking = db.Column(db.Boolean, default=False)  # 深度思考模式
    ranking_mode = db.Column(db.Boolean, default=False)  # 榜单模式
    article_length = db.Column(db.Integer, default=0)  # 文章字数
    keyword_count = db.Column(db.Integer, default=0)  # 关键词在文章中出现的总次数
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # 关系
    user = db.relationship('User', backref='articles', lazy='joined')
    
    def get_knowledge_bases(self):
        """获取知识库ID列表"""
        if self.knowledge_bases:
            try:
                return json.loads(self.knowledge_bases)
            except:
                return []
        return []
    
    def set_knowledge_bases(self, kb_list):
        """设置知识库ID列表"""
        if kb_list:
            self.knowledge_bases = json.dumps(kb_list, ensure_ascii=False)
        else:
            self.knowledge_bases = None
    
    def get_images(self):
        """获取图片ID列表"""
        if self.images:
            try:
                return json.loads(self.images)
            except:
                return []
        return []
    
    def set_images(self, img_list):
        """设置图片ID列表"""
        if img_list:
            self.images = json.dumps(img_list, ensure_ascii=False)
        else:
            self.images = None
    
    def update_length(self):
        """更新文章字数"""
        if self.final_article:
            self.article_length = len(self.final_article)
        elif self.article_content:
            self.article_length = len(self.article_content)
        else:
            self.article_length = 0
    
    def update_keyword_count(self):
        """更新关键词出现次数"""
        if self.keywords and self.final_article:
            self.keyword_count = self.count_keyword_occurrences(self.keywords)
        else:
            self.keyword_count = 0
    
    def count_keyword_occurrences(self, keyword_text):
        """统计关键词在文章中的出现次数"""
        if not keyword_text or not self.final_article:
            return 0
        
        # 将关键词按逗号分割
        keywords = [k.strip() for k in keyword_text.split(',') if k.strip()]
        if not keywords:
            return 0
        
        # 统计每个关键词的出现次数
        total_count = 0
        article_text = self.final_article.lower()
        
        for keyword in keywords:
            keyword_lower = keyword.lower()
            # 使用简单的字符串计数（可以改进为更精确的匹配）
            count = article_text.count(keyword_lower)
            total_count += count
        
        return total_count
    
    def to_dict(self, include_content=False):
        """转换为字典"""
        from datetime import timezone, timedelta
        import pytz
        
        # 转换时区到中国时区（UTC+8）
        tz_beijing = pytz.timezone('Asia/Shanghai')
        
        created_at_str = None
        updated_at_str = None
        
        if self.created_at:
            # 如果数据库存储的是UTC时间，转换为北京时间
            if self.created_at.tzinfo is None:
                # 假设是UTC时间
                utc_time = pytz.utc.localize(self.created_at)
            else:
                utc_time = self.created_at.astimezone(pytz.utc)
            beijing_time = utc_time.astimezone(tz_beijing)
            created_at_str = beijing_time.strftime('%Y-%m-%d %H:%M:%S')
        
        if self.updated_at:
            if self.updated_at.tzinfo is None:
                utc_time = pytz.utc.localize(self.updated_at)
            else:
                utc_time = self.updated_at.astimezone(pytz.utc)
            beijing_time = utc_time.astimezone(tz_beijing)
            updated_at_str = beijing_time.strftime('%Y-%m-%d %H:%M:%S')
        
        result = {
            'id': self.id,
            'user_id': self.user_id,
            'topic': self.topic,
            'keywords': self.keywords,
            'brand_name': self.brand_name,
            'knowledge_bases': self.get_knowledge_bases(),
            'images': self.get_images(),
            'deep_thinking': self.deep_thinking,
            'ranking_mode': self.ranking_mode,
            'article_length': self.article_length,
            'keyword_count': self.keyword_count,  # 直接使用数据库中存储的值
            'created_at': created_at_str,
            'updated_at': updated_at_str
        }
        
        if include_content:
            result['outline'] = self.outline
            result['article_content'] = self.article_content
            result['final_article'] = self.final_article
        
        return result

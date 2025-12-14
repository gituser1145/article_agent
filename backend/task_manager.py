"""
任务管理器
新架构：主任务 + 子任务管理
"""
import uuid
import threading
import time
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
from sqlalchemy import and_, or_
from models import db, MainTask, SubTask, Report
from logger import logger


class TaskManager:
    """任务管理器 - 管理主任务和子任务的生命周期"""
    
    def __init__(self, app=None):
        """初始化任务管理器
        
        Args:
            app: Flask应用实例
        """
        self.app = app
        self.workers = []
        self.running = False
        self._lock = threading.Lock()
        
        if app:
            self.init_app(app)
    
    def init_app(self, app):
        """初始化Flask应用
        
        Args:
            app: Flask应用实例
        """
        self.app = app
        
        # 从配置中读取worker数量
        self.num_workers = app.config.get('NUM_WORKERS', 3)
        
        logger.info(f"TaskManager initialized with {self.num_workers} workers")
    
    def get_session(self):
        """获取数据库会话（上下文管理器）"""
        if not self.app:
            raise RuntimeError("Application not initialized")
        return self.app.app_context()
    
    # ==========================================
    # 主任务管理
    # ==========================================
    
    def create_task(self, user_id: int, keyword: str, keyword_category: str, my_brand: str,
                   competitor_brands: List[str], questions: List[str],
                   selected_models: List[str], task_data: Dict = None) -> str:
        """创建主任务和所有子任务
        
        Args:
            user_id: 用户ID
            keyword: 关键词
            keyword_category: 关键词品类
            my_brand: 我的品牌
            competitor_brands: 竞品品牌列表
            questions: 问题列表
            selected_models: 选择的模型列表
            task_data: 额外的任务数据
        
        Returns:
            str: 主任务ID
        """
        try:
            with self.get_session():
                # 1. 创建主任务
                task_id = str(uuid.uuid4())
                main_task = MainTask(
                    task_id=task_id,
                    user_id=user_id,
                    task_type='brand_analysis',
                    keyword=keyword,
                    keyword_category=keyword_category,
                    my_brand=my_brand,
                    status='pending',
                    total_subtasks=len(questions) * len(selected_models) + 2  # N×M 分析 + 1 聚合
                )
                
                # 设置JSON字段
                main_task.set_competitor_brands(competitor_brands)
                main_task.set_questions(questions)
                main_task.set_selected_models(selected_models)
                
                db.session.add(main_task)
                db.session.flush()
                
                logger.info(f"📋 创建主任务: {task_id}")
                logger.info(f"   关键词: {keyword}, 品牌: {my_brand}")
                logger.info(f"   问题数: {len(questions)}, 模型数: {len(selected_models)}")
                logger.info(f"   总子任务: {main_task.total_subtasks}")
                
                # 2. 创建分析子任务 (N × M)
                subtask_count = 0
                for question_index, question in enumerate(questions):
                    for model_name in selected_models:
                        subtask = SubTask(
                            subtask_id=str(uuid.uuid4()),
                            main_task_id=task_id,
                            task_type='analysis',
                            question=question,
                            question_index=question_index,
                            model_name=model_name,
                            status='pending'
                        )
                        db.session.add(subtask)
                        subtask_count += 1
                
                logger.info(f"   创建 {subtask_count} 个分析子任务")

                # 3. 创建品牌认知（海螺图）子任务 - 仅当 my_brand 存在时
                if my_brand and my_brand.strip():
                    perception_task = SubTask(
                        subtask_id=str(uuid.uuid4()),
                        main_task_id=task_id,
                        task_type='brand_perception',
                        model_name='Gemini', # 默认使用 Gemini
                        status='pending'
                    )
                    db.session.add(perception_task)
                    logger.info(f"   创建 1 个品牌认知子任务")

                # 4. 创建聚合子任务
                aggregation_task = SubTask(
                    subtask_id=str(uuid.uuid4()),
                    main_task_id=task_id,
                    task_type='aggregation',
                    status='pending'
                )
                db.session.add(aggregation_task)
                logger.info(f"   创建 1 个聚合子任务")
                
                db.session.commit()
                
                logger.info(f"✅ 主任务创建成功: {task_id}")
                return task_id
                
        except Exception as e:
            logger.error(f"❌ 创建主任务失败: {str(e)}", exc_info=True)
            if 'session' in locals():
                db.session.rollback()
            raise
    
    def get_main_task(self, task_id: str) -> Optional[Dict[str, Any]]:
        """获取主任务信息
        
        Args:
            task_id: 任务ID
        
        Returns:
            Optional[Dict[str, Any]]: 主任务信息字典
        """
        try:
            with self.get_session():
                task = MainTask.query.filter_by(task_id=task_id).first()
                if task:
                    return task.to_dict()
                return None
        except Exception as e:
            logger.error(f"获取主任务失败: {str(e)}")
            return None
    
    def get_main_task_with_subtasks(self, task_id: str) -> Optional[Dict[str, Any]]:
        """获取主任务及其所有子任务
        
        Args:
            task_id: 任务ID
        
        Returns:
            Optional[Dict[str, Any]]: 包含子任务的主任务信息
        """
        try:
            with self.get_session():
                task = MainTask.query.filter_by(task_id=task_id).first()
                if task:
                    return task.to_dict(include_subtasks=True)
                return None
        except Exception as e:
            logger.error(f"获取主任务失败: {str(e)}")
            return None
    
    def update_main_task_status(self, task_id: str, status: str,
                               progress: int = None, error_message: str = None) -> bool:
        """更新主任务状态
        
        Args:
            task_id: 任务ID
            status: 状态
            progress: 进度
            error_message: 错误信息
        
        Returns:
            bool: 是否更新成功
        """
        try:
            with self.get_session():
                task = MainTask.query.filter_by(task_id=task_id).first()
                if not task:
                    logger.warning(f"主任务不存在: {task_id}")
                    return False
                
                old_status = task.status
                task.status = status
                
                if progress is not None:
                    task.progress = progress
                
                if error_message:
                    task.error_message = error_message
                
                # 更新时间戳
                if status == 'processing' and not task.started_at:
                    task.started_at = datetime.utcnow()
                elif status in ['completed', 'failed', 'cancelled']:
                    task.completed_at = datetime.utcnow()
                
                db.session.commit()
                
                if old_status != status:
                    logger.info(f"📝 主任务状态更新: {task_id} {old_status} → {status}")
                
                return True
                
        except Exception as e:
            logger.error(f"更新主任务状态失败: {str(e)}")
            return False
    
    def recalculate_main_task_progress(self, task_id: str) -> bool:
        """重新计算主任务进度
        
        Args:
            task_id: 任务ID
        
        Returns:
            bool: 是否更新成功
        """
        try:
            with self.get_session():
                task = MainTask.query.filter_by(task_id=task_id).first()
                if not task:
                    return False
                
                # 统计子任务状态
                completed = SubTask.query.filter_by(
                    main_task_id=task_id,
                    status='completed'
                ).count()
                
                failed = SubTask.query.filter_by(
                    main_task_id=task_id,
                    status='failed'
                ).count()

                processing_subtasks_count = SubTask.query.filter_by(
                    main_task_id=task.task_id,
                    status='processing'
                ).count()

                pending_subtasks_count = SubTask.query.filter_by(
                    main_task_id=task.task_id,
                    status='pending'
                ).count()

                if processing_subtasks_count == 0 and pending_subtasks_count > 0:
                    if task.status not in ['completed', 'failed', 'cancelled']:
                        task.status = 'pending'

                task.completed_subtasks = completed
                task.failed_subtasks = failed
                task.progress = task.calculate_progress()
                
                db.session.commit()
                return True
                
        except Exception as e:
            logger.error(f"重新计算进度失败: {str(e)}")
            return False
    
    def get_task_list(self, user_id: int = None, status: str = None,
                     page: int = 1, page_size: int = 20) -> Dict[str, Any]:
        """获取任务列表
        
        Args:
            user_id: 用户ID（可选）
            status: 状态过滤（可选）
            page: 页码
            page_size: 每页大小
        
        Returns:
            Dict[str, Any]: 包含任务列表和分页信息的字典
        """
        try:
            with self.get_session():
                # 1. 检查并更新超时任务 (超过30分钟未完成)
                try:
                    timeout_threshold = datetime.utcnow() - timedelta(minutes=30)
                    stale_query = MainTask.query.filter(
                        MainTask.status.in_(['pending', 'processing']),
                        MainTask.created_at < timeout_threshold
                    )
                    
                    if user_id:
                        stale_query = stale_query.filter_by(user_id=user_id)
                        
                    stale_tasks = stale_query.all()
                    if stale_tasks:
                        for task in stale_tasks:
                            task.status = 'failed'
                            task.error_message = '任务超时（超过30分钟）'
                            task.completed_at = datetime.utcnow()
                            logger.warning(f"❌ 任务 {task.task_id} 超时被标记失败")
                        db.session.commit()
                except Exception as ex:
                    logger.error(f"检查超时任务失败: {str(ex)}")

                # 2. 获取任务列表
                query = MainTask.query
                
                if user_id:
                    query = query.filter_by(user_id=user_id)
                
                if status:
                    query = query.filter_by(status=status)
                
                # 按创建时间倒序
                query = query.order_by(MainTask.created_at.desc())
                
                # 分页
                pagination = query.paginate(
                    page=page,
                    per_page=page_size,
                    error_out=False
                )
                
                return {
                    'tasks': [task.to_dict() for task in pagination.items],
                    'total': pagination.total,
                    'page': page,
                    'page_size': page_size,
                    'total_pages': pagination.pages
                }
                
        except Exception as e:
            logger.error(f"获取任务列表失败: {str(e)}")
            return {
                'tasks': [],
                'total': 0,
                'page': page,
                'page_size': page_size,
                'total_pages': 0
            }
    
    # ==========================================
    # 子任务管理
    # ==========================================
    
    def get_subtasks(self, main_task_id: str, task_type: str = None,
                    status: str = None) -> List[Dict[str, Any]]:
        """获取子任务列表
        
        Args:
            main_task_id: 主任务ID
            task_type: 子任务类型（可选）
            status: 状态过滤（可选）
        
        Returns:
            List[Dict[str, Any]]: 子任务列表
        """
        try:
            with self.get_session():
                query = SubTask.query.filter_by(main_task_id=main_task_id)
                
                if task_type:
                    query = query.filter_by(task_type=task_type)
                
                if status:
                    query = query.filter_by(status=status)
                
                # 按创建时间排序
                query = query.order_by(SubTask.question_index, SubTask.id)
                
                subtasks = query.all()
                return [st.to_dict() for st in subtasks]
                
        except Exception as e:
            logger.error(f"获取子任务列表失败: {str(e)}")
            return []
    
    def get_subtask(self, subtask_id: str) -> Optional[Dict[str, Any]]:
        """获取单个子任务详情
        
        Args:
            subtask_id: 子任务ID
        
        Returns:
            Optional[Dict[str, Any]]: 子任务信息
        """
        try:
            with self.get_session():
                subtask = SubTask.query.filter_by(subtask_id=subtask_id).first()
                if subtask:
                    return subtask.to_dict()
                return None
        except Exception as e:
            logger.error(f"获取子任务失败: {str(e)}")
            return None
    
    def update_subtask_status(self, subtask_id: str, status: str,
                             result: Dict = None, error_message: str = None) -> bool:
        """更新子任务状态
        
        Args:
            subtask_id: 子任务ID
            status: 状态
            result: 执行结果
            error_message: 错误信息
        
        Returns:
            bool: 是否更新成功
        """
        try:
            with self.get_session():
                subtask = SubTask.query.filter_by(subtask_id=subtask_id).first()
                if not subtask:
                    logger.warning(f"子任务不存在: {subtask_id}")
                    return False
                
                old_status = subtask.status
                subtask.status = status
                
                if result:
                    subtask.set_result(result)
                
                if error_message:
                    subtask.error_message = error_message
                
                # 更新时间戳
                if status == 'processing' and not subtask.started_at:
                    subtask.started_at = datetime.utcnow()
                elif status in ['completed', 'failed']:
                    subtask.completed_at = datetime.utcnow()
                
                db.session.commit()
                
                # 更新主任务进度
                self.recalculate_main_task_progress(subtask.main_task_id)
                
                return True
                
        except Exception as e:
            logger.error(f"更新子任务状态失败: {str(e)}")
            return False
    
    def get_pending_analysis_tasks(self, limit: int = 10) -> List[Dict[str, Any]]:
        """获取待处理的分析子任务（带锁，避免重复获取）
        
        Args:
            limit: 最多获取数量
        
        Returns:
            List[Dict]: 子任务信息字典列表
        """
        try:
            with self.get_session():
                # 使用锁查询，立即将状态改为processing，避免被其他Worker获取
                subtasks = SubTask.query.filter_by(
                    task_type='analysis',
                    status='pending'
                ).limit(limit).with_for_update(skip_locked=True).all()
                
                # 立即标记为processing
                for subtask in subtasks:
                    subtask.status = 'processing'
                    subtask.started_at = datetime.utcnow()
                
                # 转换为字典，避免session关闭后无法访问属性
                task_dicts = []
                for subtask in subtasks:
                    task_dicts.append({
                        'subtask_id': subtask.subtask_id,
                        'main_task_id': subtask.main_task_id,
                        'question': subtask.question,
                        'question_index': subtask.question_index,
                        'model_name': subtask.model_name
                    })
                
                if subtasks:
                    db.session.commit()
                    logger.debug(f"获取并锁定 {len(subtasks)} 个待处理任务")
                
                return task_dicts
                
        except Exception as e:
            logger.error(f"获取待处理子任务失败: {str(e)}")
            if 'session' in locals():
                db.session.rollback()
            return []

    def get_pending_category_tasks(self, limit: int = 10) -> List[Dict[str, Any]]:
        """获取待处理的分析子任务（带锁，避免重复获取）

        Args:
            limit: 最多获取数量

        Returns:
            List[Dict]: 子任务信息字典列表
        """
        try:
            with self.get_session():
                # 使用锁查询，立即将状态改为processing，避免被其他Worker获取
                subtasks = SubTask.query.filter_by(
                    task_type='category',
                    status='pending'
                ).limit(limit).with_for_update(skip_locked=True).all()

                # 立即标记为processing
                for subtask in subtasks:
                    subtask.status = 'processing'
                    subtask.started_at = datetime.utcnow()

                # 转换为字典，避免session关闭后无法访问属性
                task_dicts = []
                for subtask in subtasks:
                    task_dicts.append({
                        'subtask_id': subtask.subtask_id,
                        'main_task_id': subtask.main_task_id,
                    })

                if subtasks:
                    db.session.commit()
                    logger.debug(f"获取并锁定 {len(subtasks)} 个待处理任务")

                return task_dicts

        except Exception as e:
            logger.error(f"获取待处理子任务失败: {str(e)}")
            if 'session' in locals():
                db.session.rollback()
            return []


    def get_pending_brand_perception_tasks(self, limit: int = 10) -> List[Dict[str, Any]]:
        """获取待处理的品牌认知子任务（带锁）"""
        try:
            with self.get_session():
                subtasks = SubTask.query.filter_by(
                    task_type='brand_perception',
                    status='pending'
                ).limit(limit).with_for_update(skip_locked=True).all()
                
                for subtask in subtasks:
                    subtask.status = 'processing'
                    subtask.started_at = datetime.utcnow()
                
                task_dicts = []
                for subtask in subtasks:
                    task_dicts.append({
                        'subtask_id': subtask.subtask_id,
                        'main_task_id': subtask.main_task_id,
                        'model_name': subtask.model_name
                    })
                
                if subtasks:
                    db.session.commit()
                    logger.debug(f"获取并锁定 {len(subtasks)} 个品牌认知任务")
                
                return task_dicts
        except Exception as e:
            logger.error(f"获取品牌认知任务失败: {str(e)}")
            if 'session' in locals():
                db.session.rollback()
            return []

    def get_ready_aggregation_tasks(self) -> List[str]:
        """获取准备好进行聚合的主任务ID列表
        
        Returns:
            List[str]: 主任务ID列表
        """
        try:
            with self.get_session():
                # 查找所有分析子任务都完成的主任务
                # subquery = db.session.query(SubTask.main_task_id).filter(
                #     SubTask.task_type == 'analysis',
                #     SubTask.status.in_(['pending', 'processing'])
                # ).group_by(SubTask.main_task_id)

                subquery = db.session.query(SubTask.main_task_id).filter(
                    SubTask.task_type.in_(['analysis', 'category', 'brand_perception']), # 包括 brand_perception
                    SubTask.status.in_(['pending', 'processing'])
                ).group_by(SubTask.main_task_id)

                # 查找聚合任务为pending的主任务（排除已经有分析任务pending/processing的）
                ready_tasks = db.session.query(SubTask.main_task_id).filter(
                    SubTask.task_type == 'aggregation',
                    SubTask.status == 'pending',
                    ~SubTask.main_task_id.in_(subquery)
                ).distinct().all()

                return [task[0] for task in ready_tasks]
                
        except Exception as e:
            logger.error(f"获取准备聚合的任务失败: {str(e)}")
            return []
    
    def retry_subtask(self, subtask_id: str) -> bool:
        """重试失败的子任务
        
        Args:
            subtask_id: 子任务ID
        
        Returns:
            bool: 是否成功
        """
        try:
            with self.get_session():
                subtask = SubTask.query.filter_by(subtask_id=subtask_id).first()
                if not subtask:
                    return False
                
                subtask.status = 'pending'
                subtask.retry_count += 1
                subtask.error_message = None
                subtask.started_at = None
                subtask.completed_at = None
                
                db.session.commit()
                
                logger.info(f"🔄 子任务重试: {subtask_id} (第{subtask.retry_count}次)")
                return True
                
        except Exception as e:
            logger.error(f"重试子任务失败: {str(e)}")
            return False
    
    # ==========================================
    # 报告管理
    # ==========================================
    
    def save_report(self, task_id: str, user_id: int, report_content: str,
                   visualization_data: Dict, brand_analysis_results: Dict = None,
                   aggregated_data: Dict = None, strategic_insights: Dict = None) -> bool:
        """保存报告
        
        Args:
            task_id: 任务ID
            user_id: 用户ID
            report_content: 报告内容
            visualization_data: 可视化数据
            brand_analysis_results: 品牌分析详情
            aggregated_data: 聚合统计数据
            strategic_insights: 战略洞察
        
        Returns:
            bool: 是否成功
        """
        try:
            with self.get_session():
                # 检查是否已存在报告
                report = Report.query.filter_by(task_id=task_id).first()
                
                if report:
                    # 更新现有报告
                    report.report_content = report_content
                    report.set_visualization_data(visualization_data)
                    if brand_analysis_results:
                        report.set_brand_analysis_results(brand_analysis_results)
                    if aggregated_data:
                        report.set_aggregated_data(aggregated_data)
                    if strategic_insights:
                        report.set_strategic_insights(strategic_insights)
                    logger.info(f"📄 更新报告: {task_id}")
                else:
                    # 创建新报告
                    report = Report(
                        task_id=task_id,
                        user_id=user_id,
                        report_content=report_content,
                        report_title=f"GEO-STREAM分析报告",
                        report_type='geo_stream'
                    )
                    report.set_visualization_data(visualization_data)
                    if brand_analysis_results:
                        report.set_brand_analysis_results(brand_analysis_results)
                    if aggregated_data:
                        report.set_aggregated_data(aggregated_data)
                    if strategic_insights:
                        report.set_strategic_insights(strategic_insights)
                    db.session.add(report)
                    logger.info(f"📄 创建报告: {task_id}")
                
                db.session.commit()
                return True
                
        except KeyError as e:
            logger.error(f"保存报告失败 - KeyError: {str(e)}", exc_info=True)
            logger.error(f"task_id参数: {task_id}, user_id参数: {user_id}")
            logger.error(f"aggregated_data类型: {type(aggregated_data)}, strategic_insights类型: {type(strategic_insights)}")
            return False
        except Exception as e:
            logger.error(f"保存报告失败: {str(e)}", exc_info=True)
            return False
    
    def get_report(self, task_id: str) -> Optional[Dict[str, Any]]:
        """获取报告
        
        Args:
            task_id: 任务ID
        
        Returns:
            Optional[Dict[str, Any]]: 报告信息
        """
        try:
            with self.get_session():
                report = Report.query.filter_by(task_id=task_id).first()
                if report:
                    return report.to_dict()
                return None
        except Exception as e:
            logger.error(f"获取报告失败: {str(e)}")
            return None
    
    # ==========================================
    # Worker管理
    # ==========================================
    
    def start_workers(self, num_workers=None):
        """启动Worker线程
        
        Args:
            num_workers: Worker数量（可选，默认使用配置中的值）
        """
        if self.running:
            logger.warning("Workers already running")
            return
        
        # 如果传入了num_workers参数，使用它；否则使用配置的值
        if num_workers is not None:
            self.num_workers = num_workers
        
        self.running = True
        
        # 导入task_processor（避免循环导入）
        from task_processor import worker_loop
        
        for i in range(self.num_workers):
            worker = threading.Thread(
                target=worker_loop,
                args=(self, i),
                name=f"Worker-{i}",
                daemon=True
            )
            worker.start()
            self.workers.append(worker)
            logger.info(f"🚀 启动Worker线程: Worker-{i}")
        
        logger.info(f"✅ {self.num_workers}个Worker线程已启动")
    
    def stop_workers(self):
        """停止Worker线程"""
        self.running = False
        logger.info("停止Worker线程...")
        
        # 等待所有worker完成
        for worker in self.workers:
            if worker.is_alive():
                worker.join(timeout=5)
        
        self.workers.clear()
        logger.info("✅ Worker线程已停止")


# 全局任务管理器实例
task_manager = TaskManager()

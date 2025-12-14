"""
任务处理器 - 新架构
处理分析子任务和聚合子任务
"""
import asyncio
import time
import random
from typing import Dict, Any, List, Optional
from collections import defaultdict

from logger import logger
from llm_service import llm_service
from models import db, MainTask, SubTask, CategorySourceDistribution
from config import Config


def worker_loop(task_manager, worker_id: int):
    """Worker主循环 - 处理子任务

    Args:
        task_manager: 任务管理器实例
        worker_id: Worker ID
    """
    logger.info(f"🔷 Worker-{worker_id} 启动")

    while task_manager.running:
        try:
            # 1. 获取待处理的分析子任务
            analysis_tasks = task_manager.get_pending_analysis_tasks(limit=Config.MAX_CONCURRENT_TASKS)

            if analysis_tasks:
                logger.info(f"🔷 Worker-{worker_id} 获取到 {len(analysis_tasks)} 个分析任务")
                # 异步处理
                asyncio.run(process_analysis_tasks_batch(task_manager, analysis_tasks, worker_id))

            # 2. 获取待处理的品牌认知子任务
            perception_tasks = task_manager.get_pending_brand_perception_tasks(limit=Config.MAX_CONCURRENT_TASKS)
            if perception_tasks:
                logger.info(f"🔷 Worker-{worker_id} 获取到 {len(perception_tasks)} 个品牌认知任务")
                asyncio.run(process_brand_perception_tasks_batch(task_manager, perception_tasks, worker_id))


            # 3. 检查是否有准备好聚合的主任务
            ready_main_tasks = task_manager.get_ready_aggregation_tasks()

            for main_task_id in ready_main_tasks:
                logger.info(f"🔷 Worker-{worker_id} 处理聚合任务: {main_task_id}")
                asyncio.run(process_aggregation_task(task_manager, main_task_id))

            # 4. 如果没有任务，休眠一下
            if not analysis_tasks and not ready_main_tasks:
                time.sleep(1)

        except Exception as e:
            logger.error(f"❌ Worker-{worker_id} 发生错误: {str(e)}", exc_info=True)
            time.sleep(2)

    logger.info(f"🔷 Worker-{worker_id} 停止")


async def process_analysis_tasks_batch(task_manager, subtasks: List[Dict[str, Any]], worker_id: int):
    """批量处理分析子任务（并发）

    Args:
        task_manager: 任务管理器
        subtasks: 子任务字典列表
        worker_id: Worker ID
    """
    logger.info(f"⚡ Worker-{worker_id} 开始批量处理 {len(subtasks)} 个子任务")

    tasks = []
    for subtask in subtasks:
        logger.debug(f"  添加子任务: Q{subtask['question_index']+1} [{subtask['model_name']}]")
        tasks.append(process_analysis_task(task_manager, subtask, worker_id))

    # 并发执行
    results = await asyncio.gather(*tasks, return_exceptions=True)

    # 检查是否有异常
    errors = [r for r in results if isinstance(r, Exception)]
    if errors:
        logger.error(f"❌ Worker-{worker_id} 批量处理中有 {len(errors)} 个任务失败")
        for i, err in enumerate(errors):
            logger.error(f"  错误 {i+1}: {str(err)}", exc_info=err)

    logger.info(f"✅ Worker-{worker_id} 批量处理完成")


async def process_analysis_task(task_manager, subtask: Dict[str, Any], worker_id: int):
    """处理单个分析子任务

    Args:
        task_manager: 任务管理器
        subtask: 子任务字典
        worker_id: Worker ID
    """
    subtask_id = subtask['subtask_id']
    main_task_id = subtask['main_task_id']

    try:
        # 1. 更新子任务状态已经在get_pending_analysis_tasks中标记为processing了
        # 无需再次更新状态

        logger.info(f"⚡ Worker-{worker_id} 开始分析: Q{subtask['question_index']+1} [{subtask['model_name']}]")

        # 2. 获取主任务信息并更新主任务状态
        with task_manager.get_session():
            main_task = MainTask.query.filter_by(task_id=main_task_id).first()
            if not main_task:
                raise Exception(f"主任务不存在: {main_task_id}")
            if main_task.status == 'pending':
                task_manager.update_main_task_status(main_task.task_id, 'processing')

            my_brand = main_task.my_brand
            competitor_brands = main_task.get_competitor_brands()

        # 3. 调用LLM进行品牌分析
        start_time = time.time()

        result = await llm_service.analyze_brand(
            subtask['model_name'],
            subtask['question'],
            {},
            my_brand,
            competitor_brands
        )

        duration = round(time.time() - start_time, 2)

        # 4. 保存结果
        task_manager.update_subtask_status(
            subtask_id,
            'completed',
            result=result
        )

        logger.info(f"✅ Worker-{worker_id} 完成分析: Q{subtask['question_index']+1} [{subtask['model_name']}] ({duration}s)")

    except Exception as e:
        logger.error(f"❌ Worker-{worker_id} 分析失败: Q{subtask['question_index']+1} [{subtask['model_name']}] - {str(e)}")

        # 保存错误信息
        task_manager.update_subtask_status(
            subtask_id,
            'failed',
            error_message=str(e)
        )

        # 获取当前重试次数
        with task_manager.get_session():
            from models import SubTask
            st = SubTask.query.filter_by(subtask_id=subtask_id).first()
            retry_count = st.retry_count if st else 3

        # 如果重试次数小于3，自动重试
        if retry_count < 3:
            logger.info(f"🔄 自动重试子任务: {subtask_id}")
            task_manager.retry_subtask(subtask_id)


async def process_brand_perception_tasks_batch(task_manager, subtasks: List[Dict[str, Any]], worker_id: int):
    """批量处理品牌认知任务"""
    logger.info(f"⚡ Worker-{worker_id} 开始批量处理 {len(subtasks)} 个品牌认知任务")
    tasks = []
    for subtask in subtasks:
        tasks.append(process_brand_perception_task(task_manager, subtask, worker_id))
    
    results = await asyncio.gather(*tasks, return_exceptions=True)
    
    errors = [r for r in results if isinstance(r, Exception)]
    if errors:
        logger.error(f"❌ Worker-{worker_id} 品牌认知任务批量处理中有 {len(errors)} 个失败")
    
    logger.info(f"✅ Worker-{worker_id} 品牌认知任务批量处理完成")


async def process_brand_perception_task(task_manager, subtask: Dict[str, Any], worker_id: int):
    """处理单个品牌认知任务"""
    subtask_id = subtask['subtask_id']
    main_task_id = subtask['main_task_id']
    
    try:
        logger.info(f"⚡ Worker-{worker_id} 开始生成品牌认知图谱: {subtask_id}")
        
        with task_manager.get_session():
            main_task = MainTask.query.filter_by(task_id=main_task_id).first()
            if not main_task:
                raise Exception(f"主任务不存在: {main_task_id}")
            my_brand = main_task.my_brand
            
        if not my_brand:
            logger.warning(f"任务 {main_task_id} 没有 my_brand，跳过品牌认知生成")
            task_manager.update_subtask_status(subtask_id, 'completed', result=[])
            return

        start_time = time.time()
        result = await llm_service.generate_brand_perception(my_brand)
        duration = round(time.time() - start_time, 2)
        
        task_manager.update_subtask_status(
            subtask_id,
            'completed',
            result={'perception_data': result}
        )
        logger.info(f"✅ Worker-{worker_id} 完成品牌认知生成 ({duration}s)")
        
    except Exception as e:
        logger.error(f"❌ Worker-{worker_id} 品牌认知生成失败: {str(e)}")
        task_manager.update_subtask_status(subtask_id, 'failed', error_message=str(e))
        # 自动重试逻辑...
        with task_manager.get_session():
            from models import SubTask
            st = SubTask.query.filter_by(subtask_id=subtask_id).first()
            retry_count = st.retry_count if st else 3
            
        if retry_count < 3:
            logger.info(f"🔄 自动重试子任务: {subtask_id}")
            task_manager.retry_subtask(subtask_id)


async def process_aggregation_task(task_manager, main_task_id: str):
    """处理聚合任务

    Args:
        task_manager: 任务管理器
        main_task_id: 主任务ID
    """
    try:
        logger.info(f"📊 开始聚合任务: {main_task_id}")

        # 1. 获取聚合子任务
        with task_manager.get_session():
            agg_subtask = SubTask.query.filter_by(
                main_task_id=main_task_id,
                task_type='aggregation'
            ).first()

            if not agg_subtask:
                logger.error(f"聚合子任务不存在: {main_task_id}")
                return

            # 检查是否已经在处理或完成
            if agg_subtask.status in ['processing', 'completed']:
                logger.info(f"聚合任务已在处理或完成: {main_task_id}")
                return

            agg_subtask_id = agg_subtask.subtask_id

        # 2. 更新状态
        task_manager.update_subtask_status(agg_subtask_id, 'processing')
        task_manager.update_main_task_status(main_task_id, 'processing', 80)

        # 3. 获取主任务信息
        with task_manager.get_session():
            main_task = MainTask.query.filter_by(task_id=main_task_id).first()
            if not main_task:
                raise Exception(f"主任务不存在: {main_task_id}")

            questions = main_task.get_questions()
            models = main_task.get_selected_models()
            keyword_category = main_task.keyword_category
            my_brand = main_task.my_brand
            competitor_brands = main_task.get_competitor_brands()
            user_id = main_task.user_id

        # 4. 查询所有已完成的分析子任务
        analysis_subtasks = task_manager.get_subtasks(
            main_task_id,
            task_type='analysis',
            status='completed'
        )

        if not analysis_subtasks:
            raise Exception("没有已完成的分析子任务")

        logger.info(f"📈 找到 {len(analysis_subtasks)} 个已完成的分析结果")

        # 5. 组织品牌分析数据
        brand_analysis_results = {}
        for subtask_data in analysis_subtasks:
            question = subtask_data['question']
            model = subtask_data['model_name']
            result = subtask_data['result']
            
            if question not in brand_analysis_results:
                brand_analysis_results[question] = {}
            
            brand_analysis_results[question][model] = result

        # 5.1 获取品牌认知数据（海螺图）
        perception_subtasks = task_manager.get_subtasks(
            main_task_id,
            task_type='brand_perception',
            status='completed'
        )
        brand_perception_data = []
        if perception_subtasks:
            # 应该只有一个
            res = perception_subtasks[0].get('result', {})
            brand_perception_data = res.get('perception_data', [])
            logger.info(f"📈 获取到品牌认知数据: {len(brand_perception_data)} 条")

        category = keyword_category
        with task_manager.get_session():
            category_source = CategorySourceDistribution.query.filter_by(category=category).first()

        source_distribution = []
        if category_source:
            source_distribution = category_source.get_source_distribution()
        else:
            logger.warning(f"CategorySourceDistribution not found for category: {category}")
            # Provide a default distribution if not found
            # source_distribution = [
            #     {"name": "综合搜索", "value": 100}
            # ]
            source_distribution = None
        logger.info(f"source_distribution: {source_distribution}")

        # 6. 聚合统计数据（固定计算逻辑）
        logger.info(f"📊 聚合统计数据...")
        aggregated_data = aggregate_statistics(
            analysis_subtasks,
            my_brand,
            competitor_brands
        )

        # 7. 生成战略洞察（LLM生成）
        logger.info(f"🎯 生成战略洞察...")
        for attempt in range(3):
            try:
                strategic_insights = await asyncio.wait_for(
                    llm_service.generate_strategic_insights(
                        aggregated_data,
                        my_brand,
                        competitor_brands
                    ),
                    timeout=180
                )
                break
            except asyncio.TimeoutError:
                logger.warning(f"⚠️ 战略洞察生成超时 ({180}秒)，第 {attempt + 1} 次重试: {main_task_id}")
                if attempt == 3 - 1:
                    raise RuntimeError("战略洞察任务超时重试超过3次")


        # 8. 生成可视化数据（兼容旧版，保留）
        logger.info(f"📊 生成可视化数据...")
        visualization_data = generate_visualization_data(
            brand_analysis_results,
            questions,
            models,
            my_brand,
            competitor_brands,
            category,
            source_distribution,
            user_id=user_id
        )
        
        # 将品牌认知数据添加到可视化数据中
        visualization_data['brand_perception'] = brand_perception_data

        # 9. 生成大模型Summary
        logger.info(f"🎯 生成大模型Summary...")
        summary_result = await llm_service.generate_llm_summary(
            aggregated_data,
            visualization_data,
            brand_analysis_results,
            strategic_insights,
            my_brand,
            competitor_brands,
            questions,
            models
        )

        visualization_data['report_summary'] = summary_result

        # 10. 生成最终报告（使用新的数据结构）
        logger.info(f"📝 生成GEO-STREAM报告...")
        for attempt in range(3):
            try:
                report_content = await asyncio.wait_for(
                    llm_service.generate_geo_report(
                        brand_analysis_results,
                        visualization_data,
                        my_brand,
                        competitor_brands,
                        questions,
                        models
                    ),
                    timeout=180
                )
                break
            except asyncio.TimeoutError:
                logger.warning(f"⚠️ 报告生成生成超时 ({180}秒)，第 {attempt + 1} 次重试: {main_task_id}")
                if attempt == 3 - 1:
                    raise RuntimeError("报告生成任务超时重试超过3次")

        # 11 生成导出报告中的分析内容
        logger.info(f"生成导出报告分析内容")
        for attempt in range(3):
            try:
                report_analysis = await asyncio.wait_for(
                    llm_service.generate_report_analysis(
                        aggregated_data,
                        visualization_data,
                        my_brand,
                        competitor_brands,
                        questions,
                    ),
                    timeout=180
                )
                aggregated_data["report_analysis"] = report_analysis
                break
            except asyncio.TimeoutError:
                logger.warning(f"⚠️ 导出报告分析生成超时 ({180}秒)，第 {attempt + 1} 次重试: {main_task_id}")
                if attempt == 3 - 1:
                    raise RuntimeError("报告生成任务超时重试超过3次")

        # 12. 保存报告（包含所有数据）
        logger.info(f"💾 保存报告到数据库...")
        success = task_manager.save_report(
            main_task_id,
            user_id,
            report_content,
            visualization_data,
            brand_analysis_results,
            aggregated_data,  # 新增：聚合统计数据
            strategic_insights  # 新增：战略洞察
        )

        if not success:
            raise Exception("保存报告失败")

        # 13. 更新子任务状态
        task_manager.update_subtask_status(agg_subtask_id, 'completed')

        # 14. 更新主任务状态
        task_manager.update_main_task_status(main_task_id, 'completed', 100)

        logger.info(f"🎉 聚合任务完成: {main_task_id}")

    except Exception as e:
        logger.error(f"❌ 聚合任务失败 {main_task_id}: {str(e)}", exc_info=True)

        # 更新子任务状态
        if 'agg_subtask_id' in locals():
            task_manager.update_subtask_status(
                agg_subtask_id,
                'failed',
                error_message=str(e)
            )

        # 更新主任务状态
        task_manager.update_main_task_status(
            main_task_id,
            'failed',
            error_message=str(e)
        )


def aggregate_statistics(subtask_results: List[Dict], my_brand: str,
                        competitor_brands: List[str]) -> Dict[str, Any]:
    """纯计算逻辑，基于子任务结果汇总统计数据

    Args:
        subtask_results: 所有已完成的子任务结果列表
        my_brand: 我的品牌
        competitor_brands: 竞品品牌列表

    Returns:
        Dict: 聚合后的统计数据
    """
    from collections import Counter
    import numpy as np

    logger.info("📊 开始聚合统计数据...")

    # 1. 品牌总提及次数（所有问题×所有模型的总和）
    brand_mentions_total = Counter()
    for result in subtask_results:
        result_data = result.get('result', {})
        mentions = result_data.get('brand_mentions', [])
        if isinstance(mentions, list):
            brand_mentions_total.update(mentions)
        elif isinstance(mentions, dict):
            brand_mentions_total.update(mentions)

    # 2. 品牌情感汇总（加权平均）
    brand_sentiment_data = defaultdict(lambda: {'positive': 0, 'negative': 0, 'neutral': 0, 'scores': []})
    for result in subtask_results:
        result_data = result.get('result', {})
        sentiments = result_data.get('sentiment_analysis', {})
        for brand, sentiment in sentiments.items():
            brand_sentiment_data[brand]['positive'] += sentiment.get('positive', 0)
            brand_sentiment_data[brand]['negative'] += sentiment.get('negative', 0)
            brand_sentiment_data[brand]['neutral'] += sentiment.get('neutral', 0)
            if 'sentiment_score' in sentiment or 'score' in sentiment:
                brand_sentiment_data[brand]['scores'].append(sentiment.get('sentiment_score', sentiment.get('score', 0)))

    brand_sentiment_avg = {}
    for brand, data in brand_sentiment_data.items():
        brand_sentiment_avg[brand] = {
            'positive': data['positive'],
            'negative': data['negative'],
            'neutral': data['neutral'],
            'score': round(np.mean(data['scores']), 1) if data['scores'] else 0,
            'total_evaluations': len(data['scores'])
        }

    # 3. GEO-STREAM五维平均分
    brand_geo_scores = defaultdict(lambda: {'S': [], 'T': [], 'R': [], 'E': [], 'A': []})
    for result in subtask_results:
        result_data = result.get('result', {})
        performances = result_data.get('brand_performance', {})
        for brand, performance in performances.items():
            geo_scores = performance.get('geo_stream_scores', {})
            brand_geo_scores[brand]['S'].append(geo_scores.get('semantic_structuring_index', 0))
            brand_geo_scores[brand]['T'].append(geo_scores.get('time_relevance_coefficient', 0))
            brand_geo_scores[brand]['R'].append(geo_scores.get('reliable_source_validation', 0))
            brand_geo_scores[brand]['E'].append(geo_scores.get('user_resonance_index', 0))
            brand_geo_scores[brand]['A'].append(geo_scores.get('content_consistency_score', 0))

    brand_geo_avg = {}
    for brand, scores in brand_geo_scores.items():
        brand_geo_avg[brand] = {
            'S': round(np.mean(scores['S']), 1) if scores['S'] else 0,
            'T': round(np.mean(scores['T']), 1) if scores['T'] else 0,
            'R': round(np.mean(scores['R']), 1) if scores['R'] else 0,
            'E': round(np.mean(scores['E']), 1) if scores['E'] else 0,
            'A': round(np.mean(scores['A']), 1) if scores['A'] else 0
        }
        # 计算总分
        brand_geo_avg[brand]['total'] = round(np.mean([
            brand_geo_avg[brand]['S'],
            brand_geo_avg[brand]['T'],
            brand_geo_avg[brand]['R'],
            brand_geo_avg[brand]['E'],
            brand_geo_avg[brand]['A']
        ]), 1)

    # 4. 品牌市场份额（基于提及次数）
    total_mentions = sum(brand_mentions_total.values())
    my_brand_mentions = brand_mentions_total.get(my_brand, 0)
    brand_market_share = {
        brand: round(count / total_mentions * 100, 1) if total_mentions > 0 else 0
        for brand, count in brand_mentions_total.items()
    }

    # 5. 模型一致性（计算标准差，越小越一致）
    model_consistency_scores = []
    for brand in brand_mentions_total.keys():
        brand_scores = []
        for result in subtask_results:
            result_data = result.get('result', {})
            sentiments = result_data.get('sentiment_analysis', {})
            if brand in sentiments:
                brand_scores.append(sentiments[brand].get('sentiment_score', sentiments[brand].get('score', 0)))
        if len(brand_scores) > 1:
            std = np.std(brand_scores)
            # 转换为一致性分数（标准差越小，一致性越高）
            consistency = max(0, 100 - std)
            model_consistency_scores.append(consistency)

    model_consistency = round(np.mean(model_consistency_scores), 1) if model_consistency_scores else 0

    # 6. 收集优势和劣势
    brand_advantages = defaultdict(list)
    brand_weaknesses = defaultdict(list)
    for result in subtask_results:
        result_data = result.get('result', {})
        performances = result_data.get('brand_performance', {})
        for brand, performance in performances.items():
            brand_advantages[brand].extend(performance.get('competitive_advantage', []))
            brand_weaknesses[brand].extend(performance.get('weaknesses', []))

    # 去重并保留前3个最常见的
    brand_attributes = {}
    for brand in brand_mentions_total.keys():
        adv_counter = Counter(brand_advantages[brand])
        weak_counter = Counter(brand_weaknesses[brand])
        brand_attributes[brand] = {
            'advantages': [item for item, count in adv_counter.most_common(3)],
            'weaknesses': [item for item, count in weak_counter.most_common(3)]
        }

    # 7. 识别市场领导者和新兴品牌
    # 领导者：提及次数最多 + GEO-STREAM总分最高
    if brand_mentions_total:
        leader_by_mentions = brand_mentions_total.most_common(1)[0][0]
        leader_by_score = max(brand_geo_avg.items(), key=lambda x: x[1]['total'])[0] if brand_geo_avg else leader_by_mentions
        market_leader = leader_by_mentions if leader_by_mentions == leader_by_score else leader_by_score

        # 新兴品牌：GEO-STREAM评分高但提及次数不是最多的
        rising_candidates = [(brand, data['total']) for brand, data in brand_geo_avg.items()
                            if brand != market_leader and data['total'] > 70]
        rising_star = max(rising_candidates, key=lambda x: x[1])[0] if rising_candidates else ''
    else:
        market_leader = my_brand if my_brand else ''
        rising_star = competitor_brands[0] if competitor_brands else ''

    # 8. 所有我的品牌的大模型回复
    brand_question_answers = {}
    for result in subtask_results:
        result_data = result.get('result', {})
        model_name = result.get('model_name', '')
        answer = result_data.get('origin_answer', '')
        if model_name not in brand_question_answers:
            brand_question_answers[model_name] = []
        brand_question_answers[model_name].append(answer)


    if brand_geo_avg:
        all_scores = {'S': [], 'T': [], 'R': [], 'E': [], 'A': []}
        for brand, scores in brand_geo_avg.items():
            all_scores['S'].append(scores['S'])
            all_scores['T'].append(scores['T'])
            all_scores['R'].append(scores['R'])
            all_scores['E'].append(scores['E'])
            all_scores['A'].append(scores['A'])
        
        industry_avg_geo_scores = {
            'S': round(np.mean(all_scores['S']), 1) if all_scores['S'] else 0,
            'T': round(np.mean(all_scores['T']), 1) if all_scores['T'] else 0,
            'R': round(np.mean(all_scores['R']), 1) if all_scores['R'] else 0,
            'E': round(np.mean(all_scores['E']), 1) if all_scores['E'] else 0,
            'A': round(np.mean(all_scores['A']), 1) if all_scores['A'] else 0
        }
        industry_avg_geo_scores['total'] = round(np.mean([
            industry_avg_geo_scores['S'],
            industry_avg_geo_scores['T'],
            industry_avg_geo_scores['R'],
            industry_avg_geo_scores['E'],
            industry_avg_geo_scores['A']
        ]), 1)
    else:
        industry_avg_geo_scores = {'S': 0, 'T': 0, 'R': 0, 'E': 0, 'A': 0, 'total': 0}

    # 构建最终结果
    aggregated_data = {
        'brand_mentions_total': dict(brand_mentions_total),
        'brand_sentiment_avg': brand_sentiment_avg,
        'brand_geo_scores': brand_geo_avg,
        'industry_avg_geo_scores': industry_avg_geo_scores,  # 添加行业平均值
        'brand_market_share': brand_market_share,
        'brand_attributes': brand_attributes,
        'market_position': {
            'leader': market_leader,
            'rising_star': rising_star
        },
        'statistics': {
            'total_mentions': total_mentions,
            'analyzed_questions': len(set(r.get('question', '') for r in subtask_results)),
            'analyzed_models': len(set(r.get('model_name', '') for r in subtask_results)),
            'model_consistency': model_consistency,
            'brands_analyzed': len(brand_mentions_total),
            'my_brand': my_brand,  # 添加我的品牌
            'competitor_brands': competitor_brands if competitor_brands else [],  # 添加竞品品牌
            'my_brand_mentions': my_brand_mentions
        },
        "brand_question_answers": brand_question_answers,
    }

    logger.info(f"✅ 聚合统计完成: {len(brand_mentions_total)}个品牌, 总提及{total_mentions}次")
    return aggregated_data


def generate_visualization_data(brand_analysis_results: Dict[str, Any],
                               questions: List[str], selected_models: List[str],
                               my_brand: str, competitor_brands: List[str], category: str, source_distribution: Optional[List[dict]], user_id: Optional[int] = None) -> Dict[str, Any]:
    """生成可视化数据

    Args:
        brand_analysis_results: 品牌分析结果
        questions: 问题列表
        selected_models: 选择的模型列表
        my_brand: 我的品牌
        competitor_brands: 竞品品牌列表

    Returns:
        Dict[str, Any]: 可视化数据
    """
    logger.info("📊 开始生成可视化数据...")

    # 按模型维度处理品牌统计数据
    model_statistics = {}

    # 检查用户是否为管理员
    is_admin = False
    if user_id:
        try:
            from models import User
            # 尝试从task_manager获取应用上下文
            from task_manager import task_manager
            if task_manager and task_manager.app:
                with task_manager.get_session():
                    user = User.query.get(user_id)
                    if user and user.is_admin:
                        is_admin = True
                        logger.info(f"检测到管理员用户 {user.username}，允许使用Gemini模型")
        except Exception as e:
            logger.warning(f"检查管理员权限失败: {str(e)}")
    
    # 统计每个模型对 my_brand 的提及次数
    # 如果不是管理员，排除Gemini模型
    model_call_stats = {
        model_name: 0 if model_name in selected_models else -1
        for model_name in llm_service.models
        if is_admin or model_name != "Gemini"  # 管理员可以使用Gemini
    }

    # 为每个模型创建统计数据
    for model_name in selected_models:
        model_statistics[model_name] = {
            'questions_data': {},
            'brand_mentions_total': defaultdict(int),
            'total_mentions': 0,
            'questions_with_mentions': 0
        }

    logger.info("LLM分析结果：", brand_analysis_results)

    # 按模型组织数据
    for question, model_analyses in brand_analysis_results.items():
        for model_name, analysis in model_analyses.items():
            if model_name in model_statistics:
                # 存储问题详细数据
                model_statistics[model_name]['questions_data'][question] = {
                    'brand_mentions': analysis.get('brand_mentions', {}),
                    'sentiment_analysis': analysis.get('sentiment_analysis', {}),
                    'brand_performance': analysis.get('brand_performance', {}),
                    'competitive_analysis': analysis.get('competitive_analysis', {}),
                    'analysis': analysis.get('analysis', '无分析')
                }

                # 统计品牌提及
                brand_mentions = analysis.get('brand_mentions', {})
                if brand_mentions:
                    model_statistics[model_name]['questions_with_mentions'] += 1
                    for brand, count in brand_mentions.items():
                        model_statistics[model_name]['brand_mentions_total'][brand] += count
                        model_statistics[model_name]['total_mentions'] += count

    # 计算所有品牌的总提及次数和详细数据
    all_brand_mentions = defaultdict(int)
    brand_model_breakdown = defaultdict(lambda: defaultdict(int))
    brand_sentiment_data = defaultdict(lambda: {'positive': 0, 'negative': 0, 'neutral': 0, 'total_score': 0, 'count': 0})
    brand_performance_data = defaultdict(lambda: {
        'competitive_advantage': set(),
        'weaknesses': set(),
        'geo_stream_scores': defaultdict(list)
    })

    # 从所有模型的分析结果中聚合数据
    for model_name, model_stats in model_statistics.items():
        for question, question_data in model_stats.get('questions_data', {}).items():
            # 品牌提及数据
            brand_mentions = question_data.get('brand_mentions', {})
            for brand, count in brand_mentions.items():
                if brand.lower() == my_brand.lower():
                    model_call_stats[model_name] += count
                all_brand_mentions[brand] += count
                brand_model_breakdown[brand][model_name] += count

            # 情感分析数据
            sentiment_analysis = question_data.get('sentiment_analysis', {})
            for brand, sentiment in sentiment_analysis.items():
                if isinstance(sentiment, dict):
                    brand_sentiment_data[brand]['positive'] += sentiment.get('positive', 0)
                    brand_sentiment_data[brand]['negative'] += sentiment.get('negative', 0)
                    brand_sentiment_data[brand]['neutral'] += sentiment.get('neutral', 0)
                    brand_sentiment_data[brand]['total_score'] += sentiment.get('sentiment_score', 0)
                    brand_sentiment_data[brand]['count'] += 1

            # 品牌表现数据
            brand_performance = question_data.get('brand_performance', {})
            for brand, performance in brand_performance.items():
                if isinstance(performance, dict):
                    # GEO-STREAM五维评分
                    geo_scores = performance.get('geo_stream_scores', {})
                    for dimension, score in geo_scores.items():
                        if isinstance(score, (int, float)) and score > 0:
                            brand_performance_data[brand]['geo_stream_scores'][dimension].append(score)

                    # 优势和劣势
                    advantages = performance.get('competitive_advantage', [])
                    if isinstance(advantages, list):
                        brand_performance_data[brand]['competitive_advantage'].update(advantages)

                    weaknesses = performance.get('weaknesses', [])
                    if isinstance(weaknesses, list):
                        brand_performance_data[brand]['weaknesses'].update(weaknesses)

    # 计算品牌平均情感得分和GEO-STREAM平均分
    brand_sentiment_summary = {}
    for brand, sentiment_data in brand_sentiment_data.items():
        count = sentiment_data['count']
        if count > 0:
            avg_score = sentiment_data['total_score'] / count
        else:
            avg_score = 0

        brand_sentiment_summary[brand] = {
            'positive': sentiment_data['positive'],
            'negative': sentiment_data['negative'],
            'neutral': sentiment_data['neutral'],
            'avg_score': round(avg_score, 2),
            'sentiment': {
                'sentiment_score': round(avg_score, 2),
                'positive': sentiment_data['positive'],
                'negative': sentiment_data['negative'],
                'neutral': sentiment_data['neutral']
            }
        }

    brand_performance_summary = {}
    for brand, perf_data in brand_performance_data.items():
        # 计算GEO-STREAM平均分
        avg_scores = {}
        for dimension, scores in perf_data['geo_stream_scores'].items():
            if scores:
                avg_scores[dimension] = round(sum(scores) / len(scores), 2)
            else:
                avg_scores[dimension] = 0

        brand_performance_summary[brand] = {
            'geo_stream_scores': avg_scores if avg_scores else {
                'semantic_structuring_index': 0,
                'time_relevance_coefficient': 0,
                'reliable_source_validation': 0,
                'user_resonance_index': 0,
                'content_consistency_score': 0
            },
            'competitive_advantage': list(perf_data['competitive_advantage']),
            'weaknesses': list(perf_data['weaknesses'])
        }

    # 计算我的品牌对应geo-stream结果
    question_scores = {}

    for question, model_analyses in brand_analysis_results.items():
        total_score = 0
        count = 0

        for model_name, analysis in model_analyses.items():
            brand_performance = analysis.get('brand_performance', {})

            if my_brand in brand_performance:
                performance = brand_performance[my_brand]
                geo_scores = performance.get('geo_stream_scores', {})

                if geo_scores:
                    score_sum = (
                            geo_scores.get('semantic_structuring_index', 0) +
                            geo_scores.get('time_relevance_coefficient', 0) +
                            geo_scores.get('reliable_source_validation', 0) +
                            geo_scores.get('user_resonance_index', 0) +
                            geo_scores.get('content_consistency_score', 0)
                    )
                    total_score += score_sum
                    count += 1

        if count > 0:
            avg_score = total_score / count
            question_scores[question] = avg_score

    # 修改这行代码
    top3_keywords = [question for question, score in
                     sorted(question_scores.items(), key=lambda x: x[1], reverse=True)[:3]]

    # 生成TOP品牌列表
    total_mentions = sum(all_brand_mentions.values())
    top_brands = []

    for brand, count in sorted(all_brand_mentions.items(), key=lambda x: x[1], reverse=True):
        percentage = round((count / total_mentions * 100), 2) if total_mentions > 0 else 0
        top_brands.append({
            'brand': brand,
            'count': count,
            'percentage': percentage,
            'sentiment': brand_sentiment_summary.get(brand, {})
        })

    # 从数据库根据分类获取信源分布数据
    source_distribution = source_distribution
    if not source_distribution:
        # source_distribution = [
        #     {"name": "暂无信源数据", "value": {"Deepseek": 0, "Kimi": 0, "元宝": 0, "豆包": 0, "通义": 0}}
        # ]
        source_distribution = None

    # 随机化信源数据
    # for item in source_distribution:
    #     item["value"] = random.randint(30, 60)

    # summary_text = summary_result.get("summary")

    # 构建最终数据结构
    visualization_data = {
        'total_mentions_count': total_mentions,
        'model_call_stats': model_call_stats,
        'top_keywords': top3_keywords,
        'source_distribution': source_distribution,
        'category': category,
        'top_brands': top_brands,
        'model_statistics': {
            model: {
                'total_mentions': stats['total_mentions'],
                'brand_mentions': dict(stats['brand_mentions_total']),
                'questions_with_mentions': stats['questions_with_mentions'],
                'questions_data': stats['questions_data']
            }
            for model, stats in model_statistics.items()
        },
        'brand_sentiment_summary': brand_sentiment_summary,
        'brand_performance_summary': brand_performance_summary,
        'competitive_insights': {
            'my_brand': my_brand,
            'competitor_brands': competitor_brands,
            'brand_model_breakdown': {
                brand: dict(models)
                for brand, models in brand_model_breakdown.items()
            }
        }
    }

    logger.info(f"✅ 可视化数据生成完成 - 总提及次数: {total_mentions}")
    return visualization_data

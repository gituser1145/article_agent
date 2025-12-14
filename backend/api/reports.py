"""
报告API
报告查询、下载等
"""
from flask import Blueprint, request, jsonify, send_file
from api.auth import token_required
from models import Report, db, MainTask
from logger import logger
import asyncio
import os
import io
import tempfile
from utils import generate_pdf_report

reports_bp = Blueprint('reports', __name__)


@reports_bp.route('/<task_id>', methods=['GET'])
@token_required
def get_report(current_user, task_id):
    """获取报告"""
    try:
        report = Report.query.filter_by(task_id=task_id).first()
        
        if not report:
            return jsonify({'error': '报告不存在'}), 404
        
        # 验证权限
        if report.user_id != current_user.id and not current_user.is_admin:
            return jsonify({'error': '无权访问此报告'}), 403
        
        # 更新查看次数
        report.view_count += 1
        db.session.commit()
        
        return jsonify({
            'report': report.to_dict()
        }), 200
    
    except Exception as e:
        logger.error(f"获取报告失败: {str(e)}")
        return jsonify({'error': str(e)}), 500


@reports_bp.route('/list', methods=['GET'])
@token_required
def list_reports(current_user):
    """获取用户的报告列表"""
    try:
        page = request.args.get('page', 1, type=int)
        page_size = request.args.get('page_size', 20, type=int)
        
        query = Report.query.filter_by(user_id=current_user.id)
        
        # 计算总数
        total = query.count()
        
        # 分页查询
        reports = query.order_by(Report.created_at.desc())\
            .offset((page - 1) * page_size)\
            .limit(page_size).all()
        
        return jsonify({
            'reports': [report.to_dict() for report in reports],
            'total': total,
            'page': page,
            'page_size': page_size,
            'total_pages': (total + page_size - 1) // page_size
        }), 200
    
    except Exception as e:
        logger.error(f"获取报告列表失败: {str(e)}")
        return jsonify({'error': str(e)}), 500


@reports_bp.route('/<task_id>/download', methods=['GET'])
@token_required
def download_report(current_user, task_id):
    """下载报告PDF"""
    try:
        report = Report.query.filter_by(task_id=task_id).first()
        
        if not report:
            return jsonify({'error': '报告不存在'}), 404
        
        # 验证权限
        if report.user_id != current_user.id and not current_user.is_admin:
            return jsonify({'error': '无权访问此报告'}), 403
        
        # 如果已有PDF文件，直接返回
        if report.file_path and os.path.exists(report.file_path):
            report.download_count += 1
            db.session.commit()
            
            return send_file(
                report.file_path,
                as_attachment=True,
                download_name=f"报告_{task_id[:8]}.pdf"
            )
        
        # 否则需要生成PDF（这里简化处理，返回错误）
        return jsonify({'error': 'PDF文件不存在，请先生成'}), 404
    
    except Exception as e:
        logger.error(f"下载报告失败: {str(e)}")
        return jsonify({'error': str(e)}), 500


@reports_bp.route('/<task_id>/export-pdf', methods=['GET'])
@token_required
def export_pdf(current_user, task_id):
    """导出报告为PDF（简化版）"""
    try:
        report = Report.query.filter_by(task_id=task_id).first()
        main_task = MainTask.query.filter_by(task_id=task_id).first()
        
        if not report:
            return jsonify({'error': '报告不存在'}), 404
        
        # 验证权限
        if report.user_id != current_user.id and not current_user.is_admin:
            return jsonify({'error': '无权访问此报告'}), 403

        if not main_task:
            return jsonify({'error': '任务不存在'}), 404

        # 验证权限
        if main_task.user_id != current_user.id and not current_user.is_admin:
            return jsonify({'error': '无权访问此任务'}), 403

        report_data = report.to_dict()
        main_task_data = main_task.to_dict()
        
        # 生成pdf文件
        pdf_content = generate_pdf_report(report_data=report_data, task_data=main_task_data)

        # 实际应该使用pdfkit或reportlab生成PDF
        return send_file(
            io.BytesIO(pdf_content),
            mimetype='application/pdf',
            as_attachment=True,
            download_name='Custom_GEO_Analysis_Report.pdf'
        ), 200
    
    except Exception as e:
        logger.error(f"导出PDF失败: {str(e)}")
        return jsonify({'error': str(e)}), 500


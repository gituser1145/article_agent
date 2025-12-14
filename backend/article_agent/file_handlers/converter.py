"""
文件格式转换器
支持将文本转换为PDF、DOCX等格式
支持在第一段和第二段之间插入图片
"""
from io import BytesIO
from typing import Optional, List
from docx import Document
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import os


def convert_to_pdf(topic: str, content: str) -> BytesIO:
    """
    将文本转换为PDF格式
    
    功能：使用reportlab库将文章内容转换为PDF格式
    包含标题和正文的样式设置，确保格式美观
    
    Args:
        topic: 文章主题（作为PDF标题）
        content: 文章内容
    
    Returns:
        PDF文件的BytesIO对象
    """
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    story = []
    
    # 获取样式
    styles = getSampleStyleSheet()
    
    # 创建标题样式
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=18,
        textColor='#333333',
        spaceAfter=30,
        alignment=1  # 居中
    )
    
    # 创建正文样式
    body_style = ParagraphStyle(
        'CustomBody',
        parent=styles['Normal'],
        fontSize=12,
        textColor='#000000',
        leading=18,
        spaceAfter=12,
        leftIndent=0,
        rightIndent=0
    )
    
    # 添加标题
    story.append(Paragraph(topic, title_style))
    story.append(Spacer(1, 0.3*inch))
    
    # 处理内容，按段落分割
    paragraphs = content.split('\n\n')
    for para in paragraphs:
        if para.strip():
            # 清理文本，移除特殊字符
            clean_para = para.strip().replace('<', '&lt;').replace('>', '&gt;')
            story.append(Paragraph(clean_para, body_style))
            story.append(Spacer(1, 0.1*inch))
    
    # 构建PDF
    doc.build(story)
    buffer.seek(0)
    return buffer


def convert_to_docx(topic: str, content: str, image_paths_or_urls: Optional[List[str]] = None) -> BytesIO:
    """
    将文本转换为DOCX格式，支持在第一段和第二段之间插入图片
    
    功能：使用python-docx库将文章内容转换为Word文档格式
    包含标题和段落的格式化，确保中文字符正确显示
    如果提供了图片，会在第一段和第二段之间插入图片
    
    Args:
        topic: 文章主题（作为Word标题）
        content: 文章内容
        image_paths_or_urls: 图片路径或URL列表（可选），会在第一段和第二段之间插入
    
    Returns:
        DOCX文件的BytesIO对象
    """
    from docx.shared import Pt, Inches
    from docx.oxml.ns import qn
    from docx.enum.text import WD_PARAGRAPH_ALIGNMENT
    from pathlib import Path
    
    doc = Document()
    
    # 设置文档默认字体为支持中文的字体
    # 优先使用系统常见的中文字体
    styles = doc.styles
    
    # 设置正文样式使用中文字体
    normal_style = styles['Normal']
    normal_font = normal_style.font
    normal_font.name = '黑体'  # 使用黑体作为默认字体
    normal_font._element.rPr.rFonts.set(qn('w:eastAsia'), '黑体')  # 设置东亚字体
    normal_font.size = Pt(12)
    
    # 设置标题样式
    heading_style = styles['Heading 1']
    heading_font = heading_style.font
    heading_font.name = '黑体'
    heading_font._element.rPr.rFonts.set(qn('w:eastAsia'), '黑体')
    heading_font.size = Pt(18)
    heading_font.bold = True
    
    # 添加标题
    heading = doc.add_heading(topic, 0)
    heading.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
    
    # 设置标题字体
    for run in heading.runs:
        run.font.name = '黑体'
        run._element.rPr.rFonts.set(qn('w:eastAsia'), '黑体')
        run.font.size = Pt(18)
        run.font.bold = True
    
    doc.add_paragraph()  # 空行
    
    # 处理内容，按段落分割
    paragraphs = [p.strip() for p in content.split('\n\n') if p.strip()]
    
    # 插入第一段（时间和编者）
    if paragraphs:
        para = doc.add_paragraph()
        run = para.add_run(paragraphs[0])
        run.font.name = '黑体'
        run._element.rPr.rFonts.set(qn('w:eastAsia'), '黑体')
        run.font.size = Pt(12)
        doc.add_paragraph()  # 段落间距
    
    # 插入第二段（正文开始）
    if len(paragraphs) > 1:
        para = doc.add_paragraph()
        run = para.add_run(paragraphs[1])
        run.font.name = '黑体'
        run._element.rPr.rFonts.set(qn('w:eastAsia'), '黑体')
        run.font.size = Pt(12)
        doc.add_paragraph()  # 段落间距
    
    # 在第二段和第三段之间插入图片
    if image_paths_or_urls:
        print(f"[Converter] ========== 开始插入图片 ==========")
        print(f"[Converter] 图片数量: {len(image_paths_or_urls)}")
        print(f"[Converter] 插入位置: 第二段和第三段之间")
        for idx, img_path_or_url in enumerate(image_paths_or_urls, 1):
            print(f"[Converter] 处理图片 {idx}/{len(image_paths_or_urls)}: {img_path_or_url}")
            if img_path_or_url.startswith(('http://', 'https://')):
                # HTTP URL，插入链接文本
                para = doc.add_paragraph()
                run = para.add_run(f"[图片 {idx}]: {img_path_or_url}")
                run.font.name = '宋体'
                run._element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
                run.font.size = Pt(10)
                run.font.italic = True
                para.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
                print(f"[Converter] 插入图片链接 {idx}: {img_path_or_url}")
            elif Path(img_path_or_url).exists():
                # 本地文件，尝试插入图片（参考test_multimodal_article.py的实现）
                try:
                    print(f"[Converter] 尝试插入本地图片 {idx}...")
                    para = doc.add_paragraph()
                    run = para.add_run()
                    # 使用绝对路径确保能找到文件
                    abs_path = str(Path(img_path_or_url).absolute())
                    print(f"[Converter] 图片绝对路径: {abs_path}")
                    run.add_picture(abs_path, width=Inches(5))  # 宽度5英寸，居中
                    para.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
                    print(f"[Converter] ✅ 成功插入本地图片 {idx}: {abs_path}")
                except Exception as e:
                    # 如果插入失败，插入文件路径作为文本
                    import traceback
                    print(f"[Converter] ❌ 插入本地图片失败 {idx}: {str(e)}")
                    print(f"[Converter] 错误堆栈:\n{traceback.format_exc()}")
                    para = doc.add_paragraph()
                    run = para.add_run(f"[图片 {idx}]: {img_path_or_url} (插入失败: {str(e)})")
                    run.font.name = '宋体'
                    run._element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
                    run.font.size = Pt(10)
                    run.font.italic = True
                    para.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
            else:
                # 无效路径，插入路径文本
                para = doc.add_paragraph()
                run = para.add_run(f"[图片 {idx}]: {img_path_or_url} (路径无效)")
                run.font.name = '宋体'
                run._element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
                run.font.size = Pt(10)
                print(f"[Converter] 图片路径无效 {idx}: {img_path_or_url}")
        
        doc.add_paragraph()  # 图片后空行
    
    # 插入剩余段落（从第三段开始）
    for para_text in paragraphs[2:]:
        para = doc.add_paragraph()
        run = para.add_run(para_text)
        run.font.name = '黑体'
        run._element.rPr.rFonts.set(qn('w:eastAsia'), '黑体')
        run.font.size = Pt(12)
        doc.add_paragraph()  # 段落间距
    
    # 设置文档语言为中文
    doc.core_properties.language = 'zh-CN'
    
    # 保存到BytesIO
    buffer = BytesIO()
    doc.save(buffer)
    buffer.seek(0)
    return buffer


def convert_file(topic: str, content: str, format: str, image_paths_or_urls: Optional[List[str]] = None) -> Optional[BytesIO]:
    """
    将文本转换为指定格式，支持插入图片
    
    功能：统一的文件格式转换接口，支持多种输出格式
    
    Args:
        topic: 文章主题
        content: 文章内容
        format: 目标格式 (pdf, docx)
        image_paths_or_urls: 图片路径或URL列表（可选），仅对docx格式有效
    
    Returns:
        文件的BytesIO对象，如果格式不支持返回None
    """
    format = format.lower()
    
    if format == 'pdf':
        return convert_to_pdf(topic, content)
    elif format == 'docx':
        return convert_to_docx(topic, content, image_paths_or_urls)
    else:
        return None


import xml.etree.ElementTree as ET
import io
from cairosvg import svg2pdf
import os
import json
import asyncio
from loguru import logger
import base64
from datetime import datetime
from PyPDF2 import PdfWriter, PdfReader, PdfMerger
from PyPDF2.generic import RectangleObject
from PyPDF2 import PageObject
from sqlalchemy.sql.functions import aggregate_strings

from db_extractor.chart_generator import generate_charts_for_report, get_radar_chart_from_db, get_spiral_chart_from_db, get_sankey_chart_from_db
from svgs import SVG_TEMPLATE_1, SVG_TEMPLATE_2, SVG_TEMPLATE_3, SVG_TEMPLATE_4, SVG_TEMPLATE_5, SVG_TEMPLATE_6, SVG_TEMPLATE_7, SVG_TEMPLATE_8, SVG_TEMPLATE_9, SVG_TEMPLATE_10, SVG_TEMPLATE_11, SVG_TEMPLATE_12
from utils.svg_text_transform import generate_responsive_svg_text

current_dyld_library_path = os.environ.get('DYLD_LIBRARY_PATH', '')
new_dyld_library_path = f"/opt/homebrew/lib:{current_dyld_library_path}"
os.environ['DYLD_LIBRARY_PATH'] = new_dyld_library_path


def generate_pdf_report(report_data: dict, task_data: dict):
    """生成PDF报告"""
    try:
        visualization_data = report_data.get('visualization_data', {})
        brand_analysis_results = report_data.get('brand_analysis_results', {})
        aggregated_data = report_data.get('aggregated_data', {})
        strategic_insights = report_data.get('strategic_insights', {})
        report_analysis_data = aggregated_data.get("report_analysis", {})

        # Generate charts
        task_id = task_data.get('task_id')
        charts = generate_charts_for_report(task_id, top_n=10, save_to_file=False)

        # 生成雷达图
        radar_chart_base64 = get_radar_chart_from_db(task_id)
        spiral_chart_base64 = get_spiral_chart_from_db(task_id)
        sankey_chart_base64 = get_sankey_chart_from_db(task_id)

        # 获取图表 base64 编码
        bar_chart_base64 = charts['bar_chart_base64']  # 柱状图
        pie_chart_base64 = charts['pie_chart_base64']  # 饼图

        # svg2pdf
        page_one_bytes = generate_page_one(visualization_data, task_data)
        page_two_bytes = generate_page_two()
        page_three_bytes = generate_page_three()
        page_four_bytes = generate_page_four(visualization_data, report_analysis_data)
        page_five_bytes = generate_page_five(spiral_chart_base64, report_analysis_data)
        page_six_bytes = generate_page_six(bar_chart_base64, report_analysis_data)
        page_seven_bytes = generate_page_seven(pie_chart_base64, report_analysis_data)
        page_eight_bytes = generate_page_eight(radar_chart_base64, report_analysis_data)
        page_nine_bytes = generate_page_nine(visualization_data, report_analysis_data)
        page_ten_bytes = generate_page_ten(sankey_chart_base64, report_analysis_data)
        page_eleven_bytes = generate_page_eleven(strategic_insights)
        page_twelve_bytes = generate_page_twelve()

        # pdf merge
        merger = PdfMerger()
        merger.append(io.BytesIO(page_one_bytes))
        merger.append(io.BytesIO(page_two_bytes))
        merger.append(io.BytesIO(page_three_bytes))
        merger.append(io.BytesIO(page_four_bytes))
        merger.append(io.BytesIO(page_five_bytes))
        merger.append(io.BytesIO(page_six_bytes))
        merger.append(io.BytesIO(page_seven_bytes))
        merger.append(io.BytesIO(page_eight_bytes))
        merger.append(io.BytesIO(page_nine_bytes))
        merger.append(io.BytesIO(page_ten_bytes))
        merger.append(io.BytesIO(page_eleven_bytes))
        merger.append(io.BytesIO(page_twelve_bytes))
        final_pdf_buffer = io.BytesIO()
        merger.write(final_pdf_buffer)
        merger.close()
        final_pdf_buffer.seek(0)

        return final_pdf_buffer.getvalue()

    except Exception as e:
        # 记录错误日志或打印错误信息
        logger.error(f"❌ 生成PDF报告时发生错误: {e}")
        raise RuntimeError(f"生成PDF报告时发生错误: {e}")


def image_to_base64(image_path):
    """将图片文件转换为Base64编码的数据URI"""
    with open(image_path, "rb") as image_file:
        encoded_string = base64.b64encode(image_file.read()).decode('utf-8')
    return f"data:image/png;base64,{encoded_string}"

def _generate_single_page(page_data: dict, svg_template: str) -> bytes:
    svg_content = svg_template.format(**page_data)

    # 解析修改后的SVG内容
    root = None
    use_lxml = False
    try:
        from lxml import etree
        parser = etree.XMLParser(remove_blank_text=True, encoding='utf-8')
        root = etree.fromstring(svg_content.encode('utf-8'), parser=parser)
        use_lxml = True
    except ImportError:
        root = ET.fromstring(svg_content.encode('utf-8'))
    # 使用内存中的文件对象来传递SVG到cairosvg
    svg_file_in_memory = io.BytesIO()
    if use_lxml:
        svg_file_in_memory.write(etree.tostring(root, pretty_print=True, encoding='utf-8', xml_declaration=True))
    else:
        ET.ElementTree(root).write(svg_file_in_memory, encoding="utf-8", xml_declaration=True)
    svg_file_in_memory.seek(0)
    # 将SVG转换为PDF到内存中
    pdf_buffer = io.BytesIO()
    svg2pdf(file_obj=svg_file_in_memory, write_to=pdf_buffer)
    pdf_buffer.seek(0)
    return pdf_buffer.getvalue()


def generate_page_one(visualization_data: dict, task_data: dict) -> bytes:
    """
    生成报告封面页的PDF二进制内容。
    :param
        report_data: 包含封面所需数据的字典。
        task_data: 包含任务信息的字典
    :return
        封面页PDF的二进制内容。
    """
    now = datetime.now()
    date = now.strftime("%Y年%m月%d日")
    image_data = image_to_base64("images/title.png")
    page_data = {
        "my_brand": visualization_data.get("competitive_insights", {}).get("my_brand", ""),
        "keyword": task_data.get("keyword", ""),
        "date": date,
        "image1": image_data,
    }
    return _generate_single_page(page_data, SVG_TEMPLATE_1)


def generate_page_two() -> bytes:
    """
    生成报告封面页的PDF二进制内容。
    :param
        report_data: 包含封面所需数据的字典。
    :return
        封面页PDF的二进制内容。
    """

    page_data = {}
    return _generate_single_page(page_data, SVG_TEMPLATE_2)

def generate_page_three() -> bytes:
    """
    生成报告封面页的PDF二进制内容。
    :param
        report_data: 包含封面所需数据的字典。
    :return
        封面页PDF的二进制内容。
    """

    page_data = {}
    return _generate_single_page(page_data, SVG_TEMPLATE_3)


def generate_page_four(visualization_data: dict, report_analysis_data: dict) -> bytes:
    """
    生成报告封面页的PDF二进制内容。
    :param
        report_data: 包含封面所需数据的字典。
    :return
        封面页PDF的二进制内容。
    """
    model_call_stats = visualization_data.get("model_call_stats", {})
    for model_name, model_call_stat in model_call_stats.items():
        model_call_stats[model_name] = f"{model_call_stat}次" if model_call_stat != -1 else "未选择"

    brand_total_analysis = report_analysis_data.get("brand_total_analysis", "")
    brand_total_analysis = generate_responsive_svg_text(
        x=97.238353,
        y=185.81175,
        width=1200,
        height=200,
        text_content=brand_total_analysis,
        font_family="MicrosoftYaHei",  # 用于显示的字体名
        font_size=20,
        text_color="#000000",
        safety_margin=20  # 预留 20px 空白
    )

    page_data = {
        "brand_total_analysis": brand_total_analysis,
        "YuanBao": model_call_stats.get("元宝", ""),
        "DouBao": model_call_stats.get("DouBao", ""),
        "Gemini": "未选择",
        "DeepSeek": model_call_stats.get("DeepSeek", ""),
        "Kimi": model_call_stats.get("Kimi", ""),
        "Qwen": model_call_stats.get("Qwen", "")
    }
    return _generate_single_page(page_data, SVG_TEMPLATE_4)

def generate_page_five(image_base64: str, report_analysis_data: dict) -> bytes:
    """
    生成报告封面页的PDF二进制内容。
    :param
        report_data: 包含封面所需数据的字典。
    :return
        封面页PDF的二进制内容。
    """

    brand_perception_analysis = report_analysis_data.get("brand_perception_analysis", "")
    brand_perception_analysis = generate_responsive_svg_text(
        x=1038,
        y=150,
        width=280,
        height=1000,
        text_content=brand_perception_analysis,
        font_family="MicrosoftYaHei",  # 用于显示的字体名
        font_size=20,
        text_color="#000000",
        safety_margin=20  # 预留 20px 空白
    )

    page_data = {
        "image_1": image_base64,
        "brand_perception_analysis": brand_perception_analysis
    }
    return _generate_single_page(page_data, SVG_TEMPLATE_5)

def generate_page_six(bar_chart_base64: str, report_analysis_data: dict) -> bytes:
    """
    生成报告封面页的PDF二进制内容。
    :param
        report_data: 包含封面所需数据的字典。
    :return
        封面页PDF的二进制内容。
    """

    brand_bar_analysis = report_analysis_data.get("brand_bar_analysis", "")
    brand_bar_analysis = generate_responsive_svg_text(
        x=1080,
        y=160,
        width=250,
        height=600,
        text_content=brand_bar_analysis,
        font_family="MicrosoftYaHei",  # 用于显示的字体名
        font_size=20,
        text_color="#000000",
        safety_margin=20  # 预留 20px 空白
    )
    page_data = {
        "image_1": bar_chart_base64,
        "brand_bar_analysis": brand_bar_analysis
    }
    return _generate_single_page(page_data, SVG_TEMPLATE_6)

def generate_page_seven(pie_chart_base64: str, report_analysis_data: dict) -> bytes:
    """
    生成报告封面页的PDF二进制内容。
    :param
        report_data: 包含封面所需数据的字典。
    :return
        封面页PDF的二进制内容。
    """
    brand_pie_analysis = report_analysis_data.get("brand_pie_analysis", "")
    brand_pie_analysis = generate_responsive_svg_text(
        x=980,
        y=160,
        width=250,
        height=600,
        text_content=brand_pie_analysis,
        font_family="MicrosoftYaHei",  # 用于显示的字体名
        font_size=20,
        text_color="#000000",
        safety_margin=20  # 预留 20px 空白
    )
    page_data = {
        "image_1": pie_chart_base64,
        "brand_pie_analysis": brand_pie_analysis
    }
    return _generate_single_page(page_data, SVG_TEMPLATE_7)

def generate_page_eight(radar_chart_base64: str, report_analysis_data: dict) -> bytes:
    """
    生成报告封面页的PDF二进制内容。
    :param
        report_data: 包含封面所需数据的字典。
    :return
        封面页PDF的二进制内容。
    """
    radar_analysis = report_analysis_data.get("radar_analysis", "")
    radar_analysis = generate_responsive_svg_text(
        x=150,
        y=145,
        width=1200,
        height=1000,
        text_content=radar_analysis,
        font_family="MicrosoftYaHei",  # 用于显示的字体名
        font_size=20,
        text_color="#000000",
        safety_margin=20  # 预留 20px 空白
    )
    page_data = {
        "image_1": radar_chart_base64,
        "radar_analysis": radar_analysis
    }
    return _generate_single_page(page_data, SVG_TEMPLATE_8)


def generate_page_nine(visualization_data: dict, report_analysis_data: dict) -> bytes:
    """
    生成报告封面页的PDF二进制内容。
    :param
        report_data: 包含封面所需数据的字典。
    :return
        封面页PDF的二进制内容。
    """
    top3_data = visualization_data.get('top_keywords', [])
    top3_dict = {
        'top1': top3_data[0] if len(top3_data) > 0 else '',
        'top2': top3_data[1] if len(top3_data) > 1 else '',
        'top3': top3_data[2] if len(top3_data) > 2 else ''
    }
    top3_description = report_analysis_data.get("top3_description", {})
    top3_analysis = report_analysis_data.get("top3_analysis", "")
    keyword_advice = report_analysis_data.get("keyword_advice", "")

    top_keyword_desc = generate_responsive_svg_text(
        x=100,
        y=170,
        width=1270,
        height=600,
        text_content=top3_analysis,
        font_family="MicrosoftYaHei",  # 用于显示的字体名
        font_size=20,
        text_color="#000000",
        safety_margin=20  # 预留 20px 空白
    )

    keyword_advice = generate_responsive_svg_text(
        x=100,
        y=580,
        width=1200,
        height=600,
        text_content=keyword_advice,
        font_family="MicrosoftYaHei",  # 用于显示的字体名
        font_size=20,
        text_color="#000000",
        safety_margin=20  # 预留 20px 空白
    )

    top1 = generate_responsive_svg_text(
        x=150,
        y=320,
        width=1270,
        height=600,
        text_content=top3_dict['top1'],
        font_family="MicrosoftYaHei",  # 用于显示的字体名
        font_size=20,
        text_color="#000000",
        safety_margin=20  # 预留 20px 空白
    )

    top2 = generate_responsive_svg_text(
        x=635,
        y=320,
        width=1270,
        height=600,
        text_content=top3_dict['top2'],
        font_family="MicrosoftYaHei",  # 用于显示的字体名
        font_size=20,
        text_color="#000000",
        safety_margin=20  # 预留 20px 空白
    )

    top3 = generate_responsive_svg_text(
        x=1135,
        y=320,
        width=1270,
        height=600,
        text_content=top3_dict['top3'],
        font_family="MicrosoftYaHei",  # 用于显示的字体名
        font_size=20,
        text_color="#000000",
        safety_margin=20  # 预留 20px 空白
    )

    top1_desc = generate_responsive_svg_text(
        x=100,
        y=360,
        width=270,
        height=600,
        text_content=top3_description.get("top1", ""),
        font_family="MicrosoftYaHei",  # 用于显示的字体名
        font_size=20,
        text_color="#000000",
        safety_margin=20  # 预留 20px 空白
    )

    top2_desc = generate_responsive_svg_text(
        x=580,
        y=360,
        width=270,
        height=600,
        text_content=top3_description.get("top2", ""),
        font_family="MicrosoftYaHei",  # 用于显示的字体名
        font_size=20,
        text_color="#000000",
        safety_margin=20  # 预留 20px 空白
    )

    top3_desc = generate_responsive_svg_text(
        x=1070,
        y=360,
        width=270,
        height=600,
        text_content=top3_description.get("top3", ""),
        font_family="MicrosoftYaHei",  # 用于显示的字体名
        font_size=20,
        text_color="#000000",
        safety_margin=20  # 预留 20px 空白
    )

    page_data = {
        "top1": top1,
        "top2": top2,
        "top3": top3,
        "top1_desc": top1_desc,
        "top2_desc": top2_desc,
        "top3_desc": top3_desc,
        "top_keyword_desc": top_keyword_desc,
        "keyword_desc": keyword_advice
    }
    return _generate_single_page(page_data, SVG_TEMPLATE_9)

def generate_page_ten(sankey_chart_base64: str, report_analysis_data: dict) -> bytes:
    """
    生成报告封面页的PDF二进制内容。
    :param
        report_data: 包含封面所需数据的字典。
    :return
        封面页PDF的二进制内容。
    """
    source_distribution_analysis = report_analysis_data.get("source_distribution_analysis", "")
    print("source_distribution_analysis", source_distribution_analysis)
    source_distribution_analysis = generate_responsive_svg_text(
        x=960,
        y=190,
        width=300,
        height=600,
        text_content=source_distribution_analysis,
        font_family="MicrosoftYaHei",  # 用于显示的字体名
        font_size=20,
        text_color="#000000",
        safety_margin=20  # 预留 20px 空白
    )
    page_data = {
        "image_1": sankey_chart_base64,
        "source_distribution_analysis": source_distribution_analysis
    }
    return _generate_single_page(page_data, SVG_TEMPLATE_10)

def generate_page_eleven(strategic_insights: dict) -> bytes:
    """
    生成报告封面页的PDF二进制内容。
    :param
        report_data: 包含封面所需数据的字典。
    :return
        封面页PDF的二进制内容。
    """
    strategic_recommendations = generate_responsive_svg_text(
        x=100,
        y=260,
        width=270,
        height=400,
        text_content="\n\n".join(strategic_insights.get("strategic_recommendations", [])),
        font_family="MicrosoftYaHei",  # 用于显示的字体名
        font_size=20,
        text_color="#000000",
        safety_margin=20  # 预留 20px 空白
    )
    risk_warnings = generate_responsive_svg_text(
        x=580,
        y=260,
        width=270,
        height=400,
        text_content="\n\n".join(strategic_insights.get("risk_warnings", [])),
        font_family="MicrosoftYaHei",  # 用于显示的字体名
        font_size=20,
        text_color="#000000",
        safety_margin=20  # 预留 20px 空白
    )

    my_brand_position = generate_responsive_svg_text(
        x=1070,
        y=260,
        width=270,
        height=400,
        text_content=strategic_insights.get("my_brand_position", ""),
        font_family="MicrosoftYaHei",  # 用于显示的字体名
        font_size=20,
        text_color="#000000",
        safety_margin=20  # 预留 20px 空白
    )

    page_data = {
        "strategic_recommendations": strategic_recommendations,
        "risk_warnings": risk_warnings,
        "my_brand_position": my_brand_position,
    }
    return _generate_single_page(page_data, SVG_TEMPLATE_11)

def generate_page_twelve() -> bytes:
    """
    生成报告封面页的PDF二进制内容。
    :param
        report_data: 包含封面所需数据的字典。
    :return
        封面页PDF的二进制内容。
    """

    page_data = {}
    return _generate_single_page(page_data, SVG_TEMPLATE_12)
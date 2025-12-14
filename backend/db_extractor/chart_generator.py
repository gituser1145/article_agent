"""
图表生成器
从数据库读取数据，生成top_brands的柱状图、饼图、雷达图和桑基图
- 只显示排名前10的品牌，其余归为"其他"
- 返回图片的base64编码或文件路径
"""
import json
import matplotlib
matplotlib.use('Agg')  # 使用非交互式后端，避免GUI依赖
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyBboxPatch, PathPatch
from matplotlib.sankey import Sankey
from matplotlib.path import Path
import numpy as np
import io
import base64
import sys
import os
import plotly.graph_objects as go
import plotly.io as pio
try:
    import kaleido
    KALEIDO_AVAILABLE = True
except ImportError:
    KALEIDO_AVAILABLE = False

# 设置中文字体（解决中文乱码问题）
def setup_chinese_font():
    """设置中文字体，解决中文乱码问题"""
    import platform
    
    # 清除matplotlib字体缓存（如果需要）
    try:
        import matplotlib.font_manager as fm
        # 清除字体缓存
        fm._rebuild()
    except:
        pass

    custom_font_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'fonts',
                                    'MicrosoftYaHei.ttf')
    if os.path.exists(custom_font_path):
        from matplotlib.font_manager import FontProperties
        font = fm.FontProperties(fname=custom_font_path)
        # 使用时指定字体属性
        plt.rcParams['font.sans-serif'] = [font.get_name()]

    # 根据操作系统选择字体
    system = platform.system()
    
    if system == 'Windows':
        # Windows系统字体
        font_list = ['Microsoft YaHei', 'SimHei', 'SimSun', 'KaiTi', 'FangSong']
    else:  # Linux
        # Linux系统字体
        font_list = ['Microsoft YaHei', 'WenQuanYi Micro Hei', 'WenQuanYi Zen Hei', 'Noto Sans CJK SC', 'Droid Sans Fallback']
    
    # 尝试找到可用的中文字体
    available_fonts = [f.name for f in matplotlib.font_manager.fontManager.ttflist]
    
    # 找到第一个可用的中文字体
    chinese_font = None
    for font in font_list:
        if font in available_fonts:
            chinese_font = font
            break
    
    # 如果找不到，尝试使用默认字体并添加fallback
    if chinese_font:
        matplotlib.rcParams['font.sans-serif'] = [chinese_font] + font_list + ['DejaVu Sans']
    else:
        # 使用通用设置
        matplotlib.rcParams['font.sans-serif'] = font_list + ['DejaVu Sans', 'Arial', 'sans-serif']
    
    # 解决负号显示问题
    matplotlib.rcParams['axes.unicode_minus'] = False
    
    return chinese_font

# 初始化中文字体
chinese_font = setup_chinese_font()

# 添加父目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from db_extractor.extractor import DataExtractor


def get_top_brands_from_db(task_id: str, top_n: int = 10):
    """
    从数据库获取top_brands数据和my_brand
    
    Args:
        task_id: 任务ID（唯一标识）
        top_n: 显示前N个品牌，其余归为"其他"
        
    Returns:
        (brands, counts, percentages, my_brand) 元组
    """
    extractor = DataExtractor()
    
    # 从数据库提取报告数据
    result = extractor.extract_data(
        table_name='geo_reports',
        fields=['visualization_data'],
        where_clause=f"task_id = '{task_id}'"
    )
    
    if not result['success'] or not result['data']:
        raise ValueError(f"无法从数据库获取任务ID {task_id} 的数据")
    
    # 解析JSON数据
    visualization_data_str = result['data'][0].get('visualization_data')
    if not visualization_data_str:
        raise ValueError(f"任务ID {task_id} 的visualization_data字段为空")
    
    visualization_data = json.loads(visualization_data_str)
    top_brands = visualization_data.get('top_brands', [])
    
    if not top_brands:
        raise ValueError(f"任务ID {task_id} 的top_brands数据为空")
    
    # 获取my_brand（从geo_main_tasks表）
    main_task_result = extractor.extract_data(
        table_name='geo_main_tasks',
        fields=['my_brand'],
        where_clause=f"task_id = '{task_id}'"
    )
    
    my_brand = None
    if main_task_result['success'] and main_task_result['data']:
        my_brand = main_task_result['data'][0].get('my_brand')
    
    # 提取前N个品牌
    top_n_brands = top_brands[:top_n]
    
    brands = []
    counts = []
    percentages = []
    
    # 提取前N个品牌的数据
    top_n_brand_names = []
    for brand_data in top_n_brands:
        brand_name = brand_data.get('brand', '')
        brands.append(brand_name)
        counts.append(brand_data.get('count', 0))
        percentages.append(brand_data.get('percentage', 0))
        top_n_brand_names.append(brand_name)
    
    # 检查"我的品牌"是否在前N中
    my_brand_in_top_n = my_brand and my_brand in top_n_brand_names
    
    # 如果"我的品牌"不在前N中，需要单独处理
    my_brand_data = None
    if my_brand and not my_brand_in_top_n:
        # 从所有品牌中查找"我的品牌"的数据
        for brand_data in top_brands:
            if brand_data.get('brand') == my_brand:
                my_brand_data = brand_data
                break
    
    # 计算剩余品牌的数据（排除"我的品牌"）
    if len(top_brands) > top_n:
        remaining_brands = top_brands[top_n:]
        # 如果"我的品牌"不在前N中，需要从剩余品牌中排除它
        if my_brand_data:
            remaining_brands = [b for b in remaining_brands if b.get('brand') != my_brand]
        
        remaining_count = sum(b.get('count', 0) for b in remaining_brands)
        remaining_percentage = sum(b.get('percentage', 0) for b in remaining_brands)
        
        # 如果"我的品牌"不在前N中，先添加"我的品牌"，再添加"其他"
        if my_brand_data:
            brands.append(my_brand)
            counts.append(my_brand_data.get('count', 0))
            percentages.append(my_brand_data.get('percentage', 0))
        
        # 添加"其他"项（如果有剩余品牌）
        if remaining_count > 0 or remaining_percentage > 0:
            brands.append('其他')
            counts.append(remaining_count)
            percentages.append(remaining_percentage)
    
    return brands, counts, percentages, my_brand


def generate_bar_chart_base64(brands, counts, width=12, height=7, dpi=600, my_brand=None, 
                               my_brand_count=None, my_brand_rank=None, all_brands_data=None):
    """
    生成柱状图的base64编码（美化版）
    
    Args:
        brands: 品牌列表
        counts: 次数列表
        width: 图片宽度（英寸）
        height: 图片高度（英寸）
        dpi: 分辨率
        my_brand: 我的品牌名称（可选），如果不在前10中会自动添加，并使用特殊颜色
        my_brand_count: 我的品牌提及次数（可选），用于显示文本
        my_brand_rank: 我的品牌排名（可选），用于显示文本
        all_brands_data: 所有品牌数据列表（可选），用于计算排名
        
    Returns:
        base64编码的图片字符串（不含data:image前缀）
    """
    # 处理我的品牌：检查是否在列表中，用于特殊颜色标注
    brands_list = list(brands)
    counts_list = list(counts)
    my_brand_index = None
    
    if my_brand:
        # 检查我的品牌是否已经在列表中
        if my_brand in brands_list:
            my_brand_index = brands_list.index(my_brand)
    
    # 设置图表样式
    try:
        if 'seaborn-v0_8-darkgrid' in plt.style.available:
            plt.style.use('seaborn-v0_8-darkgrid')
        elif 'seaborn-darkgrid' in plt.style.available:
            plt.style.use('seaborn-darkgrid')
    except:
        pass
    fig, ax = plt.subplots(figsize=(width, height))
    fig.patch.set_facecolor('none')  # 透明背景
    ax.set_facecolor('none')  # 透明背景
    
    # 准备颜色列表
    colors = []
    for i in range(len(brands_list)):
        if my_brand_index is not None and i == my_brand_index:
            # 我的品牌使用特殊颜色（金色/橙色）
            colors.append('#FF8000')  # 金色，突出显示
        else:
            # 其他品牌使用指定的品牌色彩循环
            palette = [
                "#BA55D3","#BA55D3", "#9400D3", "#9932CC", "#4B0082", "#8A2BE2",
                "#9370DB", "#7B68EE", "#6A5ACD", "#483D8B"
            ]
            colors.append(palette[i % len(palette)])
    # 创建柱状图（去除边框，使用渐变色）
    bars = ax.bar(range(len(brands_list)), counts_list, color=colors, alpha=0.85, 
                  edgecolor='white', linewidth=2, width=0.7)
    
    # 设置x轴标签（放大字体，确保使用中文字体）
    ax.set_xticks(range(len(brands_list)))
    ax.set_xticklabels(brands_list, rotation=45, ha='right', fontsize=14, fontweight='medium',
                       fontfamily=chinese_font if chinese_font else 'sans-serif')
    
    # 在柱子上显示数值（放大字体，确保使用中文字体）
    for i, (bar, count) in enumerate(zip(bars, counts_list)):
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + max(counts_list) * 0.02,
                f'{count}', ha='center', va='bottom', fontsize=13, fontweight='bold',
                color='#2c3e50', fontfamily=chinese_font if chinese_font else 'sans-serif')
    
    # 设置坐标轴标签（放大字体，去除标题，确保使用中文字体）
    ax.set_xlabel('品牌名称', fontsize=16, fontweight='bold', color='#34495e', labelpad=15,
                  fontfamily=chinese_font if chinese_font else 'sans-serif')
    ax.set_ylabel('提及次数', fontsize=16, fontweight='bold', color='#34495e', labelpad=15,
                  fontfamily=chinese_font if chinese_font else 'sans-serif')
    
    # 美化坐标轴
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['left'].set_color('#bdc3c7')
    ax.spines['bottom'].set_color('#bdc3c7')
    ax.tick_params(colors='#7f8c8d', labelsize=13)
    
    # 设置网格（更柔和）
    ax.grid(axis='y', alpha=0.2, linestyle='--', linewidth=0.8, color='#95a5a6')
    ax.set_axisbelow(True)
    
    # 计算我的品牌的排名和提及次数（如果提供了数据但未传入）
    if my_brand and all_brands_data:
        if my_brand_rank is None or my_brand_count is None:
            # 按count排序所有品牌
            sorted_all_brands = sorted(all_brands_data, key=lambda x: x.get('count', 0), reverse=True)
            # 查找我的品牌在排序后的位置
            for rank, brand_data in enumerate(sorted_all_brands, start=1):
                if brand_data.get('brand') == my_brand:
                    if my_brand_rank is None:
                        my_brand_rank = rank
                    if my_brand_count is None:
                        my_brand_count = brand_data.get('count', 0)
                    break
    
    # 在图表空白处添加文本说明（如果有我的品牌数据）
    if my_brand and my_brand_count is not None and my_brand_rank is not None:
        # 计算文本位置（右上角空白处）
        max_count = max(counts_list) if counts_list else 0
        # 使用相对位置，确保在不同数据量下都能正确显示
        text_x = len(brands_list) - 0.5  # x位置在图表右侧（使用数据坐标）
        text_y = max_count * 0.9  # y位置在图表上方85%处
        
        # 构建文本内容
        text_content = f"根据数据分析，我们的品牌「{my_brand}」\n被提及次数有 {my_brand_count} 次，处于排名的第 {my_brand_rank} 位"
        
        # 添加文本框
        ax.text(text_x, text_y, text_content,
                fontsize=12, color='#2c3e50', fontweight='bold',
                fontfamily=chinese_font if chinese_font else 'sans-serif',
                bbox=dict(boxstyle='round,pad=0.8', facecolor='#f8f9fa', 
                         edgecolor='#3498db', alpha=0.95, linewidth=2.5),
                verticalalignment='top', horizontalalignment='right',
                zorder=10)
    
    # 调整布局（减少页边距，紧凑布局）
    plt.subplots_adjust(left=0.08, right=0.95, top=0.95, bottom=0.12)
    
    # 转换为base64 (SVG格式，透明背景)
    buffer = io.BytesIO()
    plt.savefig(buffer, format='svg', bbox_inches='tight', pad_inches=0.1, dpi=600, transparent=True)
    buffer.seek(0)
    image_base64 = base64.b64encode(buffer.read()).decode('utf-8')
    plt.close() 
    return image_base64


def generate_pie_chart_base64(brands, percentages, width=12, height=10, dpi=600, my_brand=None):
    """
    生成立体环形饼图（甜甜圈图）的base64编码，带标签连接线
    
    Args:
        brands: 品牌列表
        percentages: 百分比列表
        width: 图片宽度（英寸）
        height: 图片高度（英寸）
        dpi: 分辨率
        
    Returns:
        base64编码的图片字符串（不含data:image前缀）
    """
    # 设置图表样式
    fig, ax = plt.subplots(figsize=(width, height))
    fig.patch.set_facecolor('none')  # 透明背景
    ax.set_facecolor('none')  # 透明背景
    
    # 饼图使用自定义颜色方案，然后我的品牌使用#ff8000
    default_colors = ["#BA55D3", "#BA55D3", "#9400D3", "#9932CC", "#4B0082", "#8A2BE2", 
                      "#9370DB", "#7B68EE", "#6A5ACD", "#483D8B"]
    if len(brands) <= 10:
        colors = default_colors[:len(brands)]
    else:
        # 若品牌数超过10，则循环使用颜色列表
        colors = [default_colors[i % len(default_colors)] for i in range(len(brands))]

    # 如果指定了my_brand，将其颜色改为鲜艳的橙色/金色
    if my_brand:
        my_brand_color = '#ff8000'  # 鲜艳的橙红色
        for i, brand in enumerate(brands):
            if brand == my_brand:
                colors[i] = my_brand_color
                break
    
    # 如果指定了my_brand，将其颜色改为鲜艳的橙色/金色
    if my_brand:
        my_brand_color = '#ff8000'  # 鲜艳的橙红色
        for i, brand in enumerate(brands):
            if brand == my_brand:
                colors[i] = my_brand_color
                break
    
    font_family = chinese_font if chinese_font else 'sans-serif'
    explode = [0.08] * len(brands)  # 每个扇形向外偏移8%，让分离更明显
    # 如果是我的品牌，偏移更大，更突出
    if my_brand:
        for i, brand in enumerate(brands):
            if brand == my_brand:
                explode[i] = 0.12  # 我的品牌偏移12%，更突出
                break
    wedges, texts, autotexts = ax.pie(
        percentages,
        labels=None,  # 不显示默认标签，后面手动添加
        autopct='',  # 不显示百分比，后面手动添加
        colors=colors,
        startangle=90,
        explode=explode,  # 添加分离效果，增强立体感
        pctdistance=0.75,  # 百分比文字位置（在环的中间）
        wedgeprops={
            'edgecolor': 'white', 
            'linewidth': 3, 
            'width': 0.5,  # 创建环形效果（0.5表示内半径为外半径的一半）
            'alpha': 0.9
        },
        shadow=True  # 使用默认阴影，matplotlib会自动处理
    )

    # 计算每个扇形的角度中心点
    start_angle = np.radians(90)  # 起始角度（从顶部开始）
    angles = []
    cumulative = 0
    for pct in percentages:
        # 计算扇形的中心角度（累积角度 + 当前扇形的一半）
        angle = start_angle + 2 * np.pi * (cumulative + pct / 2) / 100
        angles.append(angle)
        cumulative += pct
    
    for i, (wedge, brand, pct, angle, explode_val) in enumerate(zip(wedges, brands, percentages, angles, explode)):
        explode_factor = explode_val  # 使用每个扇形的实际explode值
        outer_radius = 0.75 + explode_factor
        label_radius = 1.2  # 标签距离中心的距离（稍微增大以适应explode）
        x1 = outer_radius * np.cos(angle)
        y1 = outer_radius * np.sin(angle)
        x2 = label_radius * np.cos(angle)
        y2 = label_radius * np.sin(angle)

        # 如果是我的品牌，使用更粗的连接线和鲜艳颜色
        is_my_brand = my_brand and brand == my_brand
        line_color = '#ff6b35' if is_my_brand else '#7f8c8d'
        line_width = 2.5 if is_my_brand else 1.5
        ax.plot([x1, x2], [y1, y2], color=line_color, linewidth=line_width, alpha=0.8 if is_my_brand else 0.6, zorder=0)

        # 如果是我的品牌，使用特殊样式标注
        label_text = f'{brand}\n{pct:.1f}%'
        label_color = '#ff6b35' if is_my_brand else '#2c3e50'
        edge_color = '#ff6b35' if is_my_brand else '#bdc3c7'
        edge_width = 2.5 if is_my_brand else 1.5
        
        ax.annotate(
            label_text,
            xy=(x2, y2),
            xytext=(x2 * 1.15, y2 * 1.15),  # 稍微向外偏移
            ha='center' if abs(np.cos(angle)) < 0.5 else ('left' if np.cos(angle) > 0 else 'right'),
            va='center',
            fontsize=14 if is_my_brand else 13,  # 我的品牌字体稍大
            fontweight='bold',
            color=label_color,
            fontfamily=font_family,
            bbox=dict(boxstyle='round,pad=0.5', facecolor='white', edgecolor=edge_color, alpha=0.9 if is_my_brand else 0.8, linewidth=edge_width),
            zorder=10
        )

        mid_radius = 0.625 + explode_factor * 0.5  # 环的中间位置，稍微向外偏移
        mid_x = mid_radius * np.cos(angle)
        mid_y = mid_radius * np.sin(angle)

        if pct >= 5:
            ax.text(mid_x, mid_y, f'{pct:.1f}%', 
                   ha='center', va='center',
                   fontsize=12, fontweight='bold',
                   color='white',
                   fontfamily=font_family,
                   zorder=5)

    ax.axis('equal')
    display_range = 1.4  # 增大显示范围
    ax.set_xlim(-display_range, display_range)
    ax.set_ylim(-display_range, display_range)
    ax.axis('off')
    
    # 调整布局（减少页边距，紧凑布局）
    plt.subplots_adjust(left=0.05, right=0.95, top=0.95, bottom=0.05)
    
    # 转换为base64 (SVG格式，透明背景)
    buffer = io.BytesIO()
    plt.savefig(buffer, format='svg', bbox_inches='tight', pad_inches=0.1, dpi=600, transparent=True)
    buffer.seek(0)
    image_base64 = base64.b64encode(buffer.read()).decode('utf-8')
    plt.close()
    
    return image_base64


def generate_radar_chart_base64(my_brand_scores: dict, industry_avg_scores: dict, 
                                width=15, height=15, dpi=300):
    """
    生成GEO-STREAM五维雷达图的base64编码（SVG格式）
    对比我的品牌和行业平均值
    
    Args:
        my_brand_scores: 我的品牌的GEO-STREAM五维分数字典
            {'S': 85.5, 'T': 78.2, 'R': 82.1, 'E': 79.8, 'A': 81.3}
        industry_avg_scores: 行业平均值的GEO-STREAM五维分数字典
            {'S': 72.3, 'T': 75.6, 'R': 70.1, 'E': 73.2, 'A': 74.5}
        width: 图片宽度（英寸）
        height: 图片高度（英寸）
        dpi: 分辨率
        
    Returns:
        base64编码的图片字符串（不含data:image前缀）
    """
    # 设置图表样式 - 透明背景
    fig, ax = plt.subplots(figsize=(width, height), subplot_kw=dict(projection='polar'))
    fig.patch.set_facecolor('none')  # 透明背景
    ax.set_facecolor('none')  # 透明背景（polar坐标）
    
    # GEO-STREAM五个维度
    categories = ['语义结构化\n指数 (S)', '时间相关性\n系数 (T)', '可靠信源\n验证 (R)', 
                  '用户共鸣\n指数 (E)', '内容一致性\n评分 (A)']
    N = len(categories)
    
    # 计算角度（均匀分布在圆周上）
    angles = [n / float(N) * 2 * np.pi for n in range(N)]
    angles += angles[:1]  # 闭合图形
    
    # 提取分数
    my_brand_values = [
        my_brand_scores.get('S', 0),
        my_brand_scores.get('T', 0),
        my_brand_scores.get('R', 0),
        my_brand_scores.get('E', 0),
        my_brand_scores.get('A', 0)
    ]
    my_brand_values += my_brand_values[:1]  # 闭合图形
    
    industry_avg_values = [
        industry_avg_scores.get('S', 0),
        industry_avg_scores.get('T', 0),
        industry_avg_scores.get('R', 0),
        industry_avg_scores.get('E', 0),
        industry_avg_scores.get('A', 0)
    ]
    industry_avg_values += industry_avg_values[:1]  # 闭合图形
    
    # 绘制雷达图
    # 我的品牌 - 使用金色/橙色，实线
    ax.plot(angles, my_brand_values, 'o-', linewidth=3, label='我的品牌', 
            color='#f39c12', markersize=10, markerfacecolor='#f39c12', 
            markeredgecolor='white', markeredgewidth=2)
    ax.fill(angles, my_brand_values, alpha=0.25, color='#f39c12')
    
    # 行业平均值 - 使用蓝色，虚线
    ax.plot(angles, industry_avg_values, 'o--', linewidth=3, label='行业平均值', 
            color='#3498db', markersize=10, markerfacecolor='#3498db', 
            markeredgecolor='white', markeredgewidth=2, dashes=(6, 4))
    ax.fill(angles, industry_avg_values, alpha=0.15, color='#3498db')
    
    # 设置角度标签 - 增大字体
    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(categories, fontsize=16, fontweight='bold',
                      fontfamily=chinese_font if chinese_font else 'sans-serif',
                      color='#2c3e50')
    
    # 设置径向标签（0-100分）- 增大字体
    ax.set_ylim(0, 110)  # 增加上限，为标签留出空间
    ax.set_yticks([20, 40, 60, 80, 100])
    ax.set_yticklabels(['20', '40', '60', '80', '100'], fontsize=14, fontweight='bold',
                      color='#7f8c8d', fontfamily=chinese_font if chinese_font else 'sans-serif')
    ax.grid(True, linestyle='--', linewidth=1, alpha=0.6, color='#bdc3c7')
    
    # 添加数值标签 - 优化位置，所有标签都在外侧，避免重叠
    for i, (angle, my_val, ind_val) in enumerate(zip(angles[:-1], my_brand_values[:-1], industry_avg_values[:-1])):
        # 计算差值，决定标签位置
        diff = abs(my_val - ind_val)
        max_val = max(my_val, ind_val)
        min_val = min(my_val, ind_val)
        
        # 确定哪个值更大
        my_is_larger = my_val >= ind_val
        
        if diff < 15:
            # 差值小，需要错开显示，避免重叠
            # 较大的值标签在上方外侧，较小的值标签在下方外侧（不侵占内部）
            if my_is_larger:
                # 我的品牌值更大
                ax.text(angle, max_val + 10, f'{my_val:.1f}', ha='center', va='bottom',
                       fontsize=13, fontweight='bold', color='#f39c12',
                       fontfamily=chinese_font if chinese_font else 'sans-serif',
                       zorder=10)
                # 行业平均值标签在下方外侧（不侵占内部）
                ax.text(angle, min_val - 10, f'{ind_val:.1f}', ha='center', va='top',
                       fontsize=13, fontweight='bold', color='#3498db',
                       fontfamily=chinese_font if chinese_font else 'sans-serif',
                       zorder=10)
            else:
                # 行业平均值更大
                ax.text(angle, max_val + 10, f'{ind_val:.1f}', ha='center', va='bottom',
                       fontsize=13, fontweight='bold', color='#3498db',
                       fontfamily=chinese_font if chinese_font else 'sans-serif',
                       zorder=10)
                # 我的品牌标签在下方外侧（不侵占内部）
                ax.text(angle, min_val - 10, f'{my_val:.1f}', ha='center', va='top',
                       fontsize=13, fontweight='bold', color='#f39c12',
                       fontfamily=chinese_font if chinese_font else 'sans-serif',
                       zorder=10)
        else:
            # 差值足够大，两个标签都显示在外侧上方，垂直排列
            # 较大的值在上方
            if my_is_larger:
                ax.text(angle, max_val + 12, f'{my_val:.1f}', ha='center', va='bottom',
                       fontsize=13, fontweight='bold', color='#f39c12',
                       fontfamily=chinese_font if chinese_font else 'sans-serif',
                       zorder=10)
                ax.text(angle, min_val + 8, f'{ind_val:.1f}', ha='center', va='bottom',
                       fontsize=13, fontweight='bold', color='#3498db',
                       fontfamily=chinese_font if chinese_font else 'sans-serif',
                       zorder=10)
            else:
                ax.text(angle, max_val + 12, f'{ind_val:.1f}', ha='center', va='bottom',
                       fontsize=13, fontweight='bold', color='#3498db',
                       fontfamily=chinese_font if chinese_font else 'sans-serif',
                       zorder=10)
                ax.text(angle, min_val + 8, f'{my_val:.1f}', ha='center', va='bottom',
                       fontsize=13, fontweight='bold', color='#f39c12',
                       fontfamily=chinese_font if chinese_font else 'sans-serif',
                       zorder=10)
    
    # 添加图例 - 增大字体
    legend = ax.legend(loc='upper right', bbox_to_anchor=(1.15, 1.05), fontsize=22,
                      frameon=True, fancybox=True, shadow=True)
    # 设置图例字体 - 增大
    if chinese_font:
        from matplotlib.font_manager import FontProperties
        font_prop = FontProperties(family=chinese_font, size=16, weight='bold')
        for text in legend.get_texts():
            text.set_fontproperties(font_prop)
    
    # 调整布局（减少页边距，紧凑布局）
    plt.subplots_adjust(left=0.05, right=0.95, top=0.95, bottom=0.05)
    
    # 转换为base64 (SVG格式，透明背景)
    buffer = io.BytesIO()
    plt.savefig(buffer, format='svg', bbox_inches='tight', pad_inches=0.1, dpi=dpi, transparent=True)
    buffer.seek(0)
    image_base64 = base64.b64encode(buffer.read()).decode('utf-8')
    plt.close(fig)
    
    return image_base64


def generate_sankey_chart_base64(source_distribution_data, width=1400, height=900, dpi=600):
    """
    生成桑基图（信源流向图）的base64编码（SVG格式）
    显示信源到模型的流量关系，使用Plotly绘制
    
    Args:
        source_distribution_data: 信源分布数据，格式：
            [
                {"name": "信源1", "value": {"模型1": 51, "模型2": 23}},
                {"name": "信源2", "value": {"模型1": 30, "模型3": 45}}
            ]
        width: 图片宽度（像素）
        height: 图片高度（像素）
        dpi: 分辨率（Plotly不使用此参数，但保留以兼容接口）
        
    Returns:
        base64编码的图片字符串（不含data:image前缀）
    """
    if not source_distribution_data:
        print("❌ source_distribution_data为空")
        return None
    
    if not isinstance(source_distribution_data, list):
        print(f"❌ source_distribution_data不是列表类型: {type(source_distribution_data)}")
        return None
    
    # 解析数据：提取所有信源和模型
    sources = []
    models = []
    flow_data = []  # [(source, model, value)]
    
    for idx, item in enumerate(source_distribution_data):
        if not isinstance(item, dict):
            print(f"⚠️  跳过非字典类型的数据项 {idx}: {type(item)}")
            continue
        
        if 'name' not in item:
            print(f"⚠️  跳过缺少'name'字段的数据项 {idx}: {list(item.keys())}")
            continue
        
        if 'value' not in item:
            print(f"⚠️  跳过缺少'value'字段的数据项 {idx}: {list(item.keys())}")
            continue
        
        source_name = item['name']
        if source_name not in sources:
            sources.append(source_name)
        
        value_dict = item['value']
        if not isinstance(value_dict, dict):
            print(f"⚠️  信源 '{source_name}' 的value不是字典类型: {type(value_dict)}")
            continue
        
        for model_name, value in value_dict.items():
            if model_name not in models:
                models.append(model_name)
            try:
                value_float = float(value)
                if value_float > 0:
                    flow_data.append((source_name, model_name, value_float))
            except (ValueError, TypeError) as e:
                print(f"⚠️  信源 '{source_name}' -> 模型 '{model_name}' 的值无法转换为数字: {value}")
                continue
    
    if not flow_data:
        print(f"❌ 没有有效的流量数据（sources: {len(sources)}, models: {len(models)}）")
        return None
    
    # 排序sources和models以便更整齐（不过滤小流量，全部展示）
    sources = sorted(list(set(sources)))
    models = sorted(list(set(models)))
    
    print(f"✅ 解析完成: {len(sources)}个信源, {len(models)}个模型, {len(flow_data)}条流量数据（全部展示）")
    
    # 构建Plotly Sankey需要的label数组（左侧信源 + 右侧模型）
    label = sources + models
    
    # 构建source和target索引数组
    source_indices = []
    target_indices = []
    values = []
    
    # 创建索引映射
    source_to_index = {source: idx for idx, source in enumerate(sources)}
    model_to_index = {model: len(sources) + idx for idx, model in enumerate(models)}
    
    # 构建连接数据（全部数据，不过滤）
    for source, model, value in flow_data:
        source_idx = source_to_index[source]
        target_idx = model_to_index[model]
        source_indices.append(source_idx)
        target_indices.append(target_idx)
        values.append(value)
    
    # 创建节点颜色数组（使用强烈对比的配色方案）
    # 左侧信源颜色：使用纯冷色系（蓝色、青色、紫色），高饱和度，与右侧形成强烈对比
    source_colors = [
        '#2563EB',  # 标准蓝色（高饱和度）
        '#1D4ED8',  # 深蓝色
        '#1E40AF',  # 更深蓝色
        '#1E3A8A',  # 深蓝
        '#4F46E5',  # 深靛蓝（高饱和度）
        '#4338CA',  # 更深靛蓝
        '#6366F1',  # 靛蓝色
        '#7C3AED',  # 深紫色（高饱和度）
        '#6D28D9',  # 更深紫色
        '#5B21B6',  # 深紫
        '#0891B2',  # 深青色（高饱和度）
        '#0E7490',  # 更深青色
        '#06B6D4',  # 青色
        '#0D9488',  # 深青绿
        '#0284C7',  # 天蓝色
        '#0369A1',  # 深天蓝
        '#075985',  # 更深天蓝
        '#0C4A6E'   # 最深天蓝
    ]
    # 右侧模型颜色：使用纯暖色系（橙色、红色、黄色、粉红），高饱和度，与左侧冷色形成强烈对比
    model_colors = [
        '#F59E0B',  # 明亮橙色（高饱和度，与蓝色强烈对比）
        '#EF4444',  # 红色（高饱和度，与蓝色强烈对比）
        '#F97316',  # 深橙色（高饱和度）
        '#DC2626',  # 深红色（高饱和度）
        '#EC4899',  # 粉红色（高饱和度）
        '#F43F5E',  # 玫瑰红（高饱和度）
        '#FB923C',  # 浅橙色
        '#EA580C',  # 橙红色（高饱和度）
        '#FBBF24',  # 金黄色
        '#FCD34D'   # 浅黄色
    ]
    
    node_color = []
    for i, source in enumerate(sources):
        node_color.append(source_colors[i % len(source_colors)])
    for i, model in enumerate(models):
        node_color.append(model_colors[i % len(model_colors)])
    
    # 为每条连线分配颜色（基于源节点颜色，添加更高透明度）
    link_color = []
    for source, model, value in flow_data:
        source_idx = source_to_index[source]
        base_color = node_color[source_idx]
        # 将RGB颜色转换为带透明度的RGBA（提高透明度，从0.4增加到0.25）
        if base_color.startswith("#"):
            r = int(base_color[1:3], 16)
            g = int(base_color[3:5], 16)
            b = int(base_color[5:7], 16)
            link_color.append(f"rgba({r}, {g}, {b}, 0.25)")  # 提高透明度（从0.4改为0.25）
        else:
            link_color.append(base_color)
    
    # 使用Plotly绘制桑基图（优化布局，使其更清晰）
    fig = go.Figure(data=[go.Sankey(
        arrangement="perpendicular",  # 使用垂直排列，更整齐
        node=dict(
            pad=35,  # 增加节点间距（从20增加到35），减少拥挤
            thickness=35,  # 增加节点厚度（从25增加到35），更容易看清标签
            line=dict(color="rgba(0,0,0,0.3)", width=1),  # 节点边框（更淡，更细）
            label=label,
            color=node_color
        ),
        link=dict(
            source=source_indices,
            target=target_indices,
            value=values,
            color=link_color,  # 使用带透明度的彩色连线
            line=dict(color="rgba(0,0,0,0)", width=0)  # 去掉连线边框（完全透明，宽度为0）
        )
    )])
    
    # 优化布局和标题（使图表更清晰易读）
    # 设置中文字体（使用和matplotlib相同的中文字体）
    plotly_font_family = chinese_font if chinese_font else 'Microsoft YaHei'
    fig.update_layout(
        font=dict(size=16, color="#2c3e50", family=plotly_font_family),  # 节点标签字体样式（支持中文，增大字体到16）
        width=width,  # 宽度
        height=height,  # 高度
        plot_bgcolor="rgba(0,0,0,0)",  # 透明背景
        paper_bgcolor="rgba(0,0,0,0)",  # 透明背景
        margin=dict(l=100, r=100, t=20, b=20)  # 增加左右边距（从80增加到100），给更大的标签留出空间
    )
    
    # 转换为base64编码的SVG字符串
    try:
        # 使用 write_image 保存为SVG（需要安装 kaleido: pip install kaleido）
        buffer = io.BytesIO()
        fig.write_image(buffer, format="svg", width=width, height=height)
        buffer.seek(0)
        image_base64 = base64.b64encode(buffer.read()).decode('utf-8')
        return image_base64
    except Exception as e:
        print(f"⚠️ 使用 write_image 保存失败: {e}")
        print("💡 请安装 kaleido: pip install kaleido")
        # 如果失败，尝试使用 to_image
        try:
            img_bytes = fig.to_image(format="svg", width=width, height=height)
            image_base64 = base64.b64encode(img_bytes).decode('utf-8')
            return image_base64
        except Exception as e2:
            print(f"❌ 保存SVG失败: {e2}")
            return None


def get_sankey_chart_from_db(task_id: str):
    """
    从数据库获取信源分布数据并生成桑基图
    
    Args:
        task_id: 任务ID
        
    Returns:
        base64编码的桑基图字符串，如果数据不存在返回None
    """
    try:
        extractor = DataExtractor()
        
        # 从数据库获取visualization_data
        result = extractor.extract_data(
            table_name='geo_reports',
            fields=['visualization_data'],
            where_clause=f"task_id = '{task_id}'"
        )
        
        if not result['success']:
            print(f"❌ 数据库查询失败: {result.get('error', '未知错误')}")
            return None
        
        if not result['data']:
            print(f"❌ 未找到task_id={task_id}的报告数据")
            return None
        
        visualization_data_str = result['data'][0].get('visualization_data')
        if not visualization_data_str:
            print(f"❌ visualization_data字段为空")
            return None
        
        # 解析JSON数据
        try:
            visualization_data = json.loads(visualization_data_str)
        except json.JSONDecodeError as e:
            print(f"❌ JSON解析失败: {str(e)}")
            print(f"   数据预览: {visualization_data_str[:200]}...")
            return None
        
        # 获取source_distribution
        source_distribution = visualization_data.get('source_distribution')
        
        # 检查数据是否存在
        if source_distribution is None:
            print(f"❌ source_distribution字段不存在")
            print(f"   visualization_data的键: {list(visualization_data.keys())}")
            return None
        
        if not isinstance(source_distribution, list):
            print(f"❌ source_distribution不是列表类型，而是: {type(source_distribution)}")
            return None
        
        if len(source_distribution) == 0:
            print(f"❌ source_distribution列表为空")
            return None
        
        # 打印调试信息
        print(f"✅ 找到 {len(source_distribution)} 个信源数据")
        for i, item in enumerate(source_distribution[:3]):  # 只显示前3个
            if isinstance(item, dict):
                print(f"   信源{i+1}: {item.get('name', 'N/A')}, 模型数: {len(item.get('value', {}))}")
        
        # 生成桑基图
        sankey_chart_base64 = generate_sankey_chart_base64(source_distribution)
        
        if not sankey_chart_base64:
            print(f"❌ 桑基图生成函数返回None")
            return None
        
        return sankey_chart_base64
        
    except Exception as e:
        print(f"❌ 生成桑基图失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return None


def get_radar_chart_from_db(task_id: str):
    """
    从数据库获取GEO-STREAM数据并生成雷达图
    
    Args:
        task_id: 任务ID
        
    Returns:
        base64编码的雷达图字符串，如果数据不存在返回None
    """
    extractor = DataExtractor()
    
    # 从数据库获取aggregated_data
    result = extractor.extract_data(
        table_name='geo_reports',
        fields=['aggregated_data'],
        where_clause=f"task_id = '{task_id}'"
    )
    
    if not result['success'] or not result['data']:
        return None
    
    aggregated_data_str = result['data'][0].get('aggregated_data')
    if not aggregated_data_str:
        return None
    
    try:
        aggregated_data = json.loads(aggregated_data_str)
        brand_geo_scores = aggregated_data.get('brand_geo_scores', {})
        industry_avg_scores = aggregated_data.get('industry_avg_geo_scores', {})
        my_brand = aggregated_data.get('statistics', {}).get('my_brand')
        
        if not my_brand or my_brand not in brand_geo_scores:
            return None
        
        my_brand_scores = brand_geo_scores[my_brand]
        
        # 如果没有行业平均值，尝试计算
        if not industry_avg_scores:
            competitor_scores = []
            for brand, scores in brand_geo_scores.items():
                if brand != my_brand:
                    competitor_scores.append(scores)
            
            if competitor_scores:
                industry_avg_scores = {
                    'S': round(np.mean([s.get('S', 0) for s in competitor_scores]), 1),
                    'T': round(np.mean([s.get('T', 0) for s in competitor_scores]), 1),
                    'R': round(np.mean([s.get('R', 0) for s in competitor_scores]), 1),
                    'E': round(np.mean([s.get('E', 0) for s in competitor_scores]), 1),
                    'A': round(np.mean([s.get('A', 0) for s in competitor_scores]), 1)
                }
            else:
                # 如果没有竞品，使用我的品牌分数减去10
                industry_avg_scores = {
                    'S': max(0, my_brand_scores.get('S', 0) - 10),
                    'T': max(0, my_brand_scores.get('T', 0) - 10),
                    'R': max(0, my_brand_scores.get('R', 0) - 10),
                    'E': max(0, my_brand_scores.get('E', 0) - 10),
                    'A': max(0, my_brand_scores.get('A', 0) - 10)
                }
        
        # 生成雷达图
        radar_chart_base64 = generate_radar_chart_base64(my_brand_scores, industry_avg_scores)
        return radar_chart_base64
        
    except Exception as e:
        print(f"生成雷达图失败: {str(e)}")
        return None


def generate_charts_for_report(task_id: str, top_n: int = 10, save_to_file: bool = False):
    """
    为指定报告生成图表
    
    Args:
        task_id: 任务ID（唯一标识）
        top_n: 显示前N个品牌
        save_to_file: 是否同时保存到文件
        
    Returns:
        dict: {
            'bar_chart_base64': base64编码的柱状图,
            'pie_chart_base64': base64编码的饼图,
            'bar_chart_path': 柱状图文件路径（如果save_to_file=True）,
            'pie_chart_path': 饼图文件路径（如果save_to_file=True）
        }
    """
    # 从数据库获取数据（包含my_brand）
    brands, counts, percentages, my_brand = get_top_brands_from_db(task_id, top_n)
    
    # 获取所有品牌数据（用于计算排名）
    extractor = DataExtractor()
    result = extractor.extract_data(
        table_name='geo_reports',
        fields=['visualization_data'],
        where_clause=f"task_id = '{task_id}'"
    )
    
    all_brands_data = []
    my_brand_count = None
    my_brand_rank = None
    
    if result['success'] and result['data']:
        visualization_data_str = result['data'][0].get('visualization_data')
        if visualization_data_str:
            visualization_data = json.loads(visualization_data_str)
            all_brands_data = visualization_data.get('top_brands', [])
            
            # 查找我的品牌的数据
            if my_brand:
                for brand_data in all_brands_data:
                    if brand_data.get('brand') == my_brand:
                        my_brand_count = brand_data.get('count', 0)
                        break
                
                # 计算排名（按count排序）
                sorted_all_brands = sorted(all_brands_data, key=lambda x: x.get('count', 0), reverse=True)
                for rank, brand_data in enumerate(sorted_all_brands, start=1):
                    if brand_data.get('brand') == my_brand:
                        my_brand_rank = rank
                        break
    
    # 为柱状图过滤掉"其他"项，并处理"我的品牌"
    bar_brands = []
    bar_counts = []
    my_brand_in_top = False
    
    for brand, count in zip(brands, counts):
        if brand != '其他':
            bar_brands.append(brand)
            bar_counts.append(count)
            if my_brand and brand == my_brand:
                my_brand_in_top = True
    
    # 如果我的品牌不在前10中，需要查找并添加
    if my_brand and not my_brand_in_top:
        # 从所有品牌数据中查找我的品牌
        for brand_data in all_brands_data:
            if brand_data.get('brand') == my_brand:
                # 找到我的品牌，添加到柱状图末尾
                bar_brands.append(my_brand)
                bar_counts.append(brand_data.get('count', 0))
                break

    bar_chart_base64 = generate_bar_chart_base64(bar_brands, bar_counts, my_brand=my_brand,
                                                 my_brand_count=my_brand_count, 
                                                 my_brand_rank=my_brand_rank,
                                                 all_brands_data=all_brands_data)
    pie_chart_base64 = generate_pie_chart_base64(brands, percentages, my_brand=my_brand)
    
    result = {
        'bar_chart_base64': bar_chart_base64,
        'pie_chart_base64': pie_chart_base64
    }
    
    # 如果需要保存到文件
    if save_to_file:
        # 创建输出目录
        output_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'static', 'temp', 'charts')
        os.makedirs(output_dir, exist_ok=True)
        
        # 保存柱状图（SVG格式）
        task_id_short = task_id[:8] if len(task_id) > 8 else task_id
        bar_path = os.path.join(output_dir, f'task_{task_id_short}_bar_chart.svg')
        with open(bar_path, 'wb') as f:
            f.write(base64.b64decode(bar_chart_base64))
        result['bar_chart_path'] = bar_path
        # 保存饼图（SVG格式）
        pie_path = os.path.join(output_dir, f'task_{task_id_short}_pie_chart.svg')
        with open(pie_path, 'wb') as f:
            f.write(base64.b64decode(pie_chart_base64))
        result['pie_chart_path'] = pie_path

    return result


def get_chart_html_elements(task_id: str, top_n: int = 10):
    """
    生成图表的HTML元素字符串，用于插入PDF
    
    Args:
        task_id: 任务ID（唯一标识）
        top_n: 显示前N个品牌
        
    Returns:
        HTML字符串，包含两个图表的img标签
    """
    charts = generate_charts_for_report(task_id, top_n)
    
    # 获取雷达图
    radar_chart_base64 = get_radar_chart_from_db(task_id)
    radar_html = ""
    if radar_chart_base64:
        radar_html = f"""
        <div class="chart-section" style="margin-bottom: 40px; page-break-inside: avoid;">
            <h3 style="text-align: center; margin-bottom: 20px; font-size: 16pt; color: #2c3e50;">
                GEO-STREAM 五维对比分析
            </h3>
            <div style="text-align: center;">
                <img src="data:image/svg+xml;base64,{radar_chart_base64}" 
                     style="max-width: 100%; height: auto; border: 1px solid #ddd; border-radius: 4px;" 
                     alt="GEO-STREAM五维雷达图" />
            </div>
        </div>
        """
    
    # 获取桑基图
    sankey_chart_base64 = get_sankey_chart_from_db(task_id)
    sankey_html = ""
    if sankey_chart_base64:
        sankey_html = f"""
        <div class="chart-section" style="margin-bottom: 40px; page-break-inside: avoid;">
            <h3 style="text-align: center; margin-bottom: 20px; font-size: 16pt; color: #2c3e50;">
                大模型 LLM 信源流量溯源
            </h3>
            <div style="text-align: center;">
                <img src="data:image/svg+xml;base64,{sankey_chart_base64}" 
                     style="max-width: 100%; height: auto; border: 1px solid #ddd; border-radius: 4px;" 
                     alt="信源流量桑基图" />
            </div>
        </div>
        """
    
    html = f"""
    <div class="charts-container" style="margin: 30px 0; page-break-inside: avoid;">
        {radar_html}
        {sankey_html}
        <div class="chart-section" style="margin-bottom: 40px;">
            <h3 style="text-align: center; margin-bottom: 20px; font-size: 16pt; color: #2c3e50;">
                Top Brands 提及次数对比
            </h3>
            <div style="text-align: center;">
                <img src="data:image/svg+xml;base64,{charts['bar_chart_base64']}" 
                     style="max-width: 100%; height: auto; border: 1px solid #ddd; border-radius: 4px;" 
                     alt="品牌提及次数柱状图" />
            </div>
        </div>
        
        <div class="chart-section" style="margin-bottom: 40px; page-break-inside: avoid;">
            <h3 style="text-align: center; margin-bottom: 20px; font-size: 16pt; color: #2c3e50;">
                Top Brands 百分比分布
            </h3>
            <div style="text-align: center;">
                <img src="data:image/svg+xml;base64,{charts['pie_chart_base64']}" 
                     style="max-width: 100%; height: auto; border: 1px solid #ddd; border-radius: 4px;" 
                     alt="品牌百分比饼图" />
            </div>
        </div>
    </div>
    """
    return html


def generate_spiral_chart_base64(brand_perception_data, width=1200, height=800):
    """
    生成品牌认知海螺图的base64编码（SVG格式，使用Plotly）
    
    Args:
        brand_perception_data: 品牌认知数据列表
            [{"category": "政务AI中枢", "value": 92, "desc": "城市级大模型统一调度平台", "group": "Tech"}, ...]
        width: 图片宽度（像素）
        height: 图片高度（像素）
        
    Returns:
        base64编码的SVG图片字符串（不含data:image前缀），如果失败则返回None
    """
    try:
        if not brand_perception_data or len(brand_perception_data) == 0:
            print("❌ brand_perception_data为空")
            return None
        
        # 设置中文字体（使用和matplotlib相同的中文字体）
        plotly_font_family = chinese_font if chinese_font else 'Microsoft YaHei'
        
        # 生成紫色渐变颜色函数（高分深色，低分浅色）
        def get_purple_gradient(value, min_val=0, max_val=100):
            """
            根据value值生成紫色渐变
            高分（value=max_val）：深紫色（最深）#4c1d95 (RGB: 76, 29, 149)
            低分（value=min_val）：浅紫色（最浅）#c4b5fd (RGB: 196, 181, 253)
            """
            normalized = (value - min_val) / (max_val - min_val) if max_val > min_val else 0
            normalized = max(0, min(1, normalized))  # 确保在0-1范围内
            
            # 紫色渐变范围（RGB值）- 从深到浅
            # 最深紫色（高分）：#4c1d95 (RGB: 76, 29, 149)
            # 最浅紫色（低分）：#c4b5fd (RGB: 196, 181, 253)
            
            # 直接线性插值：normalized=1时最深，normalized=0时最浅
            # 反向计算：高分时normalized接近1，颜色深（RGB值小）
            r = int(76 + (196 - 76) * (1 - normalized))  # 高分时r=76（深），低分时r=196（浅）
            g = int(29 + (181 - 29) * (1 - normalized))  # 高分时g=29（深），低分时g=181（浅）
            b = int(149 + (253 - 149) * (1 - normalized))  # 高分时b=149（深），低分时b=253（浅）
            
            return f'rgb({r},{g},{b})'
        
        # 按value排序
        sorted_data = sorted(brand_perception_data, key=lambda x: x.get('value', 0), reverse=True)
        
        # 找到分数最高的项
        top_item = sorted_data[0] if sorted_data else None
        
        # 准备极坐标数据
        categories = [item.get('category', '') for item in sorted_data]
        values = [item.get('value', 0) for item in sorted_data]
        groups = [item.get('group', '') for item in sorted_data]
        
        # 使用紫色渐变（根据value值）
        if values:
            min_val = min(values)
            max_val = max(values)
            colors = [get_purple_gradient(val, min_val, max_val) for val in values]
        else:
            colors = ['#7c3aed'] * len(sorted_data)
        
        # 动态计算角度（根据实际数据个数均匀分布在360度上）
        num_items = len(sorted_data)  # 数据个数不固定，可能是17、18、20等
        if num_items == 0:
            print("❌ 没有有效数据")
            return None
        
        # 计算每个扇形的角度范围（360度平均分配）
        angle_span = 360 / num_items
        # 计算每个扇形的中心角度
        # 从一个小角度开始，避免0度位置（旋转90度后会到90度位置）有扇形边界
        start_offset = angle_span / 2  # 偏移半个扇形宽度，让0度位置在扇形中间而不是边界
        angles = np.linspace(start_offset, 360 + start_offset, num_items, endpoint=False)
        
        # 创建极坐标图
        fig = go.Figure()
        
        # 内半径和外半径
        r_inner = 15
        r_max = 80
        
        # 添加每一片（使用极坐标条形图）
        for i, (category, value, angle, color) in enumerate(zip(categories, values, angles, colors)):
            # 计算半径（根据value）
            r_outer = r_inner + (value / 100) * (r_max - r_inner)
            
            # 计算角度范围（动态计算，根据实际数据个数）
            start_angle = angle - angle_span / 2
            end_angle = angle + angle_span / 2
            
            # 创建扇形数据点
            theta_points = np.linspace(start_angle, end_angle, 20)
            r_points = np.concatenate([[r_inner], [r_outer] * len(theta_points), [r_inner]])
            theta_full = np.concatenate([[start_angle], theta_points, [end_angle]])
            
            # 添加扇形（保留白色边框，通过角度偏移避免90°位置出现白线）
            fig.add_trace(go.Scatterpolar(
                r=r_points,
                theta=theta_full,
                mode='lines',
                fill='toself',
                fillcolor=color,
                line=dict(color='white', width=2),  # 保留白色边框，分隔不同扇形
                name=category,
                hovertemplate=f'<b>{category}</b><br>分数: {value}<br>分组: {groups[i]}<extra></extra>',
                showlegend=False
            ))
            
            # 添加标签文本（放在最外边缘）
            label_r = r_outer + 5  # 标签放在扇形最外面，稍微超出一点
            label_theta = angle
            
            # 使用text模式添加标签
            fig.add_trace(go.Scatterpolar(
                r=[label_r],
                theta=[label_theta],
                mode='text',
                text=[category],
                textfont=dict(
                    size=max(10, min(14, int(11 + value/25))),  # 根据value调整字体大小
                    color='#1e293b',  # 深色文字，在白色背景上更清晰
                    family=plotly_font_family,  # 使用中文字体
                    weight='bold'
                ),
                textposition='middle center',
                showlegend=False,
                hoverinfo='skip'
            ))
        
        # 设置极坐标布局
        fig.update_layout(
            polar=dict(
                radialaxis=dict(
                    visible=True,
                    range=[0, r_max + 15],  # 增加范围以容纳外部标签
                    showticklabels=False,
                    showgrid=False,  # 去掉网格线，不遮挡数据
                    showline=False,  # 去掉轴线
                    gridcolor='rgba(200,200,200,0.3)',
                    gridwidth=1,
                    ticks='',
                    linecolor='rgba(0,0,0,0)'  # 轴线颜色透明
                ),
                angularaxis=dict(
                    visible=True,
                    showticklabels=False,
                    showgrid=False,  # 去掉网格线，不遮挡数据
                    showline=False,  # 去掉轴线，避免90°位置出现白线
                    gridcolor='rgba(200,200,200,0.3)',
                    gridwidth=1,
                    rotation=90,  # 保持90度旋转
                    direction='counterclockwise',
                    ticks='',
                    linecolor='rgba(0,0,0,0)'  # 轴线颜色透明
                ),
                bgcolor='rgba(0,0,0,0)'  # 透明背景
            ),
            showlegend=False,
            width=width,
            height=height,
            paper_bgcolor='rgba(0,0,0,0)',  # 透明背景
            plot_bgcolor='rgba(0,0,0,0)',  # 透明背景
            margin=dict(l=5, r=5, t=5, b=5),  # 减少边距，紧凑布局
            font=dict(family=plotly_font_family)  # 全局设置中文字体
        )
        
        # 在左下角添加最高分描述框（纯白色，无阴影，无边框）
        if top_item:
            # 纯白色文本框，独立显示，不与螺旋图连接
            fig.add_annotation(
                x=0.03,  # 左下角x位置（相对于paper，0-1范围）
                y=0.03,  # 左下角y位置（相对于paper，0-1范围）
                xref='paper',
                yref='paper',
                text=f"<b>🏆 最高分认知点</b><br><br><b style='color:#4c1d95; font-size:16px;'>{top_item.get('category', '')}</b><br><br>{top_item.get('desc', '')}<br><br>分数: <b style='color:#7c3aed; font-size:20px;'>{top_item.get('value', 0)}</b>",
                showarrow=False,
                font=dict(size=13, color='#1e293b', family=plotly_font_family),  # 使用中文字体
                align='left',
                bgcolor='rgba(255,255,255,1)',  # 纯白色背景
                bordercolor='rgba(0,0,0,0)',  # 无边框（透明）
                borderwidth=0,  # 边框宽度为0
                borderpad=20,  # 内边距
                xanchor='left',
                yanchor='bottom'
            )
        
        # 转换为base64编码的SVG字符串（和其他图表一样）
        try:
            # 使用 write_image 保存为SVG（需要安装 kaleido: pip install kaleido）
            buffer = io.BytesIO()
            fig.write_image(buffer, format="svg", width=width, height=height)
            buffer.seek(0)
            image_base64 = base64.b64encode(buffer.read()).decode('utf-8')
            return image_base64
        except Exception as e:
            print(f"⚠️ 使用 write_image 保存SVG失败: {e}")
            print("💡 请安装 kaleido: pip install kaleido")
            # 如果失败，尝试使用 to_image
            try:
                img_bytes = fig.to_image(format="svg", width=width, height=height)
                image_base64 = base64.b64encode(img_bytes).decode('utf-8')
                return image_base64
            except Exception as e2:
                print(f"❌ 保存SVG失败: {e2}")
                return None
            
    except Exception as e:
        print(f"❌ 生成海螺图失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return None


def get_spiral_chart_from_db(task_id: str):
    """
    从数据库获取brand_perception数据并生成海螺图
    
    Args:
        task_id: 任务ID
        
    Returns:
        base64编码的SVG图片字符串（不含data:image前缀），如果数据不存在返回None
    """
    try:
        extractor = DataExtractor()
        
        # 从数据库获取visualization_data
        result = extractor.extract_data(
            table_name='geo_reports',
            fields=['visualization_data'],
            where_clause=f"task_id = '{task_id}'"
        )
        
        if not result['success']:
            print(f"❌ 数据库查询失败: {result.get('error', '未知错误')}")
            return None
        
        if not result['data']:
            print(f"❌ 未找到task_id={task_id}的报告数据")
            return None
        
        visualization_data_str = result['data'][0].get('visualization_data')
        if not visualization_data_str:
            print(f"❌ visualization_data字段为空")
            return None
        
        # 解析JSON数据
        try:
            visualization_data = json.loads(visualization_data_str)
        except json.JSONDecodeError as e:
            print(f"❌ JSON解析失败: {str(e)}")
            print(f"   数据预览: {visualization_data_str[:200]}...")
            return None
        
        # 获取brand_perception
        brand_perception_data = visualization_data.get('brand_perception')
        
        # 检查数据是否存在
        if brand_perception_data is None:
            print(f"❌ brand_perception字段不存在")
            print(f"   visualization_data的键: {list(visualization_data.keys())}")
            return None
        
        if not isinstance(brand_perception_data, list):
            print(f"❌ brand_perception不是列表类型，而是: {type(brand_perception_data)}")
            return None
        
        if len(brand_perception_data) == 0:
            print(f"❌ brand_perception列表为空")
            return None
        
        # 打印调试信息
        print(f"✅ 找到 {len(brand_perception_data)} 个品牌认知数据")
        for i, item in enumerate(brand_perception_data[:3]):  # 只显示前3个
            if isinstance(item, dict):
                print(f"   认知点{i+1}: {item.get('category', 'N/A')}, 分数: {item.get('value', 0)}")
        
        # 生成海螺图
        spiral_chart_base64 = generate_spiral_chart_base64(brand_perception_data)
        
        if not spiral_chart_base64:
            print(f"❌ 海螺图生成函数返回None")
            return None
        
        return spiral_chart_base64
        
    except Exception as e:
        print(f"❌ 生成海螺图失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return None


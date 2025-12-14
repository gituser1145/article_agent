from PIL import ImageFont
import os
import html

old_path = os.environ.get("DYLD_LIBRARY_PATH", "")
# 设置新的路径：将 /opt/homebrew/lib 加在最前面，并用冒号分隔
new_path_fragment = "/opt/homebrew/lib"
if old_path:
    os.environ["DYLD_LIBRARY_PATH"] = f"{new_path_fragment}:{old_path}"
else:
    # 如果原本没有这个变量，直接设置即可
    os.environ["DYLD_LIBRARY_PATH"] = new_path_fragment

def get_text_width(font, text):
    """文本宽度计算"""
    if hasattr(font, 'getlength'):
        return font.getlength(text)
    else:
        return font.getsize(text)[0]


def get_font_metrics(font):
    """获取字体的上升及下降数据"""
    if hasattr(font, 'getmetrics'):
        return font.getmetrics()
    else:
        return (font.size, 0)


def generate_responsive_svg_text(
        x: float,
        y: float,
        width: float,
        height: float,
        text_content: str,
        font_family: str = "Arial",
        font_size: int = 20,
        text_color: str = "#43454a",
        line_height_factor: float = 1.4,
        font_path: str = None,
        safety_margin: int = 15
) -> str:
    """
    生成响应式 SVG 文本元素，能够根据容器尺寸自动换行

    Args:
        x: 文本容器左上角相对于 SVG 画布的水平坐标
        y: 文本容器左上角相对于 SVG 画布的垂直坐标
        width: 文本容器的宽度（像素）
        height: 文本容器的高度（像素）
        text_content: 需要渲染的文本字符串
        font_family: CSS 字体族名称，用于在浏览器中渲染文本时指定字体
        font_size: 字体大小（像素）
        text_color: 文本颜色，采用十六进制颜色值格式
        line_height_factor: 行高因子，用于计算实际行高，避免文本行间过于紧凑或松散
        font_path: 本地字体文件路径，用于精确计算文本尺寸，特别是中文字体
        safety_margin: 右侧安全边距（像素），用于补偿 Pillow 库计算文本宽度时的不准确性，
                      确保文本不会因为计算误差而在 PDF 或其他输出格式中被容器边缘裁剪

    Returns:
        str: 包含自动换行文本的 SVG 片段字符串
    """

    # 1. 字体加载逻辑 (同前，略微简化)
    font = None
    if font_path and os.path.exists(font_path):
        try:
            font = ImageFont.truetype(font_path, font_size)
        except:
            pass

    if font is None:
        # 尝试自动查找中文字体
        fallback_fonts = [
            "/Users/yangqikeji/PycharmProjects/geo-studio/backend/fonts/MicrosoftYaHei.ttf",  # 微软雅黑
        ]
        for path in fallback_fonts:
            if os.path.exists(path):
                try:
                    font = ImageFont.truetype(path, font_size)
                    break
                except:
                    continue

    if font is None:
        print("Warning: Using default bitmap font. Dimensions will be highly inaccurate.")
        font = ImageFont.load_default()

    # 2. 计算有效宽度 (容器宽度 - 安全边距)
    effective_width = width - safety_margin

    # 3. 基础指标计算
    ascent, descent = get_font_metrics(font)
    line_height = font_size * line_height_factor
    baseline_y = y + ascent
    max_lines = int(height / line_height)

    # 4. 换行核心逻辑
    wrapped_lines = []

    # 按换行符分割段落
    paragraphs = text_content.split('\n')

    for paragraph in paragraphs:
        if len(wrapped_lines) >= max_lines:
            break

        current_line = ""
        current_width = 0

        # 将段落打散成字符列表
        chars = list(paragraph)

        for char in chars:
            char_w = get_text_width(font, char)

            # 检查：(当前行宽 + 新字宽) 是否超过 (有效宽度)
            if current_width + char_w <= effective_width:
                current_line += char
                current_width += char_w
            else:
                # 需要换行
                # 如果当前行不是空的，存入结果
                if current_line:
                    wrapped_lines.append(current_line)

                # 检查高度是否溢出
                if len(wrapped_lines) >= max_lines:
                    current_line = ""
                    break

                    # 新起一行，放入当前这个放不下的字
                current_line = char
                current_width = char_w

        # 处理段落剩余部分
        if current_line and len(wrapped_lines) < max_lines:
            wrapped_lines.append(current_line)

    # 5. 构建 SVG
    escaped_lines = [html.escape(line) for line in wrapped_lines]

    tspan_list = []
    for index, line_text in enumerate(escaped_lines):
        dy = 0 if index == 0 else line_height
        tspan_list.append(f'<tspan x="{x}" dy="{dy}">{line_text}</tspan>')

    content_inner = "\n".join(tspan_list)
    clip_id = f"clip_{x}_{y}_{width}_{height}"

    # 注意：ClipPath 仍然使用原始 width，但文字排版使用的是 effective_width
    svg_template = f"""
    <defs>
        <clipPath id="{clip_id}">
            <rect x="{x}" y="{y}" width="{width}" height="{height}" />
        </clipPath>
    </defs>
    <g clip-path="url(#{clip_id})">
        <text x="{x}" y="{baseline_y}" 
              style="font-family: {font_family}; font-size: {font_size}px; fill: {text_color};">
            {content_inner}
        </text>
    </g>
    """

    return svg_template


# ================= 测试代码 =================
if __name__ == "__main__":
    text = "这是一个测试文本。由于不同字体渲染引擎的差异，文字可能会比预期的更宽。加上Safety Margin后，即使Python算窄了，右边也有留白，不会被切掉。"

    svg_code = generate_responsive_svg_text(
        x=97.238353,
        y=185.81175,
        width=1200,
        height=200,
        text_content=text,
        font_family="MicrosoftYaHei",  # 用于显示的字体名
        font_size=20,
        text_color="#000000",
        safety_margin=20  # 预留 20px 空白
    )

    svg_file = f"""<svg xmlns="http://www.w3.org/2000/svg" width="1500" height="800">
        <g fill="#506dfc" fill-opacity="1">
            {svg_code}
        </g>
    </svg>"""

    # 生成 PDF 以验证
    try:
        from cairosvg import svg2pdf

        svg2pdf(bytestring=svg_file.encode('utf-8'), write_to="fixed_output.pdf")
        print("PDF 生成成功，请检查右侧文字是否完整。")
    except Exception as e:
        print(f"PDF 生成错误: {e}")

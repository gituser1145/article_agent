"""
测试图表生成功能
使用task_id从数据库读取数据并生成图表
"""
import sys
import os
import base64
# 添加父目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from db_extractor.chart_generator import (
    generate_charts_for_report, 
    get_chart_html_elements,
    get_radar_chart_from_db,
    generate_radar_chart_base64,
    get_sankey_chart_from_db,
    get_spiral_chart_from_db
)
from db_extractor.extractor import DataExtractor
import json


def get_sample_task_id():
    """从数据库获取一个示例task_id用于测试"""
    extractor = DataExtractor()
    result = extractor.extract_data(
        table_name='geo_reports',
        fields=['task_id'],
        limit=1
    )
    
    if result['success'] and result['data']:
        return result['data'][0]['task_id']
    return None


def test_chart_generation(task_id=None):
    """
    测试图表生成
    
    Args:
        task_id: 任务ID，如果为None则自动从数据库获取一个
    """
    # 如果没有提供task_id，从数据库获取一个
    if task_id is None:
        task_id = get_sample_task_id()
        if not task_id:
            print("❌ 错误: 数据库中没有可用的报告数据")
            return
    
    print("=" * 80)
    print(f"测试图表生成 - 任务ID: {task_id}")
    print("=" * 80)
    
    # try:
    #     # 测试1: 生成图表并保存到文件
    #     print("\n1. 生成图表并保存到文件...")
    #     charts = generate_charts_for_report(task_id, top_n=10, save_to_file=True)
        
    #     print(f"✅ 柱状图已生成 (base64长度: {len(charts['bar_chart_base64'])} 字符)")
    #     print(f"✅ 饼图已生成 (base64长度: {len(charts['pie_chart_base64'])} 字符)")
        
    #     if 'bar_chart_path' in charts:
    #         print(f"✅ 柱状图已保存: {charts['bar_chart_path']}")
    #     if 'pie_chart_path' in charts:
    #         print(f"✅ 饼图已保存: {charts['pie_chart_path']}")
        
    #     # 测试2: 生成雷达图
    #     print("\n2. 生成雷达图...")
    #     radar_chart_base64 = get_radar_chart_from_db(task_id)
        
    #     if radar_chart_base64:
    #         print(f"✅ 雷达图已生成 (base64长度: {len(radar_chart_base64)} 字符)")
            
    #         # 保存雷达图到文件
    #         output_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'static', 'temp', 'charts')
    #         os.makedirs(output_dir, exist_ok=True)
    #         task_id_short = task_id[:8] if len(task_id) > 8 else task_id
    #         radar_path = os.path.join(output_dir, f'task_{task_id_short}_radar_chart.svg')
            
    #         import base64
    #         with open(radar_path, 'wb') as f:
    #             f.write(base64.b64decode(radar_chart_base64))
    #         print(f"✅ 雷达图已保存: {radar_path}")
            
    #         # 显示数据信息
    #         extractor = DataExtractor()
    #         result = extractor.extract_data(
    #             table_name='geo_reports',
    #             fields=['aggregated_data'],
    #             where_clause=f"task_id = '{task_id}'"
    #         )
    #         if result['success'] and result['data']:
    #             aggregated_data = json.loads(result['data'][0]['aggregated_data'])
    #             my_brand = aggregated_data.get('statistics', {}).get('my_brand')
    #             brand_geo_scores = aggregated_data.get('brand_geo_scores', {})
    #             industry_avg_scores = aggregated_data.get('industry_avg_geo_scores', {})
                
    #             if my_brand and my_brand in brand_geo_scores:
    #                 my_scores = brand_geo_scores[my_brand]
    #                 print(f"\n📊 我的品牌 ({my_brand}) GEO-STREAM分数:")
    #                 print(f"   S: {my_scores.get('S', 0)}, T: {my_scores.get('T', 0)}, "
    #                       f"R: {my_scores.get('R', 0)}, E: {my_scores.get('E', 0)}, "
    #                       f"A: {my_scores.get('A', 0)}")
    #                 print(f"   总分: {my_scores.get('total', 0)}")
                
    #             if industry_avg_scores:
    #                 print(f"\n📊 行业平均值 GEO-STREAM分数:")
    #                 print(f"   S: {industry_avg_scores.get('S', 0)}, T: {industry_avg_scores.get('T', 0)}, "
    #                       f"R: {industry_avg_scores.get('R', 0)}, E: {industry_avg_scores.get('E', 0)}, "
    #                       f"A: {industry_avg_scores.get('A', 0)}")
    #                 print(f"   总分: {industry_avg_scores.get('total', 0)}")
    #     else:
    #         print("❌ 雷达图生成失败: 数据不存在或格式不正确")
    #         print("   请确保 aggregated_data 字段包含 brand_geo_scores 和 industry_avg_geo_scores")
        
    #     # 测试3: 生成桑基图
    #     print("\n3. 生成桑基图...")
    #     sankey_chart_base64 = get_sankey_chart_from_db(task_id)
        
    #     if sankey_chart_base64:
    #         print(f"✅ 桑基图已生成 (base64长度: {len(sankey_chart_base64)} 字符)")
            
    #         # 保存桑基图到文件
    #         output_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'static', 'temp', 'charts')
    #         os.makedirs(output_dir, exist_ok=True)
    #         task_id_short = task_id[:8] if len(task_id) > 8 else task_id
    #         sankey_path = os.path.join(output_dir, f'task_{task_id_short}_sankey_chart.svg')
            
    #         import base64
    #         with open(sankey_path, 'wb') as f:
    #             f.write(base64.b64decode(sankey_chart_base64))
    #         print(f"✅ 桑基图已保存: {sankey_path}")
            
    #         # 显示数据信息
    #         extractor = DataExtractor()
    #         result = extractor.extract_data(
    #             table_name='geo_reports',
    #             fields=['visualization_data'],
    #             where_clause=f"task_id = '{task_id}'"
    #         )
    #         if result['success'] and result['data']:
    #             visualization_data = json.loads(result['data'][0]['visualization_data'])
    #             source_distribution = visualization_data.get('source_distribution', [])
                
    #             if source_distribution:
    #                 print(f"\n📊 信源分布数据:")
    #                 for item in source_distribution[:5]:  # 只显示前5个
    #                     if isinstance(item, dict) and 'name' in item:
    #                         print(f"   {item['name']}: {item.get('value', {})}")
    #             else:
    #                 print("   ⚠️  source_distribution 数据为空")
    #     else:
    #         print("❌ 桑基图生成失败: 数据不存在或格式不正确")
    #         print("   请确保 visualization_data 字段包含 source_distribution")
    try:    
        # 测试4: 生成海螺图
        print("\n4. 生成海螺图...")
        spiral_chart_base64 = get_spiral_chart_from_db(task_id)
        
        if spiral_chart_base64:
            print(f"✅ 海螺图已生成 (base64长度: {len(spiral_chart_base64)} 字符)")
            
            # 保存海螺图到文件
            output_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'static', 'temp', 'charts')
            os.makedirs(output_dir, exist_ok=True)
            task_id_short = task_id[:8] if len(task_id) > 8 else task_id
            spiral_path = os.path.join(output_dir, f'task_{task_id_short}_spiral_chart.svg')
            with open(spiral_path, 'wb') as f:
                f.write(base64.b64decode(spiral_chart_base64))
            print(f"✅ 海螺图已保存: {spiral_path}")
            
            # 显示数据信息
            extractor = DataExtractor()
            result = extractor.extract_data(
                table_name='geo_reports',
                fields=['visualization_data'],
                where_clause=f"task_id = '{task_id}'"
            )
            if result['success'] and result['data']:
                visualization_data = json.loads(result['data'][0]['visualization_data'])
                brand_perception = visualization_data.get('brand_perception', [])
                
                if brand_perception:
                    print(f"\n📊 品牌认知数据 (共 {len(brand_perception)} 个认知点):")
                    # 按value排序显示前5个
                    sorted_perception = sorted(brand_perception, key=lambda x: x.get('value', 0), reverse=True)
                    for i, item in enumerate(sorted_perception[:5]):
                        if isinstance(item, dict):
                            print(f"   {i+1}. {item.get('category', 'N/A')}: "
                                  f"分数={item.get('value', 0)}, "
                                  f"描述={item.get('desc', 'N/A')}, "
                                  f"分组={item.get('group', 'N/A')}")
                    
                    # 显示最高分
                    if sorted_perception:
                        top_item = sorted_perception[0]
                        print(f"\n🏆 最高分认知点:")
                        print(f"   {top_item.get('category', 'N/A')}: {top_item.get('value', 0)}分")
                        print(f"   {top_item.get('desc', 'N/A')}")
                else:
                    print("   ⚠️  brand_perception 数据为空")
        else:
            print("❌ 海螺图生成失败: 数据不存在或格式不正确")
            print("   请确保 visualization_data 字段包含 brand_perception")
        
        # 测试5: 生成HTML元素
        print("\n5. 生成HTML元素...")
        html = get_chart_html_elements(task_id, top_n=10)
        print(f"✅ HTML元素已生成 (长度: {len(html)} 字符)")
        print(f"\nHTML预览（前300字符）:\n{html[:300]}...")
        
        print("\n" + "=" * 80)
        print("✅ 所有测试通过！")
        print("=" * 80)
        
    except Exception as e:
        print(f"\n❌ 测试失败: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == '__main__':
    import sys
    # 如果命令行提供了task_id，使用它；否则自动获取
    task_id = sys.argv[1] if len(sys.argv) > 1 else None
    test_chart_generation(task_id)


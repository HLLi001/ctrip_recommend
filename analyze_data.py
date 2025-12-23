#!/usr/bin/env python3
# analyze_data.py - 数据分析主脚本（修复版）
import os
import sys

# 添加项目路径
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.append(current_dir)

def print_menu():
    """打印菜单"""
    print("=" * 60)
    print("📊 携程旅行数据分析工具（修复版）")
    print("=" * 60)
    print()
    print("🔧 功能列表:")
    print("1. 📈 生成可视化分析报告（修复版）")
    print("2. 🧹 清洗并导出数据")
    print("3. 🔍 查看数据库统计")
    print("4. 🎨 生成单个城市图表（显示所有城市）")
    print("5. 📋 生成完整HTML报告")
    print("6. 🚀 一键全部分析")
    print("0. 👋 退出")
    print()
    print("=" * 60)

def run_visualization():
    """运行可视化分析（修复版）"""
    print("\n🎨 正在启动可视化分析（修复版）...")
    os.system("python debug_visualizations.py")

def clean_and_export():
    """清洗并导出数据"""
    print("\n🧹 正在清洗数据并导出...")
    
    try:
        from utils.database_reader import DatabaseReader
        from utils.data_cleaner import DataCleaner
        import pandas as pd
        from datetime import datetime
        
        # 读取数据
        db_reader = DatabaseReader()
        sights_data = db_reader.get_sights_data(limit=2000)
        
        if not sights_data:
            print("❌ 没有数据可清洗")
            return
        
        # 清洗数据
        cleaner = DataCleaner()
        cleaned_data = cleaner.clean_sight_data(sights_data)
        
        # 保存数据
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_dir = os.path.join(current_dir, 'data', 'exports')
        os.makedirs(output_dir, exist_ok=True)
        
        json_file = os.path.join(output_dir, f'export_{timestamp}.json')
        csv_file = os.path.join(output_dir, f'export_{timestamp}.csv')
        
        import json
        with open(json_file, 'w', encoding='utf-8') as f:
            json.dump(cleaned_data, f, ensure_ascii=False, indent=2)
        
        df = pd.DataFrame(cleaned_data)
        df.to_csv(csv_file, index=False, encoding='utf-8-sig')
        
        print(f"✅ 数据导出完成:")
        print(f"   JSON: {json_file}")
        print(f"   CSV: {csv_file}")
        print(f"   数据量: {len(cleaned_data)} 条")
        
    except Exception as e:
        print(f"❌ 数据清洗失败: {e}")

def show_database_stats():
    """显示数据库统计"""
    print("\n📊 正在查询数据库统计...")
    
    try:
        from utils.database_reader import DatabaseReader
        
        db_reader = DatabaseReader()
        
        if not db_reader.test_connection():
            print("❌ 数据库连接失败")
            return
        
        stats = db_reader.get_table_stats()
        
        print("\n📈 数据库统计信息:")
        print("-" * 40)
        print(f"景点表记录数: {stats.get('sights_count', 'N/A')}")
        print(f"评论表记录数: {stats.get('reviews_count', 'N/A')}")
        print(f"城市数量: {stats.get('city_count', 'N/A')}")
        print(f"平均评分: {stats.get('avg_rating', 0):.2f}")
        print(f"评分范围: {stats.get('rating_range', 'N/A')}")
        print("-" * 40)
        
    except Exception as e:
        print(f"❌ 查询数据库统计失败: {e}")

def generate_single_city_chart():
    """生成单个城市图表（显示所有可用城市）"""
    print("\n🏙️ 生成单个城市图表")
    
    try:
        from utils.database_reader import DatabaseReader
        from utils.data_cleaner import DataCleaner
        from utils.visualizer import ChartGenerator
        import pandas as pd
        
        # 读取数据（包含评论数据）
        db_reader = DatabaseReader()
        sights_data = db_reader.get_sights_data(limit=1000)
        
        if not sights_data:
            print("❌ 没有数据")
            return
        
        # 读取评论数据
        sight_ids = [sight['id'] for sight in sights_data if 'id' in sight]
        reviews_data = db_reader.get_reviews_data(sight_ids, limit=1000)
        
        # 清洗数据
        cleaner = DataCleaner()
        cleaned_data = cleaner.clean_sight_data(sights_data)
        df = pd.DataFrame(cleaned_data)
        reviews_df = pd.DataFrame(reviews_data)
        
        # 过滤掉"未知"城市，显示所有可用城市
        known_cities = sorted(df[df['city'] != '未知']['city'].unique())
        
        if not known_cities:
            print("❌ 没有有效的城市数据")
            return
        
        print(f"\n🏙️ 可用的城市（共 {len(known_cities)} 个，按字母顺序）:")
        
        # 计算显示列数
        import math
        cols = 3
        rows = math.ceil(len(known_cities) / cols)
        
        # 分组显示
        for row in range(rows):
            row_cities = []
            for col in range(cols):
                idx = row * cols + col
                if idx < len(known_cities):
                    city = known_cities[idx]
                    count = len(df[df['city'] == city])
                    row_cities.append(f"{city} ({count}个)")
            
            # 格式化输出
            line = "  " + " | ".join(f"{item:<25}" for item in row_cities)
            print(line)
        
        city_input = input("\n请输入城市名称: ").strip()
        
        if city_input not in known_cities:
            print(f"❌ 城市 '{city_input}' 不存在或无法识别")
            print("提示：请确保输入正确的城市名称，如：北京、上海、广州")
            return
        
        # 创建输出目录
        output_dir = "charts/single_city"
        os.makedirs(output_dir, exist_ok=True)
        
        # 生成图表
        chart_gen = ChartGenerator(output_dir=output_dir)
        
        # 1. 评分饼图（使用新的评分区间）
        fig1 = chart_gen.create_city_rating_pie_chart(df, city_input)
        file1 = f"{output_dir}/rating_pie_{city_input}.png"
        fig1.savefig(file1, dpi=300, bbox_inches='tight')
        plt.close(fig1)
        
        # 2. 评论词云
        try:
            fig2 = chart_gen.create_city_wordcloud(df, reviews_df, city_input)
            file2 = f"{output_dir}/wordcloud_{city_input}.png"
            fig2.savefig(file2, dpi=300, bbox_inches='tight')
            plt.close(fig2)
            wordcloud_created = True
        except Exception as e:
            print(f"⚠️  词云生成失败: {e}")
            file2 = None
            wordcloud_created = False
        
        # 3. 生成该城市的统计信息
        city_data = df[df['city'] == city_input]
        city_stats = {
            '景点数量': len(city_data),
            '平均评分': city_data['rating'].mean() if 'rating' in city_data.columns else 'N/A',
            '最高评分': city_data['rating'].max() if 'rating' in city_data.columns else 'N/A',
            '最低评分': city_data['rating'].min() if 'rating' in city_data.columns else 'N/A',
            '评论数量': len(reviews_df[reviews_df['sight_id'].isin(city_data['id'])]) if 'id' in city_data.columns else 0
        }
        
        print(f"\n✅ {city_input} 图表生成完成!")
        print(f"   评分饼图: {os.path.abspath(file1)}")
        if wordcloud_created:
            print(f"   评论词云: {os.path.abspath(file2)}")
        
        print(f"\n📊 {city_input} 统计信息:")
        for key, value in city_stats.items():
            if isinstance(value, float):
                print(f"   {key}: {value:.2f}")
            else:
                print(f"   {key}: {value}")
        
    except Exception as e:
        print(f"❌ 生成失败: {e}")
        import traceback
        traceback.print_exc()

def run_full_analysis():
    """运行完整分析"""
    print("\n🚀 开始完整分析流程...")
    print("=" * 60)
    
    # 1. 显示数据库统计
    show_database_stats()
    
    # 2. 清洗并导出数据
    clean_and_export()
    
    # 3. 生成可视化报告
    run_visualization()
    
    print("\n✅ 完整分析完成!")
    print("📁 查看生成的文件:")
    print("  - charts/ 目录: 所有图表（已修复中文问题）")
    print("  - data/exports/ 目录: 清洗后的数据")
    print("  - logs/ 目录: 分析日志")

def main():
    """主函数"""
    import matplotlib.pyplot as plt
    
    while True:
        print_menu()
        
        choice = input("\n请选择功能 (0-6): ").strip()
        
        if choice == '0':
            print("\n👋 再见!")
            break
        elif choice == '1':
            run_visualization()
        elif choice == '2':
            clean_and_export()
        elif choice == '3':
            show_database_stats()
        elif choice == '4':
            generate_single_city_chart()
        elif choice == '5':
            # 运行可视化并生成HTML报告
            run_visualization()
        elif choice == '6':
            run_full_analysis()
        else:
            print("❌ 无效的选择，请重新输入")
        
        input("\n按回车键继续...")

if __name__ == "__main__":
    main()
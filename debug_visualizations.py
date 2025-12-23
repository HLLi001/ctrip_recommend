#!/usr/bin/env python3
# debug_visualizations.py - 可视化调试脚本（修复版）
import os
import sys
import json
import logging
import pandas as pd
from datetime import datetime
import argparse

# 添加项目路径
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.append(current_dir)

from utils.config import config
from utils.database_reader import DatabaseReader
from utils.data_cleaner import DataCleaner
from utils.visualizer import ChartGenerator

def setup_logging():
    """配置日志"""
    log_dir = os.path.join(current_dir, 'logs')
    os.makedirs(log_dir, exist_ok=True)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_file = os.path.join(log_dir, f'visualization_{timestamp}.log')
    
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file, encoding='utf-8'),
            logging.StreamHandler()
        ]
    )
    
    return logging.getLogger(__name__)

def load_data_from_database(limit: int = 1000):
    """从数据库加载数据（包含评论数据）"""
    logger = logging.getLogger(__name__)
    
    try:
        db_reader = DatabaseReader()
        
        # 测试连接
        if not db_reader.test_connection():
            logger.error("❌ 数据库连接失败，请检查配置")
            return None
        
        # 获取景点数据
        logger.info(f"📥 正在从数据库读取景点数据（限制: {limit}条）...")
        sights_data = db_reader.get_sights_data(limit)
        
        if not sights_data:
            logger.error("❌ 数据库中没有景点数据")
            return None
        
        logger.info(f"✅ 成功读取 {len(sights_data)} 条景点数据")
        
        # 获取评论数据（用于词云）
        logger.info("📥 正在从数据库读取评论数据...")
        # 获取景点ID列表
        sight_ids = [sight['id'] for sight in sights_data if 'id' in sight]
        reviews_data = db_reader.get_reviews_data(sight_ids, limit=2000)
        logger.info(f"✅ 成功读取 {len(reviews_data)} 条评论数据")
        
        # 获取统计信息
        stats = db_reader.get_table_stats()
        
        return {
            'sights': sights_data,
            'reviews': reviews_data,
            'stats': stats
        }
    
    except Exception as e:
        logger.error(f"❌ 从数据库加载数据失败: {e}")
        return None

def main():
    """主调试函数"""
    # 解析命令行参数
    parser = argparse.ArgumentParser(description='可视化调试工具')
    parser.add_argument('--limit', type=int, default=1000, help='读取数据限制')
    parser.add_argument('--output', type=str, default='charts', help='输出目录')
    args = parser.parse_args()
    
    logger = setup_logging()
    
    logger.info("=" * 60)
    logger.info("🚀 可视化调试工具 - 数据库模式（修复版）")
    logger.info("=" * 60)
    logger.info(f"数据限制: {args.limit}条")
    logger.info(f"输出目录: {args.output}")
    logger.info("=" * 60)
    
    # 1. 从数据库加载数据（包含评论）
    logger.info("📥 正在从数据库加载数据...")
    data_result = load_data_from_database(args.limit)
    
    if not data_result:
        logger.error("❌ 无法加载数据，请检查数据库")
        return
    
    sights_data = data_result['sights']
    reviews_data = data_result['reviews']
    stats = data_result['stats']
    
    # 显示数据库统计
    logger.info("\n📊 数据库统计:")
    logger.info(f"  总景点数: {stats.get('sights_count', 'N/A')}")
    logger.info(f"  总评论数: {stats.get('reviews_count', 'N/A')}")
    logger.info(f"  城市数量: {stats.get('city_count', 'N/A')}")
    logger.info(f"  平均评分: {stats.get('avg_rating', 0):.2f}")
    logger.info(f"  评分范围: {stats.get('rating_range', 'N/A')}")
    
    # 2. 数据清洗和城市提取
    logger.info("\n🧹 正在清洗数据并提取城市信息...")
    data_cleaner = DataCleaner()
    
    # 清洗数据
    cleaned_data = data_cleaner.clean_sight_data(sights_data)
    
    # 转换为DataFrame便于分析
    df = pd.DataFrame(cleaned_data)
    reviews_df = pd.DataFrame(reviews_data)
    
    if len(df) == 0:
        logger.error("❌ 数据清洗后无有效数据")
        return
    
    logger.info(f"✅ 清洗后剩余 {len(df)} 条有效景点数据")
    logger.info(f"✅ 有 {len(reviews_df)} 条评论数据可用于词云")
    
    # 3. 保存清洗后的数据
    output_dir = os.path.join(current_dir, 'data', 'cleaned')
    os.makedirs(output_dir, exist_ok=True)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    cleaned_json = os.path.join(output_dir, f'cleaned_{timestamp}.json')
    cleaned_csv = os.path.join(output_dir, f'cleaned_{timestamp}.csv')
    
    with open(cleaned_json, 'w', encoding='utf-8') as f:
        json.dump(cleaned_data, f, ensure_ascii=False, indent=2)
    
    df.to_csv(cleaned_csv, index=False, encoding='utf-8-sig')
    
    logger.info(f"💾 清洗后的数据已保存:")
    logger.info(f"  JSON: {cleaned_json}")
    logger.info(f"  CSV: {cleaned_csv}")
    
    # 4. 数据统计分析
    logger.info("\n📈 正在分析数据...")
    
    # 过滤掉"未知"城市
    known_cities_df = df[df['city'] != '未知']
    city_stats = known_cities_df['city'].value_counts()
    
    logger.info(f"\n🏙️ 城市分布Top 10（排除'未知'）:")
    for city, count in city_stats.head(10).items():
        percentage = count / len(known_cities_df) * 100
        logger.info(f"  {city}: {count}个 ({percentage:.1f}%)")
    
    unknown_cities_count = len(df[df['city'] == '未知'])
    logger.info(f"\n⚠️  有 {unknown_cities_count} 个景点无法识别城市")
    
    if 'rating' in df.columns:
        avg_rating = df['rating'].mean()
        logger.info(f"\n⭐ 评分统计:")
        logger.info(f"  平均评分: {avg_rating:.2f}")
        logger.info(f"  评分范围: {df['rating'].min():.2f} - {df['rating'].max():.2f}")
        logger.info(f"  标准差: {df['rating'].std():.2f}")
    
    # 5. 生成可视化图表
    logger.info("\n🎨 正在生成可视化图表...")
    
    # 创建图表输出目录
    charts_dir = os.path.join(current_dir, args.output)
    os.makedirs(charts_dir, exist_ok=True)
    
    chart_gen = ChartGenerator(output_dir=charts_dir)
    
    # 生成并保存所有图表（传入评论数据用于词云）
    prefix = f"db_{timestamp}_"
    saved_files = chart_gen.save_all_charts(df, reviews_df, prefix=prefix)
    
    logger.info(f"\n✅ 图表生成完成! 共保存 {len(saved_files)} 个文件:")
    for file in saved_files:
        logger.info(f"  📄 {os.path.basename(file)}")
    
    # 6. 生成HTML报告
    logger.info("\n📋 正在生成HTML报告...")
    generate_html_report(df, reviews_df, saved_files, charts_dir, timestamp, stats)
    
    logger.info("=" * 60)
    logger.info("🎉 可视化分析完成!")
    logger.info("=" * 60)
    
    # 显示生成的图表位置
    logger.info(f"\n📁 生成的文件位置:")
    logger.info(f"  图表目录: {os.path.abspath(charts_dir)}")
    logger.info(f"  清洗数据: {os.path.abspath(output_dir)}")
    logger.info(f"  日志文件: logs/visualization_{timestamp}.log")

def generate_html_report(df: pd.DataFrame, reviews_df: pd.DataFrame, chart_files: list, 
                        charts_dir: str, timestamp: str, stats: dict):
    """生成HTML报告"""
    logger = logging.getLogger(__name__)
    
    html_file = os.path.join(charts_dir, f'report_{timestamp}.html')
    
    # 获取图表文件名
    chart_images = {}
    for file in chart_files:
        if file.endswith('.png'):
            filename = os.path.basename(file)
            chart_type = filename.replace(f'db_{timestamp}_', '').replace('.png', '')
            chart_images[chart_type] = filename
    
    # 生成统计信息
    total_sights = len(df)
    known_cities_df = df[df['city'] != '未知']
    city_count = known_cities_df['city'].nunique()
    avg_rating = df['rating'].mean() if 'rating' in df.columns else 'N/A'
    
    city_stats = known_cities_df['city'].value_counts().head(10)
    city_stats_html = ""
    for city, count in city_stats.items():
        percentage = count / total_sights * 100
        city_stats_html += f"<tr><td>{city}</td><td>{count}</td><td>{percentage:.1f}%</td></tr>"
    
    html_content = f"""
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>可视化分析报告 - {timestamp}</title>
    <style>
        body {{
            font-family: 'Microsoft YaHei', 'SimHei', sans-serif;
            margin: 0;
            padding: 20px;
            background-color: #f5f5f5;
            color: #333;
        }}
        .container {{
            max-width: 1400px;
            margin: 0 auto;
            background-color: white;
            padding: 30px;
            border-radius: 10px;
            box-shadow: 0 2px 20px rgba(0,0,0,0.1);
        }}
        h1, h2, h3 {{
            color: #2c3e50;
            border-bottom: 2px solid #3498db;
            padding-bottom: 10px;
        }}
        .summary {{
            background-color: #f8f9fa;
            padding: 20px;
            border-radius: 5px;
            margin-bottom: 30px;
        }}
        .stats-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin: 20px 0;
        }}
        .stat-card {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 20px;
            border-radius: 10px;
            text-align: center;
        }}
        .stat-card h3 {{
            margin: 0;
            font-size: 1.5em;
            border: none;
        }}
        .stat-card p {{
            margin: 10px 0 0 0;
            font-size: 0.9em;
            opacity: 0.9;
        }}
        .chart-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(600px, 1fr));
            gap: 30px;
            margin: 30px 0;
        }}
        .chart-item {{
            background-color: #fff;
            padding: 20px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }}
        .chart-item img {{
            width: 100%;
            height: auto;
            border-radius: 5px;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            margin: 20px 0;
        }}
        table th, table td {{
            padding: 12px;
            text-align: left;
            border-bottom: 1px solid #ddd;
        }}
        table th {{
            background-color: #3498db;
            color: white;
        }}
        table tr:hover {{
            background-color: #f5f5f5;
        }}
        .footer {{
            margin-top: 40px;
            text-align: center;
            color: #7f8c8d;
            font-size: 0.9em;
        }}
        .info-box {{
            background-color: #e3f2fd;
            border: 1px solid #bbdefb;
            color: #1565c0;
            padding: 15px;
            border-radius: 5px;
            margin: 20px 0;
        }}
    </style>
</head>
<body>
    <div class="container">
        <h1>📊 携程旅行可视化分析报告</h1>
        <p>生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
        <p>数据来源: MySQL数据库</p>
        
        <div class="summary">
            <h2>📈 数据概览</h2>
            <div class="stats-grid">
                <div class="stat-card">
                    <h3>{stats.get('sights_count', total_sights)}</h3>
                    <p>总景点数</p>
                </div>
                <div class="stat-card">
                    <h3>{stats.get('city_count', city_count)}</h3>
                    <p>城市数量</p>
                </div>
                <div class="stat-card">
                    <h3>{stats.get('reviews_count', len(reviews_df) if 'reviews_df' in locals() else 'N/A')}</h3>
                    <p>总评论数</p>
                </div>
                <div class="stat-card">
                    <h3>{avg_rating if isinstance(avg_rating, str) else f'{avg_rating:.2f}'}</h3>
                    <p>平均评分</p>
                </div>
            </div>
        </div>
        
        <div class="info-box">
            <h3>📋 分析说明</h3>
            <p>本报告基于携程旅行景点数据生成，包含以下分析：</p>
            <ul>
                <li>景点城市分布分析（排除"未知"城市）</li>
                <li>评分分布统计（使用新的评分区间）</li>
                <li>各城市评分对比（Top 10）</li>
                <li>基于评论数据的城市关键词云分析</li>
            </ul>
        </div>
        
        <h2>🏙️ 城市分布Top 10（排除"未知"）</h2>
        <table>
            <thead>
                <tr>
                    <th>城市</th>
                    <th>景点数量</th>
                    <th>占比</th>
                </tr>
            </thead>
            <tbody>
                {city_stats_html}
            </tbody>
        </table>
        
        <h2>🎨 可视化图表</h2>
        
        <div class="chart-grid">
"""
    
    # 添加图表
    for chart_type, filename in chart_images.items():
        if 'city_distribution' in chart_type:
            title = "城市景点数量分布（Top 10）"
            desc = "显示各城市的景点数量（排除'未知'城市），反映旅游热点城市"
        elif 'rating_distribution' in chart_type:
            title = "景点评分分布"
            desc = "整体评分分布情况，包含平均值和中位数"
        elif 'rating_pie' in chart_type:
            city = chart_type.replace('rating_pie_', '')
            title = f"{city}景点评分分布"
            desc = f"{city}景点的评分等级分布（4.8分以上、4.5-4.8分、4.2-4.5分、4.0-4.2分、4.0分以下）"
        elif 'wordcloud' in chart_type:
            city = chart_type.replace('wordcloud_', '')
            title = f"{city}评论关键词云"
            desc = f"基于{city}景点评论的高频词汇（使用真实评论数据）"
        else:
            title = chart_type
            desc = ""
        
        html_content += f"""
            <div class="chart-item">
                <h3>{title}</h3>
                <p>{desc}</p>
                <img src="{filename}" alt="{title}">
            </div>
        """
    
    html_content += """
        </div>
        
        <div class="footer">
            <p>生成工具: 携程旅行可视化推荐系统</p>
            <p>数据来源: 携程旅行网</p>
            <p>© 2024 华中科技大学电子信息与通信学院</p>
        </div>
    </div>
</body>
</html>
"""
    
    with open(html_file, 'w', encoding='utf-8') as f:
        f.write(html_content)
    
    logger.info(f"✅ HTML报告已生成: {html_file}")

if __name__ == "__main__":
    main()
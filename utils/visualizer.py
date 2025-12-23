# utils/visualizer.py - 可视化图表生成模块（修复版）
import os
import logging
import numpy as np
import pandas as pd
from typing import List, Dict, Any, Optional, Tuple
import matplotlib.pyplot as plt
import seaborn as sns
from wordcloud import WordCloud
import jieba
from collections import Counter
import matplotlib
import platform
matplotlib.use('Agg')  # 用于无GUI环境

class ChartGenerator:
    """图表生成器 - 生成各种可视化图表"""
    
    def __init__(self, output_dir: str = "charts"):
        self.logger = logging.getLogger(__name__)
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
        
        # 设置中文字体（修复版）
        self._setup_chinese_font()
        
        # 设置美观的样式
        plt.style.use('seaborn-v0_8-darkgrid')
        sns.set_palette("husl")
        
        # 目标城市颜色映射
        self.city_colors = self._create_city_colors()
    
    def _setup_chinese_font(self):
        """设置中文字体（修复中文乱码问题）"""
        try:
            system_name = platform.system()
            
            if system_name == 'Windows':
                # Windows系统字体路径
                font_path = 'C:/Windows/Fonts/simhei.ttf'
                if os.path.exists(font_path):
                    matplotlib.font_manager.fontManager.addfont(font_path)
                    font_name = matplotlib.font_manager.FontProperties(fname=font_path).get_name()
                    plt.rcParams['font.sans-serif'] = [font_name]
                    plt.rcParams['axes.unicode_minus'] = False
                    self.logger.info(f"使用Windows中文字体: {font_name}")
                else:
                    # 备选方案
                    plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei']
            
            elif system_name == 'Darwin':  # macOS
                font_paths = [
                    '/System/Library/Fonts/PingFang.ttc',
                    '/System/Library/Fonts/STHeiti Medium.ttc',
                    '/System/Library/Fonts/Hiragino Sans GB.ttc',
                ]
                for font_path in font_paths:
                    if os.path.exists(font_path):
                        matplotlib.font_manager.fontManager.addfont(font_path)
                        font_name = matplotlib.font_manager.FontProperties(fname=font_path).get_name()
                        plt.rcParams['font.sans-serif'] = [font_name]
                        plt.rcParams['axes.unicode_minus'] = False
                        self.logger.info(f"使用macOS中文字体: {font_name}")
                        break
            
            elif system_name == 'Linux':
                font_paths = [
                    '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',
                    '/usr/share/fonts/truetype/wqy/wqy-microhei.ttc',
                    '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',
                ]
                for font_path in font_paths:
                    if os.path.exists(font_path):
                        matplotlib.font_manager.fontManager.addfont(font_path)
                        font_name = matplotlib.font_manager.FontProperties(fname=font_path).get_name()
                        plt.rcParams['font.sans-serif'] = [font_name]
                        plt.rcParams['axes.unicode_minus'] = False
                        self.logger.info(f"使用Linux中文字体: {font_name}")
                        break
            
            # 如果以上都没有找到，使用matplotlib的默认中文支持
            if 'font.sans-serif' not in plt.rcParams or not plt.rcParams['font.sans-serif']:
                plt.rcParams['font.sans-serif'] = ['DejaVu Sans']
                self.logger.warning("未找到中文字体，使用默认字体")
                
        except Exception as e:
            self.logger.error(f"设置中文字体失败: {e}")
            # 设置回退方案
            plt.rcParams['font.sans-serif'] = ['DejaVu Sans']
            plt.rcParams['axes.unicode_minus'] = False
    
    def _create_city_colors(self):
        """为30个城市创建颜色映射"""
        cities = [
            "北京", "上海", "广州", "深圳", "成都", "杭州", "重庆", "武汉", 
            "西安", "苏州", "天津", "南京", "郑州", "长沙", "东莞", "厦门", 
            "昆明", "三亚", "青岛", "大连", "沈阳", "宁波", "无锡", "福州", 
            "合肥", "哈尔滨", "济南", "太原", "长春", "南昌"
        ]
        
        # 使用seaborn的颜色调色板
        colors = sns.color_palette("husl", len(cities))
        return dict(zip(cities, colors))
    
    def create_city_rating_pie_chart(self, data: pd.DataFrame, city: str = None) -> plt.Figure:
        """
        创建城市评分扇形图（修复版）
        如果指定city，则创建该城市的评分分布
        如果不指定，则创建各城市平均评分对比
        """
        if city:
            # 单个城市的评分分布
            city_data = data[data['city'] == city]
            if len(city_data) == 0:
                raise ValueError(f"未找到城市: {city}")
            
            ratings = city_data['rating'].dropna()
            
            # 创建新的评分区间（按您的要求）
            bins = [0, 4.0, 4.2, 4.5, 4.8, 5.0]
            labels = ['4.0分以下', '4.0-4.2分', '4.2-4.5分', '4.5-4.8分', '4.8分以上']
            
            rating_categories = pd.cut(ratings, bins=bins, labels=labels, include_lowest=True)
            rating_counts = rating_categories.value_counts().sort_index()
            
            # 确保所有类别都存在（即使数量为0）
            for label in labels:
                if label not in rating_counts:
                    rating_counts[label] = 0
            
            rating_counts = rating_counts[labels]  # 保持顺序
            
            fig, ax = plt.subplots(figsize=(10, 8))
            
            # 使用明显对比的颜色（彩色，不使用渐变色）
            colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FFEAA7']  # 5种明显不同的颜色
            
            wedges, texts, autotexts = ax.pie(
                rating_counts.values,
                labels=rating_counts.index,
                autopct='%1.1f%%',
                startangle=90,
                colors=colors,
                textprops={'fontsize': 12, 'fontweight': 'bold'}
            )
            
            # 美化百分比文本
            for autotext in autotexts:
                autotext.set_color('black' if autotext.get_text() else 'white')
                autotext.set_fontweight('bold')
                autotext.set_fontsize(11)
            
            ax.set_title(f'{city}景点评分分布', fontsize=18, fontweight='bold', pad=25)
            ax.axis('equal')  # 确保饼图是圆的
            
            # 添加统计信息
            avg_rating = ratings.mean()
            total_sights = len(city_data)
            info_text = f'平均评分: {avg_rating:.2f}\n景点总数: {total_sights}'
            plt.text(1.5, 0, info_text, fontsize=13, fontweight='bold',
                    bbox=dict(boxstyle="round,pad=0.5", facecolor="lightgray", alpha=0.8))
            
        else:
            # 各城市平均评分对比（过滤掉"未知"城市，只取Top 10）
            city_ratings = data[data['city'] != '未知'].groupby('city')['rating'].mean().sort_values(ascending=False)
            city_counts = data[data['city'] != '未知'].groupby('city').size()
            
            # 只取前10个城市（Top 10）
            top_cities = city_ratings.head(10)
            
            fig, ax = plt.subplots(figsize=(14, 8))
            
            # 创建颜色
            colors = [self.city_colors.get(city, '#3498db') for city in top_cities.index]
            
            bars = ax.barh(range(len(top_cities)), top_cities.values, color=colors, height=0.7)
            
            # 在每个条上显示数值
            for i, (rating, count) in enumerate(zip(top_cities.values, city_counts[top_cities.index])):
                ax.text(rating + 0.02, i, f'{rating:.2f}分 ({count}个)', 
                       va='center', fontsize=12, fontweight='bold', color='black')
            
            ax.set_yticks(range(len(top_cities)))
            ax.set_yticklabels(top_cities.index, fontsize=13, fontweight='bold')
            ax.set_xlabel('平均评分', fontsize=14, fontweight='bold')
            ax.set_title('各城市景点平均评分排名（Top 10）', fontsize=18, fontweight='bold', pad=20)
            
            # 添加网格
            ax.grid(axis='x', alpha=0.3, linestyle='--', color='gray')
            
            # 设置x轴范围
            ax.set_xlim(0, max(top_cities.values) * 1.1)
        
        plt.tight_layout()
        return fig
    
    def create_city_wordcloud(self, data: pd.DataFrame, reviews_data: pd.DataFrame, 
                            city: str, comments_column: str = 'content') -> plt.Figure:
        """
        为指定城市创建评论词云（使用评论数据）
        """
        # 获取该城市的景点ID
        city_sight_ids = data[data['city'] == city]['id'].tolist()
        
        if not city_sight_ids:
            raise ValueError(f"未找到城市: {city} 的景点")
        
        # 从评论数据中获取该城市的评论
        city_reviews = reviews_data[reviews_data['sight_id'].isin(city_sight_ids)]
        
        if len(city_reviews) == 0:
            self.logger.warning(f"城市 {city} 没有评论数据，尝试使用景点介绍")
            # 如果没有评论，回退到景点介绍
            city_data = data[data['city'] == city]
            texts = city_data['introduction'].dropna().tolist()
        else:
            # 使用评论内容
            texts = city_reviews[comments_column].dropna().tolist()
        
        if not texts:
            # 如果没有介绍，使用景点名称
            city_data = data[data['city'] == city]
            texts = city_data['name'].dropna().tolist()
        
        all_text = ' '.join([str(text) for text in texts])
        
        if not all_text.strip():
            raise ValueError(f"城市 {city} 无可用文本数据")
        
        # 中文分词
        words = jieba.lcut(all_text)
        
        # 移除停用词和短词
        stopwords = self._get_chinese_stopwords()
        words_filtered = [
            word for word in words 
            if len(word) > 1 and word not in stopwords and not word.isspace()
        ]
        
        # 统计词频
        word_freq = Counter(words_filtered)
        
        if not word_freq:
            raise ValueError(f"城市 {city} 分词后无有效词语")
        
        # 创建词云
        fig, ax = plt.subplots(figsize=(12, 8))
        
        wordcloud = WordCloud(
            font_path=self._get_chinese_font_path(),
            width=800,
            height=600,
            background_color='white',
            max_words=100,
            max_font_size=150,
            min_font_size=10,
            random_state=42,
            colormap='viridis'
        ).generate_from_frequencies(word_freq)
        
        ax.imshow(wordcloud, interpolation='bilinear')
        ax.axis('off')
        ax.set_title(f'{city}评论关键词云', fontsize=18, fontweight='bold', pad=20)
        
        # 添加统计信息
        top_words = word_freq.most_common(10)
        info_text = "Top 10关键词:\n" + '\n'.join([f'{word}: {count}' for word, count in top_words])
        plt.text(1.05, 0.5, info_text, transform=ax.transAxes, fontsize=12,
                bbox=dict(boxstyle="round,pad=0.5", facecolor="lightgray", alpha=0.8))
        
        plt.tight_layout()
        return fig
    
    def _get_chinese_stopwords(self) -> set:
        """获取中文停用词列表"""
        stopwords = {
            '的', '了', '在', '是', '我', '有', '和', '就', '不', '人', '都', '一', '一个', '上', '也', '很',
            '到', '说', '要', '去', '你', '会', '着', '没有', '看', '好', '自己', '这', '那', '也', '在',
            '和', '与', '或', '及', '等', '这个', '那个', '这些', '那些', '可以', '因为', '所以', '但是',
            '而且', '然后', '如果', '虽然', '为了', '关于', '对于', '通过', '根据', '按照', '由于', '对',
            '从', '向', '到', '在', '于', '给', '把', '被', '让', '叫', '说', '会', '能', '要', '应该',
            '可能', '可以', '会', '要', '想', '看', '听', '做', '用', '拿', '走', '来', '去', '上', '下',
            '进', '出', '回', '过', '起', '开', '关', '有', '没有', '是', '不是', '很', '非常', '太',
            '更', '最', '比较', '有点', '一些', '一点', '很多', '少', '多', '全部', '部分', '每个',
            '这个', '那个', '这些', '那些', '什么', '哪个', '哪里', '怎么', '为什么', '怎么样',
            '我们', '你们', '他们', '它们', '咱们', '大家', '别人', '有人', '每个人', '有些人',
            '这里', '那里', '哪里', '这边', '那边', '哪里', '这样', '那样', '怎么样', '那么', '这么',
            '什么', '为什么', '怎么', '怎么样', '多少', '几个', '一些', '一点', '很多', '少', '多',
            '都', '也', '还', '又', '再', '就', '才', '却', '但', '可是', '不过', '虽然', '既然',
            '如果', '假如', '要是', '除非', '无论', '不管', '尽管', '只要', '只有', '因为', '所以',
            '因此', '因而', '于是', '然后', '接着', '首先', '其次', '最后', '总之', '例如', '比如',
            '像', '如', '比如', '例如', '比方', '好像', '似乎', '仿佛', '大约', '大概', '可能',
            '也许', '或许', '一定', '必须', '应该', '可以', '能够', '会', '要', '想', '愿意',
            '敢', '肯', '得', '应该', '应当', '该', '值得', '配', '便于', '难于', '易于',
            '善于', '适于', '宜于', '勇于', '甘于', '苦于', '乐于', '忙于', '难于', '易于'
        }
        return stopwords
    
    def _get_chinese_font_path(self) -> str:
        """获取中文字体路径"""
        system_name = platform.system()
        
        if system_name == 'Windows':
            return 'C:/Windows/Fonts/simhei.ttf'
        elif system_name == 'Darwin':  # macOS
            return '/System/Library/Fonts/PingFang.ttc'
        else:  # Linux
            font_paths = [
                '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',
                '/usr/share/fonts/truetype/wqy/wqy-microhei.ttc',
            ]
            for path in font_paths:
                if os.path.exists(path):
                    return path
        return None
    
    def create_city_distribution_chart(self, data: pd.DataFrame) -> plt.Figure:
        """创建城市分布柱状图（过滤掉"未知"城市，只显示Top 10）"""
        # 过滤掉"未知"城市
        filtered_data = data[data['city'] != '未知']
        city_counts = filtered_data['city'].value_counts().head(10)
        
        fig, ax = plt.subplots(figsize=(14, 8))
        
        # 使用城市颜色
        colors = [self.city_colors.get(city, '#3498db') for city in city_counts.index]
        
        bars = ax.bar(range(len(city_counts)), city_counts.values, color=colors)
        
        # 在每个条上显示数量
        for i, count in enumerate(city_counts.values):
            ax.text(i, count + max(city_counts.values)*0.01, str(count), 
                   ha='center', va='bottom', fontsize=13, fontweight='bold')
        
        ax.set_xticks(range(len(city_counts)))
        ax.set_xticklabels(city_counts.index, rotation=45, ha='right', fontsize=13, fontweight='bold')
        ax.set_ylabel('景点数量', fontsize=14, fontweight='bold')
        ax.set_title('各城市景点数量分布（Top 10）', fontsize=18, fontweight='bold', pad=20)
        
        # 添加网格
        ax.grid(axis='y', alpha=0.3, linestyle='--', color='gray')
        
        # 设置y轴范围
        ax.set_ylim(0, max(city_counts.values) * 1.15)
        
        plt.tight_layout()
        return fig
    
    def create_rating_distribution_chart(self, data: pd.DataFrame) -> plt.Figure:
        """创建评分分布直方图"""
        ratings = data['rating'].dropna()
        
        fig, ax = plt.subplots(figsize=(12, 8))
        
        # 直方图
        n, bins, patches = ax.hist(ratings, bins=20, alpha=0.7, color='steelblue', edgecolor='black')
        
        # 添加KDE曲线
        try:
            import scipy.stats as stats
            kde = stats.gaussian_kde(ratings)
            x_range = np.linspace(ratings.min(), ratings.max(), 1000)
            ax.plot(x_range, kde(x_range) * len(ratings) * (bins[1] - bins[0]), 
                    'r-', linewidth=2, label='密度曲线')
        except ImportError:
            pass
        
        # 添加平均线
        mean_rating = ratings.mean()
        ax.axvline(mean_rating, color='green', linestyle='--', linewidth=2, 
                  label=f'平均分: {mean_rating:.2f}')
        
        # 添加中位数线
        median_rating = ratings.median()
        ax.axvline(median_rating, color='orange', linestyle=':', linewidth=2, 
                  label=f'中位数: {median_rating:.2f}')
        
        ax.set_xlabel('评分', fontsize=14, fontweight='bold')
        ax.set_ylabel('景点数量', fontsize=14, fontweight='bold')
        ax.set_title('景点评分分布直方图', fontsize=18, fontweight='bold', pad=20)
        ax.legend(fontsize=12)
        
        # 添加统计信息
        stats_text = f'''
        总景点数: {len(ratings)}
        平均评分: {mean_rating:.2f}
        中位数: {median_rating:.2f}
        标准差: {ratings.std():.2f}
        最高分: {ratings.max():.2f}
        最低分: {ratings.min():.2f}
        '''
        plt.text(0.02, 0.98, stats_text, transform=ax.transAxes, fontsize=12,
                verticalalignment='top',
                bbox=dict(boxstyle="round,pad=0.5", facecolor="lightgray", alpha=0.8))
        
        plt.tight_layout()
        return fig
    
    def create_all_city_wordclouds(self, data: pd.DataFrame, reviews_data: pd.DataFrame, 
                                 top_n: int = 5) -> Dict[str, plt.Figure]:
        """为Top N城市创建词云（使用评论数据）"""
        # 过滤掉"未知"城市
        filtered_data = data[data['city'] != '未知']
        city_counts = filtered_data['city'].value_counts().head(top_n)
        
        wordclouds = {}
        for city in city_counts.index:
            try:
                fig = self.create_city_wordcloud(data, reviews_data, city)
                wordclouds[city] = fig
                self.logger.info(f"已创建 {city} 评论词云")
            except Exception as e:
                self.logger.warning(f"创建 {city} 词云失败: {e}")
        
        return wordclouds
    
    def save_all_charts(self, data: pd.DataFrame, reviews_data: pd.DataFrame = None, 
                       prefix: str = ""):
        """
        保存所有图表到文件
        返回保存的文件路径列表
        """
        saved_files = []
        
        try:
            # 1. 城市分布图
            fig1 = self.create_city_distribution_chart(data)
            filename1 = os.path.join(self.output_dir, f"{prefix}city_distribution.png")
            fig1.savefig(filename1, dpi=300, bbox_inches='tight')
            plt.close(fig1)
            saved_files.append(filename1)
            self.logger.info(f"已保存: {filename1}")
        except Exception as e:
            self.logger.error(f"保存城市分布图失败: {e}")
        
        try:
            # 2. 评分分布图
            fig2 = self.create_rating_distribution_chart(data)
            filename2 = os.path.join(self.output_dir, f"{prefix}rating_distribution.png")
            fig2.savefig(filename2, dpi=300, bbox_inches='tight')
            plt.close(fig2)
            saved_files.append(filename2)
            self.logger.info(f"已保存: {filename2}")
        except Exception as e:
            self.logger.error(f"保存评分分布图失败: {e}")
        
        try:
            # 3. 各城市评分饼图（Top 10，过滤掉"未知"）
            filtered_data = data[data['city'] != '未知']
            city_counts = filtered_data['city'].value_counts().head(10)
            for i, city in enumerate(city_counts.index):
                try:
                    fig3 = self.create_city_rating_pie_chart(data, city)
                    filename3 = os.path.join(self.output_dir, f"{prefix}rating_pie_{city}.png")
                    fig3.savefig(filename3, dpi=300, bbox_inches='tight')
                    plt.close(fig3)
                    saved_files.append(filename3)
                    self.logger.info(f"已保存 {city} 评分饼图: {filename3}")
                except Exception as e:
                    self.logger.warning(f"创建 {city} 评分饼图失败: {e}")
        except Exception as e:
            self.logger.error(f"保存城市评分饼图失败: {e}")
        
        try:
            # 4. 各城市词云（Top 5，使用评论数据）
            if reviews_data is not None:
                city_counts = filtered_data['city'].value_counts().head(5)
                for i, city in enumerate(city_counts.index):
                    try:
                        fig4 = self.create_city_wordcloud(data, reviews_data, city)
                        filename4 = os.path.join(self.output_dir, f"{prefix}wordcloud_{city}.png")
                        fig4.savefig(filename4, dpi=300, bbox_inches='tight')
                        plt.close(fig4)
                        saved_files.append(filename4)
                        self.logger.info(f"已保存 {city} 评论词云: {filename4}")
                    except Exception as e:
                        self.logger.warning(f"创建 {city} 词云失败: {e}")
        except Exception as e:
            self.logger.error(f"保存城市词云失败: {e}")
        
        # 5. 保存数据统计
        stats_file = os.path.join(self.output_dir, f"{prefix}data_statistics.txt")
        self._save_data_statistics(data, stats_file)
        saved_files.append(stats_file)
        
        return saved_files
    
    def _save_data_statistics(self, data: pd.DataFrame, filename: str):
        """保存数据统计信息"""
        stats = []
        
        stats.append("=" * 60)
        stats.append("📊 数据统计报告")
        stats.append("=" * 60)
        
        stats.append(f"总景点数: {len(data)}")
        stats.append(f"城市数量: {data['city'].nunique()}")
        
        # 过滤掉"未知"城市的统计
        known_data = data[data['city'] != '未知']
        stats.append(f"已知城市景点数: {len(known_data)}")
        stats.append(f"未知城市景点数: {len(data) - len(known_data)}")
        
        if 'rating' in data.columns:
            ratings = data['rating'].dropna()
            stats.append(f"\n📈 评分统计:")
            stats.append(f"  平均评分: {ratings.mean():.2f}")
            stats.append(f"  中位数: {ratings.median():.2f}")
            stats.append(f"  标准差: {ratings.std():.2f}")
            stats.append(f"  最高分: {ratings.max():.2f}")
            stats.append(f"  最低分: {ratings.min():.2f}")
        
        stats.append(f"\n🏙️ 城市分布Top 15（排除'未知'）:")
        known_city_counts = known_data['city'].value_counts().head(15)
        for city, count in known_city_counts.items():
            percentage = count / len(known_data) * 100
            stats.append(f"  {city}: {count}个 ({percentage:.1f}%)")
        
        stats.append(f"\n📊 数据完整性:")
        for col in data.columns:
            non_null = data[col].notna().sum()
            completeness = non_null / len(data) * 100
            stats.append(f"  {col}: {completeness:.1f}% ({non_null}/{len(data)})")
        
        stats.append("\n" + "=" * 60)
        
        with open(filename, 'w', encoding='utf-8') as f:
            f.write('\n'.join(stats))
        
        self.logger.info(f"已保存数据统计: {filename}")

# 单例实例
chart_generator = ChartGenerator()
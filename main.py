# main.py - 增强版（修复数据保存问题）
import logging
import os
import sys
import time
from collections import Counter

# 修复导入路径
current_dir = os.path.dirname(os.path.abspath(__file__))
utils_dir = os.path.join(current_dir, 'utils')
sys.path.append(utils_dir)

from config import config
from spiders.ctrip_spider import CtripSpider
from file_storage import FileStorage

def setup_logging():
    """配置日志"""
    os.makedirs(config.LOG_DIR, exist_ok=True)
    
    logging.basicConfig(
        level=getattr(logging, config.LOG_LEVEL),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(os.path.join(config.LOG_DIR, 'ctrip_spider.log'), encoding='utf-8'),
            logging.StreamHandler()
        ]
    )

def validate_data_quality(sights_data):
    """验证数据质量"""
    logger = logging.getLogger('main')
    
    if not sights_data:
        logger.warning("没有数据可验证")
        return
    
    total = len(sights_data)
    
    name_complete = 0
    rating_complete = 0
    address_complete = 0
    intro_complete = 0
    
    for sight in sights_data:
        if hasattr(sight, 'name'):
            name = sight.name
        elif isinstance(sight, dict):
            name = sight.get('name', '')
        else:
            name = ''
        
        if name and name != '未知':
            name_complete += 1
        
        if hasattr(sight, 'rating'):
            rating = sight.rating
        elif isinstance(sight, dict):
            rating = sight.get('rating', 0)
        else:
            rating = 0
        
        if rating > 0:
            rating_complete += 1
        
        if hasattr(sight, 'address'):
            address = sight.address
        elif isinstance(sight, dict):
            address = sight.get('address', '')
        else:
            address = ''
        
        if address and address != '未知':
            address_complete += 1
        
        if hasattr(sight, 'introduction'):
            intro = sight.introduction
        elif isinstance(sight, dict):
            intro = sight.get('introduction', '')
        else:
            intro = ''
        
        if intro:
            intro_complete += 1
    
    logger.info("📊 数据质量报告:")
    logger.info(f"   总数据量: {total}")
    logger.info(f"   名称完整率: {name_complete}/{total} ({name_complete/total*100:.1f}%)")
    logger.info(f"   评分完整率: {rating_complete}/{total} ({rating_complete/total*100:.1f}%)")
    logger.info(f"   地址完整率: {address_complete}/{total} ({address_complete/total*100:.1f}%)")
    logger.info(f"   介绍完整率: {intro_complete}/{total} ({intro_complete/total*100:.1f}%)")

def show_review_stats(reviews_data):
    """显示评论统计信息"""
    if not reviews_data:
        logger = logging.getLogger('main')
        logger.info("📊 评论数据统计: 无评论数据")
        return
    
    logger = logging.getLogger('main')
    
    total_reviews = len(reviews_data)
    
    sight_names = []
    for review in reviews_data:
        if isinstance(review, dict):
            sight_name = review.get('sight_name') or review.get('sight_url', '').split('/')[-1]
        elif hasattr(review, 'sight_name'):
            sight_name = review.sight_name
        else:
            sight_name = ''
        
        if sight_name:
            sight_names.append(sight_name)
    
    unique_sights = len(set(sight_names)) if sight_names else 0
    
    ratings = []
    for review in reviews_data:
        if isinstance(review, dict):
            rating = review.get('rating', 0)
        elif hasattr(review, 'rating'):
            rating = review.rating
        else:
            rating = 0
        
        if rating > 0:
            ratings.append(rating)
    
    if ratings:
        avg_rating = sum(ratings) / len(ratings)
        max_rating = max(ratings)
        min_rating = min(ratings)
    else:
        avg_rating = max_rating = min_rating = 0
    
    logger.info("📊 评论数据统计:")
    logger.info(f"   总评论数: {total_reviews}")
    logger.info(f"   覆盖景点数: {unique_sights}")
    logger.info(f"   平均评分: {avg_rating:.2f} (最高: {max_rating:.1f}, 最低: {min_rating:.1f})")
    
    if sight_names:
        sight_counts = Counter(sight_names)
        top_sights = sight_counts.most_common(5)
        
        if top_sights:
            logger.info("🔥 热门景点（评论数）:")
            for sight, count in top_sights:
                logger.info(f"   {sight}: {count}条评论")

def main():
    """主程序 - 修复数据保存问题"""
    setup_logging()
    logger = logging.getLogger('main')
    
    logger.info("=" * 60)
    logger.info("开始携程旅行数据爬取...")
    logger.info("=" * 60)
    
    logger.info(f"配置信息:")
    logger.info(f"  调试模式: {config.DEBUG_MODE}")
    logger.info(f"  爬取评论: {config.CRAWL_REVIEWS}")
    logger.info(f"  增强评论解析: {config.ENHANCED_REVIEW_PARSING}")
    logger.info(f"  评论调试: {config.ENABLE_REVIEW_DEBUG}")
    logger.info("=" * 60)
    
    try:
        # 初始化存储
        storage = FileStorage()
        
        # 开始爬虫
        spider = CtripSpider()
        
        # 调试模式
        if config.DEBUG_MODE:
            logger.info("🛠️ 调试模式：测试功能")
            
            test_options = {
                'test_sights': True,
                'test_reviews': True,
                'test_single_review': False,
                'test_sight_url': "https://you.ctrip.com/sight/beijing1/229.html"
            }
            
            if test_options['test_sights']:
                logger.info("测试景点爬取...")
                test_sights = spider.crawl_all_sights(max_sights=3)
                
                if test_sights and len(test_sights) > 0:
                    logger.info(f"测试成功，获取到 {len(test_sights)} 个景点样本")
                    
                    test_sights_dicts = []
                    for sight in test_sights:
                        if hasattr(sight, 'to_dict'):
                            test_sights_dicts.append(sight.to_dict())
                        elif isinstance(sight, dict):
                            test_sights_dicts.append(sight)
                        else:
                            try:
                                test_sights_dicts.append(vars(sight))
                            except:
                                logger.warning(f"无法转换的景点数据: {sight}")
                    
                    # 保存测试数据
                    json_file = storage.save_sights_to_json(test_sights_dicts, "debug_test_data.json")
                    csv_file = storage.save_sights_to_csv(test_sights_dicts, "debug_test_data.csv")
                    logger.info(f"测试景点数据已保存:")
                    if json_file:
                        logger.info(f"  JSON文件: {json_file}")
                    if csv_file:
                        logger.info(f"  CSV文件: {csv_file}")
                    
                    # 显示测试数据统计
                    show_data_stats(test_sights_dicts)
                else:
                    logger.error("景点爬取测试失败")
            
            if test_options['test_reviews'] and test_sights and len(test_sights) > 0:
                logger.info("\n🛠️ 测试评论爬取...")
                test_reviews = []
                
                for i, sight in enumerate(test_sights[:2]):  # 只测试前2个景点
                    if hasattr(sight, 'name'):
                        sight_name = sight.name
                        sight_url = sight.url
                    elif isinstance(sight, dict):
                        sight_name = sight.get('name', '未知景点')
                        sight_url = sight.get('url', '')
                    else:
                        continue
                    
                    if not sight_url or 'you.ctrip.com' not in sight_url:
                        logger.warning(f"景点 '{sight_name}' 的URL无效: {sight_url}")
                        continue
                        
                    logger.info(f"测试爬取景点 '{sight_name}' 的评论")
                    
                    # 获取评论
                    reviews = spider.get_sight_reviews(sight_url, max_reviews=20)
                    
                    if reviews:
                        logger.info(f"获取到 {len(reviews)} 条评论")
                        for review in reviews:
                            if not isinstance(review, dict):
                                review = review.to_dict() if hasattr(review, 'to_dict') else dict(review)
                            review['sight_name'] = sight_name
                            test_reviews.append(review)
                
                if test_reviews:
                    # 保存评论数据
                    review_json_file = storage.save_reviews_to_json(test_reviews, "debug_reviews.json")
                    review_csv_file = storage.save_reviews_to_csv(test_reviews, "debug_reviews.csv")
                    
                    # 保存组合数据
                    combined_json_file = storage.save_combined_data(test_sights, test_reviews, "debug_combined_data.json")
                    combined_csv_file = storage.save_combined_to_csv(test_sights, test_reviews, "debug_combined_data.csv")
                    
                    logger.info(f"测试评论数据已保存:")
                    if review_json_file:
                        logger.info(f"  评论JSON文件: {review_json_file}")
                    if review_csv_file:
                        logger.info(f"  评论CSV文件: {review_csv_file}")
                    if combined_json_file:
                        logger.info(f"  组合JSON文件: {combined_json_file}")
                    if combined_csv_file:
                        logger.info(f"  组合CSV文件: {combined_csv_file}")
                    
                    # 显示评论统计
                    show_review_stats(test_reviews)
                else:
                    logger.warning("评论爬取测试未获取到数据")
            
            logger.info("=" * 60)
            logger.info("🛠️ 调试模式完成")
            return
        
        # 正式爬取
        logger.info(f"🚀 正式爬取模式：计划爬取最多 {config.MAX_SIGHTS} 个景点")
        sights_data = spider.crawl_all_sights(max_sights=config.MAX_SIGHTS)
        
        if not sights_data:
            logger.warning("没有爬取到任何景点数据")
            return
        
        # 数据清洗
        cleaned_data = storage.clean_sight_data(sights_data)
        logger.info(f"数据清洗后剩余 {len(cleaned_data)} 个有效景点")
        
        # 数据质量验证
        validate_data_quality(cleaned_data)
        
        # 保存景点数据
        logger.info("💾 保存景点数据...")
        sights_json_file = storage.save_sights_to_json(cleaned_data)
        sights_csv_file = storage.save_sights_to_csv(cleaned_data)
        
        if sights_json_file:
            logger.info(f"✅ 景点JSON文件已保存: {sights_json_file}")
        else:
            logger.error("❌ 景点JSON文件保存失败")
        
        if sights_csv_file:
            logger.info(f"✅ 景点CSV文件已保存: {sights_csv_file}")
        else:
            logger.error("❌ 景点CSV文件保存失败")
        
        logger.info("=" * 60)
        logger.info(f"✅ 景点爬取完成！成功爬取 {len(cleaned_data)} 个景点数据")
        logger.info("=" * 60)
        
        # 显示数据统计
        show_data_stats(cleaned_data)
        
        # 爬取评论数据
        if config.CRAWL_REVIEWS:
            logger.info(f"📝 开始爬取评论数据，每个景点最多 {config.MAX_REVIEWS_PER_SIGHT} 条...")
            all_reviews = []
            
            # 爬取所有景点的评论
            max_sights_for_reviews = len(cleaned_data)
            logger.info(f"计划爬取所有 {max_sights_for_reviews} 个景点的评论")
            
            successful_sights = 0
            failed_sights = 0
            
            for i, sight in enumerate(cleaned_data[:max_sights_for_reviews]):
                # 获取景点信息
                if hasattr(sight, 'name'):
                    sight_name = sight.name
                    sight_url = sight.url
                elif isinstance(sight, dict):
                    sight_name = sight.get('name', '未知景点')
                    sight_url = sight.get('url', '')
                else:
                    sight_name = '未知景点'
                    sight_url = ''
                
                logger.info(f"爬取景点评论 ({i+1}/{max_sights_for_reviews}): '{sight_name}'")
                
                if not sight_url:
                    logger.warning(f"景点 {sight_name} 没有有效的URL，跳过")
                    failed_sights += 1
                    continue
                
                try:
                    # 获取评论
                    reviews = spider.get_sight_reviews(
                        sight_url, 
                        max_reviews=config.MAX_REVIEWS_PER_SIGHT
                    )
                    
                    if reviews:
                        logger.info(f"✓ 获取到 {len(reviews)} 条评论 (目标: {config.MAX_REVIEWS_PER_SIGHT}条)")
                        successful_sights += 1
                        
                        # 添加景点信息并收集
                        for review in reviews:
                            if not isinstance(review, dict):
                                review = review.to_dict() if hasattr(review, 'to_dict') else dict(review)
                            
                            review['sight_name'] = sight_name
                            review['sight_url'] = sight_url
                            all_reviews.append(review)
                    else:
                        logger.warning(f"✗ 景点 {sight_name} 没有获取到任何评论")
                        failed_sights += 1
                        
                except Exception as e:
                    logger.error(f"爬取评论失败: {e}")
                    failed_sights += 1
                
                # 请求间隔
                time.sleep(2)
                
                # 每处理10个景点输出一次进度
                if (i + 1) % 10 == 0:
                    logger.info(f"进度报告: 已处理 {i+1}/{max_sights_for_reviews} 个景点，成功: {successful_sights}, 失败: {failed_sights}")
            
            # 最终统计
            logger.info(f"评论爬取完成: 成功 {successful_sights} 个景点，失败 {failed_sights} 个景点")
            
            # 保存评论数据
            if all_reviews:
                logger.info("💾 保存评论数据...")
                review_json_file = storage.save_reviews_to_json(all_reviews)
                review_csv_file = storage.save_reviews_to_csv(all_reviews)
                
                if review_json_file:
                    logger.info(f"✅ 评论JSON文件已保存: {review_json_file}")
                else:
                    logger.error("❌ 评论JSON文件保存失败")
                
                if review_csv_file:
                    logger.info(f"✅ 评论CSV文件已保存: {review_csv_file}")
                else:
                    logger.error("❌ 评论CSV文件保存失败")
                
                # 保存组合数据
                logger.info("💾 保存组合数据...")
                combined_json_file = storage.save_combined_data(cleaned_data, all_reviews)
                combined_csv_file = storage.save_combined_to_csv(cleaned_data, all_reviews, separate_files=False)
                
                if combined_json_file:
                    logger.info(f"✅ 组合JSON文件已保存: {combined_json_file}")
                else:
                    logger.error("❌ 组合JSON文件保存失败")
                
                if combined_csv_file:
                    logger.info(f"✅ 组合CSV文件已保存: {combined_csv_file}")
                else:
                    logger.error("❌ 组合CSV文件保存失败")
                
                # 保存结构化CSV文件
                logger.info("💾 保存结构化CSV文件...")
                csv_results = storage.save_structured_csv(cleaned_data, all_reviews)
                
                if csv_results:
                    if 'sights_csv' in csv_results:
                        logger.info(f"✅ 景点CSV文件已保存: {os.path.basename(csv_results['sights_csv'])}")
                    if 'reviews_csv' in csv_results:
                        logger.info(f"✅ 评论CSV文件已保存: {os.path.basename(csv_results['reviews_csv'])}")
                
                # 导出SQL文件
                logger.info("💾 导出SQL文件...")
                sql_file = storage.export_to_sql(cleaned_data, all_reviews)
                if sql_file:
                    logger.info(f"✅ SQL文件已保存: {os.path.basename(sql_file)}")
                else:
                    logger.error("❌ SQL文件保存失败")
                
                # 显示详细统计
                logger.info("=" * 60)
                logger.info(f"✅ 评论爬取完成！成功获取 {len(all_reviews)} 条评论")
                show_review_stats(all_reviews)
                
                # 各景点评论数量统计
                sight_review_counts = Counter()
                for review in all_reviews:
                    sight_name = review.get('sight_name', '未知')
                    sight_review_counts[sight_name] += 1
                
                logger.info("📊 各景点评论数量统计:")
                top_sights = sight_review_counts.most_common(min(10, len(sight_review_counts)))
                for sight_name, count in top_sights:
                    logger.info(f"  {sight_name}: {count}条")
                
                # 统计评论分布
                total_reviews = len(all_reviews)
                if total_reviews > 0:
                    logger.info(f"📈 评论覆盖率: {successful_sights}/{max_sights_for_reviews} ({successful_sights/max_sights_for_reviews*100:.1f}%) 个景点有评论")
                    avg_reviews_per_sight = total_reviews / successful_sights if successful_sights > 0 else 0
                    logger.info(f"📈 平均每个成功景点: {avg_reviews_per_sight:.1f} 条评论")
                
            else:
                logger.warning("没有爬取到任何评论数据")
        
        logger.info("=" * 60)
        logger.info("🎉 所有任务完成！")
        logger.info("=" * 60)
        
    except Exception as e:
        logger.error(f"程序执行失败: {e}")
        import traceback
        logger.error(traceback.format_exc())

def show_data_stats(sights_data):
    """显示数据统计信息"""
    if not sights_data:
        return
    
    logger = logging.getLogger('main')
    
    total_sights = len(sights_data)
    
    ratings = []
    for sight in sights_data:
        if hasattr(sight, 'rating'):
            rating_value = sight.rating
        elif isinstance(sight, dict):
            rating_value = sight.get('rating', 0)
        else:
            rating_value = 0
        
        if rating_value > 0:
            ratings.append(rating_value)
    
    if ratings:
        avg_rating = sum(ratings) / len(ratings)
        max_rating = max(ratings)
        min_rating = min(ratings)
    else:
        avg_rating = max_rating = min_rating = 0
    
    review_counts = []
    total_reviews = 0
    for sight in sights_data:
        if hasattr(sight, 'review_count'):
            count = sight.review_count
        elif isinstance(sight, dict):
            count = sight.get('review_count', 0)
        else:
            count = 0
        
        review_counts.append(count)
        total_reviews += count
    
    avg_reviews = total_reviews / total_sights if total_sights > 0 else 0
    
    name_complete = 0
    address_complete = 0
    intro_complete = 0
    rating_complete = len(ratings)
    
    for sight in sights_data:
        if hasattr(sight, 'name'):
            name = sight.name
        elif isinstance(sight, dict):
            name = sight.get('name', '')
        else:
            name = ''
        
        if name and name != '未知':
            name_complete += 1
        
        if hasattr(sight, 'address'):
            address = sight.address
        elif isinstance(sight, dict):
            address = sight.get('address', '')
        else:
            address = ''
        
        if address and address != '未知':
            address_complete += 1
        
        if hasattr(sight, 'introduction'):
            intro = sight.introduction
        elif isinstance(sight, dict):
            intro = sight.get('introduction', '')
        else:
            intro = ''
        
        if intro:
            intro_complete += 1
    
    logger.info("📊 详细数据统计:")
    logger.info(f"   总景点数: {total_sights}")
    logger.info(f"   平均评分: {avg_rating:.2f} (最高: {max_rating:.1f}, 最低: {min_rating:.1f})")
    logger.info(f"   总评论数: {total_reviews} (平均: {avg_reviews:.1f})")
    
    logger.info("✅ 数据完整性:")
    logger.info(f"   名称完整率: {name_complete}/{total_sights} ({name_complete/total_sights*100:.1f}%)")
    logger.info(f"   评分完整率: {rating_complete}/{total_sights} ({rating_complete/total_sights*100:.1f}%)")
    logger.info(f"   地址完整率: {address_complete}/{total_sights} ({address_complete/total_sights*100:.1f}%)")
    logger.info(f"   介绍完整率: {intro_complete}/{total_sights} ({intro_complete/total_sights*100:.1f}%)")
    
    if ratings:
        rating_ranges = {'5星': 0, '4星': 0, '3星': 0, '2星': 0, '1星': 0}
        for rating in ratings:
            if rating >= 4.5:
                rating_ranges['5星'] += 1
            elif rating >= 3.5:
                rating_ranges['4星'] += 1
            elif rating >= 2.5:
                rating_ranges['3星'] += 1
            elif rating >= 1.5:
                rating_ranges['2星'] += 1
            else:
                rating_ranges['1星'] += 1
        
        logger.info("⭐ 评分分布:")
        for range_name, count in rating_ranges.items():
            if count > 0:
                percentage = (count / len(ratings)) * 100
                logger.info(f"   {range_name}: {count}个景点 ({percentage:.1f}%)")

if __name__ == "__main__":
    main()
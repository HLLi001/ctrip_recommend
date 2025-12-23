# utils/database_reader.py - 完整修复版，包含datetime转换
import pymysql
import pandas as pd
import logging
import datetime
from typing import List, Dict, Any, Optional
from .config import config

class DatabaseReader:
    """数据库读取器 - 完整修复版"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.db_config = config.get_database_config()
    
    def _convert_datetime_fields(self, data: List[Dict]) -> List[Dict]:
        """转换datetime字段为字符串"""
        converted_data = []
        for item in data:
            converted_item = {}
            for key, value in item.items():
                if isinstance(value, datetime.datetime):
                    converted_item[key] = value.strftime('%Y-%m-%d %H:%M:%S')
                elif isinstance(value, datetime.date):
                    converted_item[key] = value.strftime('%Y-%m-%d')
                elif isinstance(value, datetime.timedelta):
                    # 通常不会出现，但以防万一
                    converted_item[key] = str(value)
                elif value is None:
                    converted_item[key] = ''  # 空值转为空字符串
                else:
                    converted_item[key] = value
            converted_data.append(converted_item)
        return converted_data
    
    def test_connection(self) -> bool:
        """测试数据库连接"""
        try:
            connection = pymysql.connect(**self.db_config)
            connection.close()
            self.logger.info("✅ 数据库连接测试成功")
            return True
        except Exception as e:
            self.logger.error(f"❌ 数据库连接失败: {e}")
            return False
    
    def get_sights_data(self, limit: int = 1000) -> List[Dict]:
        """获取景点数据 - 匹配你的表结构"""
        try:
            connection = pymysql.connect(**self.db_config)
            
            with connection.cursor(pymysql.cursors.DictCursor) as cursor:
                # 修正的SQL查询：根据你的表结构
                sql = """
                SELECT 
                    id, name, rating, address, 
                    introduction, review_count,
                    url, city, tags, created_at
                FROM sights
                WHERE rating > 0
                ORDER BY id
                LIMIT %s
                """
                cursor.execute(sql, (limit,))
                sights_data = cursor.fetchall()
            
            connection.close()
            
            # 转换datetime字段
            sights_data = self._convert_datetime_fields(sights_data)
            
            self.logger.info(f"✅ 从数据库读取 {len(sights_data)} 条景点数据")
            return sights_data
        
        except Exception as e:
            self.logger.error(f"❌ 读取景点数据失败: {e}")
            import traceback
            self.logger.error(traceback.format_exc())
            return []
    
    def get_reviews_data(self, sight_ids: List[int] = None, limit: int = 5000) -> List[Dict]:
        """获取评论数据 - 匹配你的表结构"""
        try:
            connection = pymysql.connect(**self.db_config)
            
            with connection.cursor(pymysql.cursors.DictCursor) as cursor:
                # 修正的SQL查询：使用你的实际字段名
                sql = """
                SELECT 
                    id, sight_id, sight_name, user_name,
                    rating, content, review_time, useful_count,
                    source, sight_url
                FROM reviews
                WHERE 1=1
                """
                params = []
                
                if sight_ids:
                    placeholders = ', '.join(['%s'] * len(sight_ids))
                    sql += f" AND sight_id IN ({placeholders})"
                    params.extend(sight_ids)
                
                sql += " ORDER BY id LIMIT %s"
                params.append(limit)
                
                cursor.execute(sql, params)
                reviews_data = cursor.fetchall()
            
            connection.close()
            
            # 转换datetime字段
            reviews_data = self._convert_datetime_fields(reviews_data)
            
            self.logger.info(f"✅ 从数据库读取 {len(reviews_data)} 条评论数据")
            return reviews_data
        
        except Exception as e:
            self.logger.error(f"❌ 读取评论数据失败: {e}")
            import traceback
            self.logger.error(traceback.format_exc())
            return []
    
    def get_combined_data(self, sights_limit: int = 1000, reviews_limit: int = 5000) -> Dict:
        """获取组合数据（景点+评论）"""
        sights = self.get_sights_data(sights_limit)
        
        if not sights:
            return {'sights': [], 'reviews': []}
        
        # 获取景点ID列表
        sight_ids = [sight['id'] for sight in sights if 'id' in sight]
        reviews = self.get_reviews_data(sight_ids, reviews_limit)
        
        return {
            'sights': sights,
            'reviews': reviews
        }
    
    def get_table_stats(self) -> Dict:
        """获取数据库表统计信息"""
        try:
            connection = pymysql.connect(**self.db_config)
            
            with connection.cursor(pymysql.cursors.DictCursor) as cursor:
                # 获取景点表统计
                cursor.execute("SELECT COUNT(*) as count FROM sights")
                sights_count = cursor.fetchone()['count']
                
                cursor.execute("SELECT COUNT(*) as count FROM reviews")
                reviews_count = cursor.fetchone()['count']
                
                # 根据你的表结构调整
                cursor.execute("""
                    SELECT 
                        COUNT(DISTINCT city) as city_count,
                        AVG(rating) as avg_rating,
                        MIN(rating) as min_rating,
                        MAX(rating) as max_rating,
                        SUM(review_count) as total_reviews
                    FROM sights
                    WHERE rating > 0
                """)
                sights_stats = cursor.fetchone()
            
            connection.close()
            
            stats = {
                'sights_count': sights_count,
                'reviews_count': reviews_count,
                'city_count': sights_stats['city_count'] or 0,
                'avg_rating': float(sights_stats['avg_rating'] or 0),
                'min_rating': float(sights_stats['min_rating'] or 0),
                'max_rating': float(sights_stats['max_rating'] or 0),
                'total_reviews': sights_stats['total_reviews'] or 0,
                'rating_range': f"{sights_stats['min_rating'] or 0:.1f} - {sights_stats['max_rating'] or 0:.1f}"
            }
            
            self.logger.info("📊 数据库统计信息:")
            self.logger.info(f"  景点数: {stats['sights_count']}")
            self.logger.info(f"  评论数: {stats['reviews_count']}")
            self.logger.info(f"  城市数: {stats['city_count']}")
            self.logger.info(f"  平均评分: {stats['avg_rating']:.2f}")
            self.logger.info(f"  评分范围: {stats['rating_range']}")
            self.logger.info(f"  总评论数（来自景点）: {stats['total_reviews']}")
            
            return stats
        
        except Exception as e:
            self.logger.error(f"❌ 获取数据库统计失败: {e}")
            import traceback
            self.logger.error(traceback.format_exc())
            return {}
    
    def get_city_distribution(self) -> List[Dict]:
        """获取城市分布统计"""
        try:
            connection = pymysql.connect(**self.db_config)
            
            with connection.cursor(pymysql.cursors.DictCursor) as cursor:
                sql = """
                SELECT 
                    city,
                    COUNT(*) as sight_count,
                    AVG(rating) as avg_rating,
                    SUM(review_count) as total_reviews
                FROM sights
                WHERE city IS NOT NULL AND city != ''
                GROUP BY city
                ORDER BY sight_count DESC
                LIMIT 20
                """
                cursor.execute(sql)
                city_stats = cursor.fetchall()
            
            connection.close()
            
            # 转换浮点数，保留2位小数
            for item in city_stats:
                if 'avg_rating' in item and item['avg_rating']:
                    item['avg_rating'] = round(float(item['avg_rating']), 2)
            
            return city_stats
        
        except Exception as e:
            self.logger.error(f"❌ 获取城市分布失败: {e}")
            return []
    
    def export_to_dataframe(self) -> Dict[str, pd.DataFrame]:
        """导出为DataFrame格式"""
        data = self.get_combined_data()
        
        sights_df = pd.DataFrame(data['sights'])
        reviews_df = pd.DataFrame(data['reviews'])
        
        return {
            'sights': sights_df,
            'reviews': reviews_df
        }

# 单例实例
db_reader = DatabaseReader()
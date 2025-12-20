# utils/file_storage.py
import json
import csv
import os
import logging
import time
from datetime import datetime
from config import config

class FileStorage:
    """文件存储管理器 - 确保文件保存"""
    
    def __init__(self):
        self.data_dir = config.DATA_DIR
        self.logger = logging.getLogger('file_storage')
        
        # 确保数据目录存在
        os.makedirs(self.data_dir, exist_ok=True)
    
    def save_sights_to_json(self, sights_data, filename=None):
        """保存景点数据到JSON文件"""
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"sights_data_{timestamp}.json"
        
        filepath = os.path.join(self.data_dir, filename)
        
        try:
            # 转换为可序列化的字典列表
            data_to_save = []
            for sight in sights_data:
                if hasattr(sight, 'to_dict'):
                    data_to_save.append(sight.to_dict())
                elif isinstance(sight, dict):
                    data_to_save.append(sight)
                else:
                    # 尝试转换为字典
                    try:
                        data_to_save.append(vars(sight))
                    except:
                        self.logger.warning(f"无法序列化的景点数据: {sight}")
            
            if not data_to_save:
                self.logger.warning("没有数据可保存")
                return None
            
            # 写入文件
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data_to_save, f, ensure_ascii=False, indent=2)
            
            self.logger.info(f"成功保存 {len(data_to_save)} 条景点数据到: {filepath}")
            return filepath
            
        except Exception as e:
            self.logger.error(f"保存JSON文件失败: {e}")
            import traceback
            self.logger.error(traceback.format_exc())
            return None
    
    def save_sights_to_csv(self, sights_data, filename=None):
        """保存景点数据到CSV文件"""
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"sights_data_{timestamp}.csv"
        
        filepath = os.path.join(self.data_dir, filename)
        
        try:
            if not sights_data:
                self.logger.warning("没有数据可保存")
                return None
            
            # 准备数据行
            rows = []
            for sight in sights_data:
                if hasattr(sight, 'to_dict'):
                    rows.append(sight.to_dict())
                elif isinstance(sight, dict):
                    rows.append(sight)
                else:
                    # 尝试转换为字典
                    try:
                        rows.append(vars(sight))
                    except:
                        self.logger.warning(f"无法转换为字典的景点数据: {sight}")
            
            if not rows:
                self.logger.warning("没有有效的可保存数据")
                return None
            
            # 获取字段名
            fieldnames = list(rows[0].keys())
            
            # 写入CSV文件
            with open(filepath, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(rows)
            
            self.logger.info(f"成功保存 {len(rows)} 条景点数据到: {filepath}")
            return filepath
            
        except Exception as e:
            self.logger.error(f"保存CSV文件失败: {e}")
            import traceback
            self.logger.error(traceback.format_exc())
            return None
    
    def save_reviews_to_json(self, reviews_data, filename=None):
        """保存评论数据到JSON文件"""
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"reviews_data_{timestamp}.json"
        
        filepath = os.path.join(self.data_dir, filename)
        
        try:
            # 确保所有评论数据都是可序列化的字典格式
            serializable_reviews = []
            for review in reviews_data:
                if isinstance(review, dict):
                    serializable_reviews.append(review)
                elif hasattr(review, 'to_dict'):
                    serializable_reviews.append(review.to_dict())
                else:
                    # 尝试转换为字典
                    try:
                        serializable_reviews.append(vars(review))
                    except:
                        self.logger.warning(f"无法序列化的评论数据: {review}")
            
            if not serializable_reviews:
                self.logger.warning("没有评论数据可保存")
                return None
            
            # 写入文件
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(serializable_reviews, f, ensure_ascii=False, indent=2)
            
            self.logger.info(f"成功保存 {len(serializable_reviews)} 条评论数据到: {filepath}")
            return filepath
            
        except Exception as e:
            self.logger.error(f"保存评论JSON文件失败: {e}")
            import traceback
            self.logger.error(traceback.format_exc())
            return None
    
    def save_reviews_to_csv(self, reviews_data, filename=None):
        """保存评论数据到CSV文件"""
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"reviews_data_{timestamp}.csv"
        
        filepath = os.path.join(self.data_dir, filename)
        
        try:
            if not reviews_data:
                self.logger.warning("没有评论数据可保存")
                return None
            
            # 准备数据行
            rows = []
            for review in reviews_data:
                if isinstance(review, dict):
                    rows.append(review)
                elif hasattr(review, 'to_dict'):
                    rows.append(review.to_dict())
                else:
                    # 尝试转换为字典
                    try:
                        rows.append(vars(review))
                    except:
                        self.logger.warning(f"无法转换为字典的评论数据: {review}")
            
            if not rows:
                self.logger.warning("没有有效的评论数据可保存")
                return None
            
            # 获取字段名（使用第一个评论的键）
            fieldnames = list(rows[0].keys())
            
            # 写入CSV文件
            with open(filepath, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(rows)
            
            self.logger.info(f"成功保存 {len(rows)} 条评论数据到: {filepath}")
            return filepath
            
        except Exception as e:
            self.logger.error(f"保存评论CSV文件失败: {e}")
            import traceback
            self.logger.error(traceback.format_exc())
            return None
    
    def save_combined_data(self, sights_data, reviews_data, filename=None):
        """保存景点和评论的组合数据到JSON文件"""
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"ctrip_combined_{timestamp}.json"
        
        filepath = os.path.join(self.data_dir, filename)
        
        try:
            # 准备景点数据
            serializable_sights = []
            for sight in sights_data:
                if hasattr(sight, 'to_dict'):
                    serializable_sights.append(sight.to_dict())
                elif isinstance(sight, dict):
                    serializable_sights.append(sight)
                else:
                    try:
                        serializable_sights.append(vars(sight))
                    except:
                        self.logger.warning(f"无法序列化的景点数据: {sight}")
            
            if not serializable_sights:
                self.logger.warning("没有景点数据可保存")
                return None
            
            # 准备评论数据（按景点分组）
            reviews_by_sight = {}
            for review in reviews_data:
                if isinstance(review, dict):
                    sight_name = review.get('sight_name', '未知景点')
                elif hasattr(review, 'sight_name'):
                    sight_name = review.sight_name
                else:
                    sight_name = '未知景点'
                
                # 转换为字典
                if isinstance(review, dict):
                    review_dict = review
                elif hasattr(review, 'to_dict'):
                    review_dict = review.to_dict()
                else:
                    try:
                        review_dict = vars(review)
                    except:
                        self.logger.warning(f"无法序列化的评论数据: {review}")
                        continue
                
                if sight_name not in reviews_by_sight:
                    reviews_by_sight[sight_name] = []
                
                reviews_by_sight[sight_name].append(review_dict)
            
            # 创建组合数据结构
            combined_data = {
                'metadata': {
                    'total_sights': len(serializable_sights),
                    'total_reviews': len(reviews_data),
                    'generated_at': datetime.now().isoformat(),
                    'source': '携程旅行',
                    'version': '1.0'
                },
                'sights': []
            }
            
            # 将评论数据附加到对应的景点
            for sight in serializable_sights:
                sight_name = sight.get('name', '未知景点')
                if sight_name in reviews_by_sight:
                    sight['reviews'] = reviews_by_sight[sight_name]
                    sight['review_count_actual'] = len(reviews_by_sight[sight_name])
                else:
                    sight['reviews'] = []
                    sight['review_count_actual'] = 0
                
                combined_data['sights'].append(sight)
            
            # 写入文件
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(combined_data, f, ensure_ascii=False, indent=2)
            
            self.logger.info(f"成功保存组合数据到: {filepath}")
            self.logger.info(f"  景点数: {len(serializable_sights)}")
            self.logger.info(f"  总评论数: {len(reviews_data)}")
            
            return filepath
            
        except Exception as e:
            self.logger.error(f"保存组合数据失败: {e}")
            import traceback
            self.logger.error(traceback.format_exc())
            return None
    
    def save_combined_to_csv(self, sights_data, reviews_data, filename=None, separate_files=False):
        """保存景点和评论的组合数据到CSV文件"""
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"ctrip_data_{timestamp}.csv"
        
        filepath = os.path.join(self.data_dir, filename)
        
        try:
            if not sights_data and not reviews_data:
                self.logger.warning("没有数据可保存")
                return None
            
            # 准备景点数据
            sight_rows = []
            for sight in sights_data:
                if hasattr(sight, 'to_dict'):
                    sight_rows.append(sight.to_dict())
                elif isinstance(sight, dict):
                    sight_rows.append(sight)
                else:
                    try:
                        sight_rows.append(vars(sight))
                    except:
                        self.logger.warning(f"无法转换的景点数据: {sight}")
            
            # 准备评论数据
            review_rows = []
            for review in reviews_data:
                if isinstance(review, dict):
                    review_rows.append(review)
                elif hasattr(review, 'to_dict'):
                    review_rows.append(review.to_dict())
                else:
                    try:
                        review_rows.append(vars(review))
                    except:
                        self.logger.warning(f"无法转换的评论数据: {review}")
            
            # 为景点和评论数据添加类型标识
            for row in sight_rows:
                row['data_type'] = 'sight'
            
            for row in review_rows:
                row['data_type'] = 'review'
            
            # 合并所有数据
            all_rows = sight_rows + review_rows
            
            if not all_rows:
                self.logger.warning("合并后没有数据可保存")
                return None
            
            # 获取所有可能的字段
            all_fields = set()
            for row in all_rows:
                all_fields.update(row.keys())
            
            # 排序字段，让重要字段在前面
            field_order = [
                'data_type', 'name', 'sight_name', 'user_name', 'rating', 
                'address', 'introduction', 'review_count', 'content',
                'review_time', 'url', 'sight_url', 'city', 'tags',
                'useful_count', 'source', 'page'
            ]
            
            # 确保所有字段都在列表中
            ordered_fields = []
            for field in field_order:
                if field in all_fields:
                    ordered_fields.append(field)
                    all_fields.remove(field)
            
            # 添加剩余的字段
            ordered_fields.extend(sorted(all_fields))
            
            # 写入CSV文件
            with open(filepath, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=ordered_fields)
                writer.writeheader()
                writer.writerows(all_rows)
            
            self.logger.info(f"成功保存组合CSV数据到: {filepath}")
            self.logger.info(f"  总记录数: {len(all_rows)}")
            self.logger.info(f"  景点数: {len(sight_rows)}")
            self.logger.info(f"  评论数: {len(review_rows)}")
            
            return filepath
            
        except Exception as e:
            self.logger.error(f"保存组合CSV数据失败: {e}")
            import traceback
            self.logger.error(traceback.format_exc())
            return None
    
    def save_structured_csv(self, sights_data, reviews_data, prefix=None):
        """保存结构化CSV文件（景点和评论分开文件）"""
        if prefix is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            prefix = f"ctrip_{timestamp}"
        
        results = {}
        
        # 保存景点数据
        sights_filename = f"{prefix}_sights.csv"
        sights_path = os.path.join(self.data_dir, sights_filename)
        
        if sights_data:
            sight_rows = []
            for sight in sights_data:
                if hasattr(sight, 'to_dict'):
                    sight_rows.append(sight.to_dict())
                elif isinstance(sight, dict):
                    sight_rows.append(sight)
                else:
                    try:
                        sight_rows.append(vars(sight))
                    except:
                        self.logger.warning(f"无法转换的景点数据: {sight}")
            
            if sight_rows:
                # 确定字段顺序
                sight_fields = []
                if sight_rows:
                    sight_fields = list(sight_rows[0].keys())
                    # 重要字段放前面
                    priority_fields = ['name', 'rating', 'address', 'introduction', 'review_count', 'url', 'city']
                    for field in priority_fields:
                        if field in sight_fields:
                            sight_fields.remove(field)
                            sight_fields.insert(0, field)
                
                # 写入文件
                with open(sights_path, 'w', newline='', encoding='utf-8') as f:
                    writer = csv.DictWriter(f, fieldnames=sight_fields)
                    writer.writeheader()
                    writer.writerows(sight_rows)
                
                results['sights_csv'] = sights_path
                self.logger.info(f"保存景点CSV: {sights_path} ({len(sight_rows)}条)")
        
        # 保存评论数据
        reviews_filename = f"{prefix}_reviews.csv"
        reviews_path = os.path.join(self.data_dir, reviews_filename)
        
        if reviews_data:
            review_rows = []
            for review in reviews_data:
                if isinstance(review, dict):
                    review_rows.append(review)
                elif hasattr(review, 'to_dict'):
                    review_rows.append(review.to_dict())
                else:
                    try:
                        review_rows.append(vars(review))
                    except:
                        self.logger.warning(f"无法转换的评论数据: {review}")
            
            if review_rows:
                # 确定字段顺序
                review_fields = []
                if review_rows:
                    review_fields = list(review_rows[0].keys())
                    # 重要字段放前面
                    priority_fields = ['sight_name', 'user_name', 'rating', 'content', 'review_time', 'sight_url']
                    for field in priority_fields:
                        if field in review_fields:
                            review_fields.remove(field)
                            review_fields.insert(0, field)
                
                # 写入文件
                with open(reviews_path, 'w', newline='', encoding='utf-8') as f:
                    writer = csv.DictWriter(f, fieldnames=review_fields)
                    writer.writeheader()
                    writer.writerows(review_rows)
                
                results['reviews_csv'] = reviews_path
                self.logger.info(f"保存评论CSV: {reviews_path} ({len(review_rows)}条)")
        
        return results
    
    def clean_sight_data(self, sights_data):
        """清洗景点数据"""
        cleaned_data = []
        seen_names = set()
        
        for sight in sights_data:
            # 转换为字典格式
            if hasattr(sight, 'to_dict'):
                data = sight.to_dict()
            elif isinstance(sight, dict):
                data = sight
            else:
                try:
                    data = vars(sight)
                except:
                    self.logger.warning(f"无法清洗的景点数据: {sight}")
                    continue
            
            # 数据验证
            if not self.is_valid_sight_data(data):
                continue
                
            # 去重（基于名称）
            name = data.get('name', '')
            if name in seen_names:
                continue
            seen_names.add(name)
            
            # 数据标准化
            data = self.normalize_sight_data(data)
            cleaned_data.append(data)
        
        return cleaned_data
    
    def is_valid_sight_data(self, data):
        """验证景点数据有效性"""
        # 名称不能为空
        if not data.get('name') or data['name'] == '未知':
            return False
        
        # 评分在合理范围内
        rating = data.get('rating', 0)
        if rating < 0 or rating > 5:
            return False
        
        # 评论数不能为负数
        if data.get('review_count', 0) < 0:
            return False
        
        return True
    
    def normalize_sight_data(self, data):
        """标准化景点数据"""
        # 清理名称
        data['name'] = data['name'].strip()
        
        # 确保评分为浮点数
        data['rating'] = float(data.get('rating', 0))
        
        # 确保评论数为整数
        data['review_count'] = int(data.get('review_count', 0))
        
        # 清理地址
        if data.get('address'):
            data['address'] = data['address'].strip()
        
        # 清理介绍
        if data.get('introduction'):
            data['introduction'] = data['introduction'].strip()[:500]
        
        # 清理URL
        if data.get('url'):
            data['url'] = data['url'].strip()
        
        # 清理城市
        if data.get('city'):
            data['city'] = data['city'].strip()
        
        # 清理标签
        if data.get('tags'):
            if isinstance(data['tags'], str):
                data['tags'] = [tag.strip() for tag in data['tags'].split(',') if tag.strip()]
            elif isinstance(data['tags'], list):
                data['tags'] = [str(tag).strip() for tag in data['tags'] if tag]
        
        return data
    
    def export_to_sql(self, sights_data, reviews_data, sql_file=None):
        """导出数据为SQL文件"""
        if sql_file is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            sql_file = f"ctrip_data_{timestamp}.sql"
        
        filepath = os.path.join(self.data_dir, sql_file)
        
        try:
            # 准备景点数据
            sight_rows = []
            for sight in sights_data:
                if hasattr(sight, 'to_dict'):
                    sight_rows.append(sight.to_dict())
                elif isinstance(sight, dict):
                    sight_rows.append(sight)
                else:
                    try:
                        sight_rows.append(vars(sight))
                    except:
                        self.logger.warning(f"无法转换的景点数据: {sight}")
            
            # 准备评论数据
            review_rows = []
            for review in reviews_data:
                if isinstance(review, dict):
                    review_rows.append(review)
                elif hasattr(review, 'to_dict'):
                    review_rows.append(review.to_dict())
                else:
                    try:
                        review_rows.append(vars(review))
                    except:
                        self.logger.warning(f"无法转换的评论数据: {review}")
            
            with open(filepath, 'w', encoding='utf-8') as f:
                # 写入SQL头
                f.write("-- 携程旅行数据SQL导出\n")
                f.write(f"-- 生成时间: {datetime.now().isoformat()}\n")
                f.write(f"-- 景点数: {len(sight_rows)}\n")
                f.write(f"-- 评论数: {len(review_rows)}\n")
                f.write("\n")
                
                # 创建表语句
                f.write("-- 创建景点表\n")
                f.write("CREATE TABLE IF NOT EXISTS sights (\n")
                f.write("    id INT AUTO_INCREMENT PRIMARY KEY,\n")
                f.write("    name VARCHAR(255) NOT NULL,\n")
                f.write("    rating FLOAT,\n")
                f.write("    address TEXT,\n")
                f.write("    introduction TEXT,\n")
                f.write("    review_count INT,\n")
                f.write("    url VARCHAR(500),\n")
                f.write("    city VARCHAR(100),\n")
                f.write("    tags TEXT,\n")
                f.write("    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP\n")
                f.write(");\n\n")
                
                f.write("-- 创建评论表\n")
                f.write("CREATE TABLE IF NOT EXISTS reviews (\n")
                f.write("    id INT AUTO_INCREMENT PRIMARY KEY,\n")
                f.write("    sight_id INT,\n")
                f.write("    sight_name VARCHAR(255),\n")
                f.write("    user_name VARCHAR(100),\n")
                f.write("    rating FLOAT,\n")
                f.write("    content TEXT,\n")
                f.write("    review_time VARCHAR(50),\n")
                f.write("    useful_count INT DEFAULT 0,\n")
                f.write("    source VARCHAR(50),\n")
                f.write("    sight_url VARCHAR(500),\n")
                f.write("    FOREIGN KEY (sight_id) REFERENCES sights(id)\n")
                f.write(");\n\n")
                
                # 创建索引
                f.write("-- 创建索引\n")
                f.write("CREATE INDEX idx_sight_name ON sights (name);\n")
                f.write("CREATE INDEX idx_review_sight ON reviews (sight_id);\n")
                f.write("CREATE INDEX idx_review_time ON reviews (review_time);\n\n")
                
                # 插入景点数据
                if sight_rows:
                    f.write("-- 插入景点数据\n")
                    for i, sight in enumerate(sight_rows, 1):
                        # 转义特殊字符
                        name = sight.get('name', '').replace("'", "''")
                        address = sight.get('address', '').replace("'", "''")
                        introduction = sight.get('introduction', '').replace("'", "''")
                        url = sight.get('url', '').replace("'", "''")
                        city = sight.get('city', '').replace("'", "''")
                        
                        # 处理tags
                        tags = sight.get('tags', [])
                        if isinstance(tags, list):
                            tags_str = ','.join(tags)
                        else:
                            tags_str = str(tags)
                        tags_str = tags_str.replace("'", "''")
                        
                        f.write(f"INSERT INTO sights (name, rating, address, introduction, review_count, url, city, tags) VALUES (\n")
                        f.write(f"    '{name}',\n")
                        f.write(f"    {sight.get('rating', 0)},\n")
                        f.write(f"    '{address}',\n")
                        f.write(f"    '{introduction}',\n")
                        f.write(f"    {sight.get('review_count', 0)},\n")
                        f.write(f"    '{url}',\n")
                        f.write(f"    '{city}',\n")
                        f.write(f"    '{tags_str}'\n")
                        f.write(");\n")
                    
                    f.write("\n")
                
                # 插入评论数据
                if review_rows:
                    f.write("-- 插入评论数据\n")
                    for review in review_rows:
                        sight_name = review.get('sight_name', '').replace("'", "''")
                        user_name = review.get('user_name', '匿名用户').replace("'", "''")
                        content = review.get('content', '').replace("'", "''")
                        review_time = review.get('review_time', '').replace("'", "''")
                        source = review.get('source', 'standard').replace("'", "''")
                        sight_url = review.get('sight_url', '').replace("'", "''")
                        
                        f.write(f"INSERT INTO reviews (sight_id, sight_name, user_name, rating, content, review_time, useful_count, source, sight_url) VALUES (\n")
                        f.write(f"    (SELECT id FROM sights WHERE name = '{sight_name}' LIMIT 1),\n")
                        f.write(f"    '{sight_name}',\n")
                        f.write(f"    '{user_name}',\n")
                        f.write(f"    {review.get('rating', 0)},\n")
                        f.write(f"    '{content}',\n")
                        f.write(f"    '{review_time}',\n")
                        f.write(f"    {review.get('useful_count', 0)},\n")
                        f.write(f"    '{source}',\n")
                        f.write(f"    '{sight_url}'\n")
                        f.write(");\n")
            
            self.logger.info(f"成功导出SQL文件: {filepath}")
            self.logger.info(f"  景点数: {len(sight_rows)}")
            self.logger.info(f"  评论数: {len(review_rows)}")
            
            return filepath
            
        except Exception as e:
            self.logger.error(f"导出SQL文件失败: {e}")
            import traceback
            self.logger.error(traceback.format_exc())
            return None
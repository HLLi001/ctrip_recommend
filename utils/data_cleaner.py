# utils/data_cleaner.py - 针对30个城市的数据清洗模块
import re
import json
import logging
from typing import Dict, List, Any, Optional, Tuple
import pandas as pd
from collections import Counter, defaultdict
import os

class CityExtractor:
    """城市提取器 - 针对30个目标城市的提取"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        
        # 你的30个目标城市
        self.target_cities = [
            "北京", "上海", "广州", "深圳", "成都", "杭州", "重庆", "武汉", 
            "西安", "苏州", "天津", "南京", "郑州", "长沙", "东莞", "厦门", 
            "昆明", "三亚", "青岛", "大连", "沈阳", "宁波", "无锡", "福州", 
            "合肥", "哈尔滨", "济南", "太原", "长春", "南昌"
        ]
        
        # 城市别名映射（处理常见别名）
        self.city_aliases = {
            "北京市": "北京",
            "上海市": "上海",
            "广州市": "广州",
            "深圳市": "深圳",
            "成都市": "成都",
            "杭州市": "杭州",
            "重庆市": "重庆",
            "武汉市": "武汉",
            "西安市": "西安",
            "苏州市": "苏州",
            "天津市": "天津",
            "南京市": "南京",
            "郑州市": "郑州",
            "长沙市": "长沙",
            "东莞市": "东莞",
            "厦门市": "厦门",
            "昆明市": "昆明",
            "三亚市": "三亚",
            "青岛市": "青岛",
            "大连市": "大连",
            "沈阳市": "沈阳",
            "宁波市": "宁波",
            "无锡市": "无锡",
            "福州市": "福州",
            "合肥市": "合肥",
            "哈尔滨市": "哈尔滨",
            "济南市": "济南",
            "太原市": "太原",
            "长春市": "长春",
            "南昌市": "南昌",
            
            # 常见简称/别称
            "冰城": "哈尔滨",
            "蓉城": "成都",
            "羊城": "广州",
            "鹏城": "深圳",
            "春城": "昆明",
            "榕城": "福州",
            "石头城": "南京",
            "泉城": "济南",
            "星城": "长沙",
        }
        
        # 特殊景点映射（景点名称直接映射到城市）
        self.special_attraction_mapping = {
            # 北京
            "故宫": "北京",
            "故宫博物院": "北京",
            "颐和园": "北京",
            "天坛": "北京",
            "长城": "北京",
            "八达岭长城": "北京",
            "圆明园": "北京",
            "鸟巢": "北京",
            "水立方": "北京",
            
            # 上海
            "外滩": "上海",
            "东方明珠": "上海",
            "迪士尼": "上海",
            "上海迪士尼": "上海",
            "豫园": "上海",
            "南京路": "上海",
            
            # 广州
            "广州塔": "广州",
            "小蛮腰": "广州",
            "白云山": "广州",
            "长隆": "广州",
            "广州长隆": "广州",
            
            # 深圳
            "世界之窗": "深圳",
            "欢乐谷": "深圳",
            "深圳欢乐谷": "深圳",
            "大梅沙": "深圳",
            
            # 成都
            "宽窄巷子": "成都",
            "锦里": "成都",
            "武侯祠": "成都",
            "都江堰": "成都",
            "青城山": "成都",
            
            # 杭州
            "西湖": "杭州",
            "杭州西湖": "杭州",
            "灵隐寺": "杭州",
            "雷峰塔": "杭州",
            
            # 重庆
            "洪崖洞": "重庆",
            "解放碑": "重庆",
            "磁器口": "重庆",
            "长江索道": "重庆",
            
            # 西安
            "兵马俑": "西安",
            "秦始皇兵马俑": "西安",
            "大雁塔": "西安",
            "钟楼": "西安",
            "华清宫": "西安",
            
            # 其他城市知名景点
            "拙政园": "苏州",
            "狮子林": "苏州",
            "夫子庙": "南京",
            "中山陵": "南京",
            "橘子洲": "长沙",
            "岳麓山": "长沙",
            "鼓浪屿": "厦门",
            "曾厝垵": "厦门",
            "天涯海角": "三亚",
            "亚龙湾": "三亚",
            "崂山": "青岛",
            "栈桥": "青岛",
            "星海广场": "大连",
            "老虎滩": "大连",
            "沈阳故宫": "沈阳",
            "天一阁": "宁波",
            "东湖": "武汉",
            "黄鹤楼": "武汉",
            "三坊七巷": "福州",
            "趵突泉": "济南",
            "大明湖": "济南",
        }
        
        # 省份名称（用于过滤）
        self.provinces = [
            "省", "自治区", "特别行政区", "黑龙江", "吉林", "辽宁", "河北", 
            "河南", "山东", "山西", "陕西", "甘肃", "青海", "四川", "云南", 
            "贵州", "湖南", "湖北", "广东", "海南", "福建", "江西", "安徽", 
            "浙江", "江苏", "台湾", "新疆", "西藏", "宁夏", "内蒙古", "广西"
        ]
        
        # 编译正则表达式
        self._compile_patterns()
    
    def _compile_patterns(self):
        """编译常用的正则表达式"""
        # 匹配地址中的城市（支持中文）
        city_patterns = []
        for city in self.target_cities:
            city_patterns.append(re.escape(city))
        
        self.city_regex = re.compile(f"({'|'.join(city_patterns)})")
        
        # 匹配"XX市"格式
        self.city_suffix_regex = re.compile(r'([\u4e00-\u9fa5]+市)')
        
        # 匹配"XX省XX市"格式
        self.province_city_regex = re.compile(r'([\u4e00-\u9fa5]+省)([\u4e00-\u9fa5]+市)')
    
    def extract_city_from_address(self, address: str) -> Tuple[str, str]:
        """
        从地址中提取城市信息
        返回: (城市名称, 提取方法)
        """
        if not address or address == "未知":
            return "未知", "无地址"
        
        address = str(address).strip()
        
        # 方法1: 直接匹配目标城市
        match = self.city_regex.search(address)
        if match:
            city = match.group(1)
            return self._normalize_city(city), "直接匹配"
        
        # 方法2: 匹配"XX市"格式
        match = self.city_suffix_regex.search(address)
        if match:
            city_with_suffix = match.group(1)
            city = city_with_suffix.replace("市", "")
            if city in self.target_cities:
                return city, "XX市格式"
        
        # 方法3: 匹配"XX省XX市"格式
        match = self.province_city_regex.search(address)
        if match:
            province, city_with_suffix = match.groups()
            city = city_with_suffix.replace("市", "")
            if city in self.target_cities:
                return city, "省XX市格式"
        
        # 方法4: 从景点名称推断
        return "未知", "无法识别"
    
    def extract_city_from_sight_name(self, sight_name: str) -> Tuple[str, str]:
        """
        从景点名称提取城市
        返回: (城市名称, 提取方法)
        """
        if not sight_name:
            return "未知", "无名称"
        
        sight_name = str(sight_name).strip()
        
        # 方法1: 特殊景点映射
        for attraction, city in self.special_attraction_mapping.items():
            if attraction in sight_name:
                return city, "景点映射"
        
        # 方法2: 名称中包含城市名
        for city in self.target_cities:
            if city in sight_name:
                return city, "名称包含"
        
        # 方法3: 检查城市别名
        for alias, city in self.city_aliases.items():
            if alias in sight_name:
                return city, "别名匹配"
        
        return "未知", "无法识别"
    
    def extract_city(self, sight_data: Dict) -> Dict:
        """
        从景点数据中提取城市信息
        返回增强后的景点数据
        """
        result = sight_data.copy()
        
        address = sight_data.get('address', '') or sight_data.get('location', '')
        sight_name = sight_data.get('name', '')
        
        # 优先从地址提取
        city_from_address, method_address = self.extract_city_from_address(address)
        
        if city_from_address != "未知":
            result['city'] = city_from_address
            result['city_source'] = f"地址:{method_address}"
            return result
        
        # 地址无法识别，尝试从景点名称提取
        city_from_name, method_name = self.extract_city_from_sight_name(sight_name)
        
        if city_from_name != "未知":
            result['city'] = city_from_name
            result['city_source'] = f"名称:{method_name}"
            return result
        
        # 两种方法都无法识别
        result['city'] = "未知"
        result['city_source'] = "无法识别"
        return result
    
    def _normalize_city(self, city: str) -> str:
        """标准化城市名称"""
        if city in self.city_aliases:
            return self.city_aliases[city]
        return city
    
    def batch_extract_cities(self, sights_data: List[Dict]) -> List[Dict]:
        """批量提取城市信息"""
        self.logger.info(f"开始批量提取城市信息，共 {len(sights_data)} 个景点")
        
        results = []
        stats = defaultdict(int)
        
        for i, sight in enumerate(sights_data):
            if (i + 1) % 100 == 0:
                self.logger.info(f"处理进度: {i+1}/{len(sights_data)}")
            
            result = self.extract_city(sight)
            results.append(result)
            
            city = result.get('city', '未知')
            stats[city] += 1
        
        # 生成统计报告
        self._generate_stats_report(stats)
        
        return results
    
    def _generate_stats_report(self, stats: Dict):
        """生成统计报告"""
        total = sum(stats.values())
        known_cities = {k: v for k, v in stats.items() if k != "未知"}
        unknown_count = stats.get("未知", 0)
        
        self.logger.info("=" * 60)
        self.logger.info("📊 城市提取统计报告")
        self.logger.info("=" * 60)
        self.logger.info(f"总景点数: {total}")
        self.logger.info(f"成功识别: {total - unknown_count} ({((total - unknown_count)/total*100):.1f}%)")
        self.logger.info(f"未能识别: {unknown_count} ({unknown_count/total*100:.1f}%)")
        
        if known_cities:
            self.logger.info("\n📈 城市分布Top 20:")
            sorted_cities = sorted(known_cities.items(), key=lambda x: x[1], reverse=True)
            for city, count in sorted_cities[:20]:
                percentage = count / total * 100
                self.logger.info(f"  {city}: {count}个 ({percentage:.1f}%)")
        
        if unknown_count > 0:
            self.logger.info(f"\n⚠️  有 {unknown_count} 个景点无法识别城市")
        
        self.logger.info("=" * 60)
    
    def analyze_city_distribution(self, sights_data: List[Dict]) -> pd.DataFrame:
        """分析城市分布并返回DataFrame"""
        df = pd.DataFrame(sights_data)
        
        if 'city' not in df.columns:
            df = pd.DataFrame(self.batch_extract_cities(sights_data))
        
        # 城市分布统计
        city_stats = df['city'].value_counts().reset_index()
        city_stats.columns = ['city', 'count']
        city_stats['percentage'] = (city_stats['count'] / len(df) * 100).round(2)
        
        # 各城市评分统计
        if 'rating' in df.columns:
            rating_stats = df.groupby('city')['rating'].agg(['mean', 'count', 'std']).reset_index()
            rating_stats.columns = ['city', 'avg_rating', 'rating_count', 'rating_std']
            
            # 合并统计
            city_stats = pd.merge(city_stats, rating_stats, on='city', how='left')
        
        return city_stats

class DataCleaner:
    """数据清洗器 - 整合数据清洗流程"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.city_extractor = CityExtractor()
    
    def clean_sight_data(self, sights_data: List[Dict]) -> List[Dict]:
        """
        清洗景点数据
        包括：城市提取、数据验证、去重等
        """
        self.logger.info("开始清洗景点数据...")
        
        # 1. 转换数据格式（如果是对象则转为字典）
        cleaned_data = []
        for sight in sights_data:
            if hasattr(sight, 'to_dict'):
                item = sight.to_dict()
            elif hasattr(sight, '__dict__'):
                item = vars(sight)
            else:
                item = dict(sight)
            cleaned_data.append(item)
        
        self.logger.info(f"原始数据: {len(cleaned_data)} 条")
        
        # 2. 提取城市信息
        cleaned_data = self.city_extractor.batch_extract_cities(cleaned_data)
        
        # 3. 基本数据验证
        cleaned_data = self._validate_data(cleaned_data)
        
        # 4. 去重（基于名称和地址）
        cleaned_data = self._deduplicate(cleaned_data)
        
        self.logger.info(f"清洗后数据: {len(cleaned_data)} 条")
        
        return cleaned_data
    
    def _validate_data(self, data: List[Dict]) -> List[Dict]:
        """数据验证"""
        valid_data = []
        
        for item in data:
            # 必须有名称
            if not item.get('name') or item.get('name') == '未知':
                continue
            
            # 必须有评分或地址或城市（至少一个）
            has_rating = item.get('rating') and float(item.get('rating', 0)) > 0
            has_address = bool(item.get('address'))
            has_city = item.get('city') != '未知'
            
            if has_rating or has_address or has_city:
                valid_data.append(item)
        
        removed = len(data) - len(valid_data)
        if removed > 0:
            self.logger.warning(f"移除了 {removed} 条无效数据")
        
        return valid_data
    
    def _deduplicate(self, data: List[Dict]) -> List[Dict]:
        """去重（基于名称和城市）"""
        seen = set()
        unique_data = []
        
        for item in data:
            name = item.get('name', '').strip()
            city = item.get('city', '').strip()
            
            if not name or not city:
                unique_data.append(item)
                continue
            
            key = f"{name}|{city}"
            if key not in seen:
                seen.add(key)
                unique_data.append(item)
        
        removed = len(data) - len(unique_data)
        if removed > 0:
            self.logger.info(f"移除了 {removed} 条重复数据")
        
        return unique_data
    
    def save_cleaned_data(self, data: List[Dict], output_path: str = None):
        """保存清洗后的数据"""
        import os
        from datetime import datetime
        
        if output_path is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_path = os.path.join('data', f'cleaned_sights_{timestamp}.json')
        
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        
        self.logger.info(f"清洗后的数据已保存到: {output_path}")
        
        # 同时保存为CSV
        csv_path = output_path.replace('.json', '.csv')
        df = pd.DataFrame(data)
        df.to_csv(csv_path, index=False, encoding='utf-8-sig')
        self.logger.info(f"CSV格式数据已保存到: {csv_path}")
        
        return output_path, csv_path

# 单例实例
city_extractor = CityExtractor()
data_cleaner = DataCleaner()
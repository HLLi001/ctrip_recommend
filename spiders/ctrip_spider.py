# ctrip_spider.py - 增强完整版（修复正则表达式错误）
import re
import json
import time
import os
from datetime import datetime, timedelta
from bs4 import BeautifulSoup
from .base_spider import BaseSpider
from .models import SightInfo
from config import config

class CtripSpider(BaseSpider):
    """携程旅行景点数据爬虫 - 增强完整版"""
    
    def __init__(self):
        super().__init__()
        self.base_url = "https://you.ctrip.com"
        
        # 30个热门城市（从第二个版本继承）
        self.sight_list_urls = [
            # 一线城市（4个）
            "https://you.ctrip.com/sight/beijing1/s0-p1.html",        # 北京
            "https://you.ctrip.com/sight/shanghai2/s0-p1.html",       # 上海
            "https://you.ctrip.com/sight/guangzhou152/s0-p1.html",    # 广州
            "https://you.ctrip.com/sight/shenzhen26/s0-p1.html",      # 深圳
            
            # 新一线城市（11个）
            "https://you.ctrip.com/sight/chengdu104/s0-p1.html",      # 成都
            "https://you.ctrip.com/sight/hangzhou14/s0-p1.html",      # 杭州
            "https://you.ctrip.com/sight/chongqing158/s0-p1.html",    # 重庆
            "https://you.ctrip.com/sight/wuhan145/s0-p1.html",        # 武汉
            "https://you.ctrip.com/sight/xian7/s0-p1.html",           # 西安
            "https://you.ctrip.com/sight/suzhou11/s0-p1.html",        # 苏州
            "https://you.ctrip.com/sight/tianjin154/s0-p1.html",      # 天津
            "https://you.ctrip.com/sight/nanjing9/s0-p1.html",        # 南京
            "https://you.ctrip.com/sight/zhengzhou222/s0-p1.html",    # 郑州
            "https://you.ctrip.com/sight/changsha148/s0-p1.html",     # 长沙
            "https://you.ctrip.com/sight/dongguan223/s0-p1.html",     # 东莞
            
            # 热门旅游城市（15个）
            "https://you.ctrip.com/sight/xiamen21/s0-p1.html",        # 厦门
            "https://you.ctrip.com/sight/kunming29/s0-p1.html",       # 昆明
            "https://you.ctrip.com/sight/sanya61/s0-p1.html",         # 三亚
            "https://you.ctrip.com/sight/qingdao5/s0-p1.html",        # 青岛
            "https://you.ctrip.com/sight/dalian4/s0-p1.html",         # 大连
            "https://you.ctrip.com/sight/shenyang155/s0-p1.html",     # 沈阳
            "https://you.ctrip.com/sight/ningbo83/s0-p1.html",        # 宁波
            "https://you.ctrip.com/sight/wuxi10/s0-p1.html",          # 无锡
            "https://you.ctrip.com/sight/fuzhou164/s0-p1.html",       # 福州
            "https://you.ctrip.com/sight/hefei196/s0-p1.html",        # 合肥
            "https://you.ctrip.com/sight/haerbin151/s0-p1.html",      # 哈尔滨
            "https://you.ctrip.com/sight/jinan128/s0-p1.html",        # 济南
            "https://you.ctrip.com/sight/taiyuan176/s0-p1.html",      # 太原
            "https://you.ctrip.com/sight/changchun200/s0-p1.html",    # 长春
            "https://you.ctrip.com/sight/nanchang175/s0-p1.html",     # 南昌
        ]
        
        # 配置项
        self.enable_review_debug = config.ENABLE_REVIEW_DEBUG
        self.enhanced_review_parsing = config.ENHANCED_REVIEW_PARSING
        self.save_html_debug = config.SAVE_HTML_DEBUG
        
        # 城市映射（从第二个版本继承）
        self.city_map = {
            # 一线城市
            'beijing1': '北京',
            'shanghai2': '上海',
            'guangzhou152': '广州',
            'shenzhen26': '深圳',
            
            # 新一线城市
            'chengdu104': '成都',
            'hangzhou14': '杭州',
            'chongqing158': '重庆',
            'wuhan145': '武汉',
            'xian7': '西安',
            'suzhou11': '苏州',
            'tianjin154': '天津',
            'nanjing9': '南京',
            'zhengzhou222': '郑州',
            'changsha148': '长沙',
            'dongguan223': '东莞',
            
            # 热门旅游城市
            'xiamen21': '厦门',
            'kunming29': '昆明',
            'sanya61': '三亚',
            'qingdao5': '青岛',
            'dalian4': '大连',
            'shenyang155': '沈阳',
            'ningbo83': '宁波',
            'wuxi10': '无锡',
            'fuzhou164': '福州',
            'hefei196': '合肥',
            'haerbin151': '哈尔滨',
            'jinan128': '济南',
            'taiyuan176': '太原',
            'changchun200': '长春',
            'nanchang175': '南昌',
        }
    
    def normalize_url(self, url):
        """标准化URL（从第一个版本继承，优化后）"""
        if not url:
            return ''
        
        url = str(url).strip()
        
        if url.startswith('http'):
            url = url.replace('http://', 'https://')
            url = url.replace('gs.ctrip.com/html5/you', 'you.ctrip.com')
            return url
        elif url.startswith('//'):
            return 'https:' + url
        elif url.startswith('/'):
            return 'https://you.ctrip.com' + url
        else:
            return url
    
    def is_valid_sight_url(self, url):
        """检查URL是否为有效的景点详情页（修复正则表达式错误）"""
        if not url:
            return False
        
        url = str(url).lower()
        
        # 检查无效模式（修复正则表达式）
        invalid_patterns = [
            r'/s0-p',
            r'/sight/.*/s0-p', 
            r'javascript',
            r'/allvision',
            r'/food',
            r'/shopping',
            r'/activity',
            r'/sight/.*/0\.html',
            r'gs\.ctrip\.com',
            r'html5/you',
            r'\?pofid=',
            r'/concert/',
            r'/performance/',
            r'/show/',
            r'/ticket/',
            r'/hotel/',
            r'/restaurant/',
            r'/mall/',
            r'/shop/'
        ]
        
        # 检查无效模式
        for pattern in invalid_patterns:
            try:
                if re.search(pattern, url, re.IGNORECASE):
                    return False
            except re.error as e:
                self.logger.debug(f"正则表达式错误（跳过）: pattern='{pattern}', error={e}")
                # 使用字符串检查作为备用
                if pattern.replace(r'\.', '.').replace(r'\?', '?') in url:
                    return False
                continue
        
        # 检查有效域名
        valid_domains = ['you.ctrip.com', 'www.ctrip.com']
        domain_valid = False
        for domain in valid_domains:
            if domain in url:
                domain_valid = True
                break
        
        if not domain_valid:
            return False
        
        # 更严格的URL验证
        try:
            # 模式1：标准景点URL格式
            sight_pattern = r'/sight/[a-z0-9]+/\d+\.html'
            if re.search(sight_pattern, url):
                return True
            
            # 模式2：备用格式
            sight_pattern2 = r'/sight/[^/]+/\d+\.html'
            return re.search(sight_pattern2, url) is not None
            
        except re.error as e:
            self.logger.warning(f"URL验证正则表达式错误: error={e}, url={url}")
            # 备用验证方法
            return '/sight/' in url and '.html' in url and bool(re.search(r'/\d+\.html$', url))
    
    def get_sight_list(self, max_pages=3):
        """获取景点列表页（从第一个版本继承，添加日志优化）"""
        sight_links = []
        
        for base_url in self.sight_list_urls:
            city_name = self.parse_city_from_url(base_url)
            self.logger.info(f"开始爬取城市: {city_name} - {base_url}")
            
            for page in range(1, max_pages + 1):
                url = base_url.replace('p1', f'p{page}')
                
                html = self.get_page(url)
                if html:
                    links = self.parse_sight_list(html)
                    sight_links.extend(links)
                    self.logger.info(f"{city_name} 第{page}页获取到{len(links)}个景点链接")
                    
                    # 保存HTML用于调试
                    if self.save_html_debug:
                        self.save_html_for_debug(html, f"sight_list_{city_name}_page{page}")
                else:
                    self.logger.warning(f"{city_name} 第{page}页获取失败")
                
                self.random_delay(1, 2)
        
        # 去重并返回
        unique_links = list(set(sight_links))
        self.logger.info(f"总共获取到 {len(unique_links)} 个唯一景点链接")
        return unique_links
    
    def parse_sight_list(self, html):
        """解析景点列表页（修复正则表达式错误）"""
        soup = BeautifulSoup(html, 'lxml')
        sight_links = []
        
        # 方法1：查找所有包含景点链接的元素（修复正则表达式）
        try:
            link_elements = soup.find_all('a', href=re.compile(r'/sight/.*\.html'))
        except re.error as e:
            self.logger.warning(f"正则表达式编译错误: {e}")
            # 使用lambda函数作为备用
            link_elements = soup.find_all('a', href=lambda x: x and '/sight/' in str(x) and '.html' in str(x))
        
        for link in link_elements:
            href = link.get('href')
            if href:
                full_url = self.normalize_url(href)
                
                if self.is_valid_sight_url(full_url):
                    if full_url not in sight_links:
                        sight_links.append(full_url)
                        self.logger.debug(f"找到景点链接: {full_url}")
        
        # 方法2：备用方法，查找所有链接
        if len(sight_links) < 5:
            self.logger.info("使用备用方法查找景点链接")
            all_links = soup.find_all('a', href=True)
            for link in all_links:
                href = link.get('href')
                if href and '/sight/' in href and '.html' in href:
                    full_url = self.normalize_url(href)
                    if self.is_valid_sight_url(full_url) and full_url not in sight_links:
                        sight_links.append(full_url)
        
        self.logger.info(f"从当前页面解析到 {len(sight_links)} 个有效景点链接")
        return sight_links
    
    def get_sight_detail(self, url):
        """获取景点详细信息（添加重试机制）"""
        html = None
        max_retries = 3
        
        for attempt in range(max_retries):
            html = self.get_page(url)
            if html:
                break
            else:
                self.logger.warning(f"获取景点详情失败，第{attempt+1}次重试: {url}")
                time.sleep(2)
        
        if not html:
            self.logger.error(f"获取景点详情失败: {url}")
            return None
            
        # 保存HTML用于调试
        if self.save_html_debug:
            sight_id = self.extract_sight_id_from_url(url)
            if sight_id:
                self.save_html_for_debug(html, f"sight_detail_{sight_id}")
            
        return self.parse_sight_detail(html, url)
    
    def save_html_for_debug(self, html, filename):
        """保存HTML用于调试"""
        try:
            debug_dir = os.path.join(config.BASE_DIR, 'debug_html')
            os.makedirs(debug_dir, exist_ok=True)
            
            filepath = os.path.join(debug_dir, f"{filename}.html")
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(html)
            
            self.logger.debug(f"已保存HTML到: {filepath}")
        except Exception as e:
            self.logger.warning(f"保存HTML失败: {e}")
    
    def parse_sight_detail(self, html, url):
        """解析景点详情页（结合两者优点）"""
        soup = BeautifulSoup(html, 'lxml')
        
        try:
            # 解析基本信息
            name = self.parse_sight_name(soup)
            if name == '未知' or '攻略' in name or '旅游' in name or '携程' in name:
                self.logger.warning(f"跳过无效景点名称: {name}")
                return None
            
            rating = self.parse_rating(soup)
            address = self.parse_address(soup)
            introduction = self.parse_introduction(soup)
            review_count = self.parse_review_count(soup)
            city = self.parse_city_from_url(url)
            
            # 验证数据
            if address == '未知' or not address:
                self.logger.warning(f"景点地址解析失败: {name}")
                address = "地址信息缺失"
            
            if not introduction:
                introduction = "暂无介绍"
            
            self.logger.info(f"成功解析景点: {name} - 城市: {city} - 评分: {rating} - 评论数: {review_count}")
            if len(address) > 30:
                self.logger.info(f"地址: {address[:30]}...")
            else:
                self.logger.info(f"地址: {address}")
            
            return SightInfo(
                name=name,
                rating=rating,
                address=address,
                introduction=introduction,
                review_count=review_count,
                url=url,
                city=city
            )
            
        except Exception as e:
            self.logger.error(f"解析景点详情失败: {str(e)}")
            import traceback
            self.logger.error(traceback.format_exc())
            return None
    
    def parse_sight_name(self, soup):
        """解析景点名称（优化选择器）"""
        name_selectors = [
            'h1[class*="detail"]',
            '.detailTitle',
            '.sight_detail_cntitle',
            'h1.title',
            '.titleView h1',
            '.poiDetailPage h1',
            '.baseInfoMain h1',
            'h1.poi-detail__title',
            '.detail_main_title'
        ]
        
        invalid_keywords = [
            '攻略', '旅游', '携程', '推荐', '大全', '打卡',
            '演唱会', '音乐会', '话剧', '戏剧', '演出', '展览',
            '美食', '餐厅', '酒店', '住宿', '购物', '商场',
            '指南', '地图', '交通', '门票', '预订','巡演','脱口秀'
        ]
        
        for selector in name_selectors:
            elem = soup.select_one(selector)
            if elem:
                name = elem.get_text().strip()
                if name and len(name) < 50:
                    # 检查是否包含无效关键词
                    if any(keyword in name for keyword in invalid_keywords):
                        continue
                    return name
        
        # 备用：查找所有h1标签
        h1_tags = soup.find_all('h1')
        for h1 in h1_tags:
            name = h1.get_text().strip()
            if name and len(name) < 50:
                if any(keyword in name for keyword in invalid_keywords):
                    continue
                return name
        
        return '未知'
    
    def parse_rating(self, soup):
        """解析评分（优化版本）"""
        rating_selectors = [
            '.score .textscore',
            '.avgScore',
            '.biz_summary .score',
            '.commentScore',
            '.comment_score',
            '.rankView .score',
            '.ratingScore',
            '.overall-score',
            '.rating span',
            '.rating-num'
        ]
        
        for selector in rating_selectors:
            elem = soup.select_one(selector)
            if elem:
                text = elem.get_text().strip()
                # 查找数字
                numbers = re.findall(r'\d+\.?\d*', text)
                if numbers:
                    try:
                        rating = float(numbers[0])
                        if 0 <= rating <= 5:  # 放宽范围
                            return rating
                    except ValueError:
                        continue
        
        # 备用：从属性中查找评分
        rating_attrs = soup.select('[data-score], [data-rating], [data-points]')
        for elem in rating_attrs:
            for attr in ['data-score', 'data-rating', 'data-points']:
                value = elem.get(attr)
                if value:
                    try:
                        rating = float(value)
                        if 0 <= rating <= 5:
                            return rating
                    except ValueError:
                        continue
        
        return 0.0
    
    def parse_address(self, soup):
        """解析地址 - 增强版本（结合两者优点）"""
        self.logger.debug("开始解析地址信息...")
        
        # 方法1：查找baseInfoItem中的地址（从第二个版本继承）
        base_info_items = soup.select('.baseInfoItem')
        for item in base_info_items:
            title_elem = item.select_one('.baseInfoTitle')
            if title_elem and '地址' in title_elem.get_text():
                text_elem = item.select_one('.baseInfoText')
                if text_elem:
                    address = text_elem.get_text(strip=True)
                    if self.is_valid_address(address):
                        cleaned = self.clean_address(address)
                        self.logger.debug(f"从baseInfoItem找到地址: {cleaned}")
                        return cleaned
        
        # 方法2：使用多个选择器查找（从第一个版本继承，优化）
        precise_selectors = [
            '.sight_detail_addr',
            '.sight-address .content',
            '.spot-address .text',
            '.detail-address',
            '.address .text',
            '.address-box',
            '.address-info',
            '.location-address',
            '.poi-address'
        ]
        
        for selector in precise_selectors:
            elem = soup.select_one(selector)
            if elem:
                address = elem.get_text(strip=True)
                if self.is_valid_address(address):
                    cleaned = self.clean_address(address)
                    self.logger.debug(f"从选择器 '{selector}' 找到地址: {cleaned}")
                    return cleaned
        
        # 方法3：从文本中搜索地址模式
        all_text = soup.get_text()
        address_patterns = [
            r'地址[:：]\s*([^\n\r<]+)',
            r'位置[:：]\s*([^\n\r<]+)',
            r'地点[:：]\s*([^\n\r<]+)',
            r'Address[:：]\s*([^\n\r<]+)',
            r'Location[:：]\s*([^\n\r<]+)'
        ]
        
        for pattern in address_patterns:
            try:
                matches = re.findall(pattern, all_text)
                for match in matches:
                    address = match.strip()
                    if self.is_valid_address(address):
                        cleaned = self.clean_address(address)
                        self.logger.debug(f"从正则匹配找到地址: {cleaned}")
                        return cleaned
            except re.error as e:
                self.logger.debug(f"地址正则表达式错误（跳过）: pattern='{pattern}', error={e}")
                continue
        
        # 方法4：查找包含地址关键词的div
        address_containers = soup.find_all(['div', 'p', 'span'], string=re.compile(r'地址|位置|地点'))
        for container in address_containers:
            # 查找相邻的文本元素
            parent = container.parent
            if parent:
                siblings = parent.find_all(['div', 'p', 'span'])
                for sibling in siblings:
                    if sibling != container:
                        text = sibling.get_text(strip=True)
                        if self.is_valid_address(text):
                            cleaned = self.clean_address(text)
                            self.logger.debug(f"从相邻元素找到地址: {cleaned}")
                            return cleaned
        
        self.logger.warning("未找到有效的地址信息")
        return '未知'
    
    def is_valid_address(self, address):
        """检查地址是否有效（增强版）"""
        if not address or len(address) < 5 or len(address) > 200:
            return False
        
        address = address.strip()
        
        # 必须包含地点特征
        location_indicators = [
            '省', '市', '县', '区', '镇', '乡', '村', '街道', '路', '道', '街',
            '巷', '胡同', '弄', '号', '幢', '栋', '单元', '室', '层', '楼',
            '景区', '公园', '广场', '中心', '大厦', '酒店', '宾馆', '学校',
            '医院', '商场', '市场', '车站', '机场', '码头'
        ]
        
        has_location_feature = any(indicator in address for indicator in location_indicators)
        if not has_location_feature:
            return False
        
        # 排除无效内容
        invalid_keywords = [
            '营业时间', '开放时间', '门票', '票价', '电话',
            '网址', '邮箱', '微信', '公众号', '二维码',
            '攻略', '旅游', '推荐', '预订', '预约',
            '服务', '设施', '交通', '公交', '地铁',
            '自驾', '停车', '导航', '地图', '点击查看'
        ]
        
        for keyword in invalid_keywords:
            if keyword in address:
                return False
        
        return True
    
    def clean_address(self, address):
        """清理地址文本（优化版）"""
        if not address:
            return ''
        
        # 移除多余的空白字符
        address = re.sub(r'\s+', ' ', address).strip()
        
        # 移除前缀
        try:
            address = re.sub(r'^[地址位置地点AddressLocation][:：]\s*', '', address, flags=re.IGNORECASE)
        except re.error:
            # 如果正则失败，使用字符串替换
            prefixes = ['地址:', '地址：', '位置:', '位置：', '地点:', '地点：', 
                       'Address:', 'Address：', 'Location:', 'Location：']
            for prefix in prefixes:
                if address.startswith(prefix):
                    address = address[len(prefix):].strip()
        
        # 移除常见的无用后缀
        try:
            address = re.sub(r'[\s，,。；;]*(电话.*|营业时间.*|开放时间.*|门票.*|点击查看.*)$', '', address)
        except re.error:
            # 简单的字符串处理
            suffixes = ['电话', '营业时间', '开放时间', '门票', '点击查看']
            for suffix in suffixes:
                idx = address.find(suffix)
                if idx > 0:
                    address = address[:idx].strip()
        
        # 移除HTML实体
        address = re.sub(r'&[a-z]+;', ' ', address)
        
        # 截断过长的地址
        if len(address) > 100:
            address = address[:100] + '...'
        
        return address
    
    def parse_introduction(self, soup):
        """解析景点介绍（优化选择器）"""
        intro_selectors = [
            '.summary',
            '.introduction',
            '.sight_detail_intro',
            '.mod_intro .text_style',
            '.detailModule .text',
            '.description',
            '.overview',
            '.poi-intro',
            '.attraction-description'
        ]
        
        for selector in intro_selectors:
            elem = soup.select_one(selector)
            if elem:
                intro = elem.get_text(strip=True)
                if intro and len(intro) > 10:
                    # 清理介绍文本
                    intro = re.sub(r'\s+', ' ', intro)
                    return intro[:500]  # 增加长度限制
        
        return ''
    
    def parse_review_count(self, soup):
        """解析评论数（增强版）"""
        review_selectors = [
            '.reviewCount',
            '.commentCount',
            '.review-count',
            '.comment-count',
            '.reviewCountNum',
            '.commentNum',
            '[class*="review"] .count',
            '[class*="comment"] .count',
            '.rating-review-count',
            '.review-num'
        ]
        
        for selector in review_selectors:
            elem = soup.select_one(selector)
            if elem:
                text = elem.get_text()
                # 提取数字
                numbers = re.findall(r'\d+', text.replace(',', ''))
                if numbers:
                    try:
                        count = int(numbers[0])
                        if count >= 0:
                            return count
                    except ValueError:
                        continue
        
        return 0
    
    def parse_city_from_url(self, url):
        """从URL解析城市信息（使用城市映射）"""
        if not url:
            return ''
        
        for city_key, city_name in self.city_map.items():
            if city_key in url:
                return city_name
        
        # 备用：尝试从URL模式解析
        try:
            match = re.search(r'/sight/([a-zA-Z]+)\d*/', url)
            if match:
                city_key = match.group(1)
                # 尝试匹配已知城市
                for known_city in self.city_map.keys():
                    if known_city.startswith(city_key):
                        return self.city_map[known_city]
        except re.error:
            pass
        
        return ''
    
    def get_sight_reviews(self, sight_url, max_reviews=100):
        """获取景点评论数据 - 增强稳定版（结合两者优点）"""
        self.logger.info(f"开始获取景点评论: {sight_url}，目标数量: {max_reviews}")
        
        all_reviews = []
        page = 1
        
        # 获取评论页URL（使用稳定方法）
        base_review_url = self.get_review_base_url(sight_url)
        if not base_review_url:
            self.logger.warning(f"无法获取评论页URL: {sight_url}")
            return all_reviews
        
        self.logger.info(f"使用评论页URL: {base_review_url}")
        
        while len(all_reviews) < max_reviews:
            try:
                # 构建当前页URL
                current_url = self.build_review_page_url(base_review_url, page)
                
                self.logger.info(f"获取第{page}页评论: {current_url}")
                
                # 获取页面（添加重试）
                html = None
                for attempt in range(2):
                    html = self.get_page(current_url)
                    if html:
                        break
                    time.sleep(1)
                
                if not html:
                    self.logger.warning(f"第{page}页获取失败")
                    break
                
                # 保存HTML用于调试
                if self.save_html_debug:
                    self.save_html_for_debug(html, f"review_page_{page}")
                
                # 解析当前页评论
                page_reviews = self.parse_reviews_page(html, sight_url)
                
                if not page_reviews:
                    self.logger.info(f"第{page}页没有解析到评论")
                    
                    # 检查是否是最后一页
                    if page == 1:
                        # 第一页就没有评论，可能是没有评论或者页面结构不同
                        self.logger.warning("第一页就没有评论，可能该景点没有评论或页面结构不同")
                    break
                
                self.logger.info(f"第{page}页成功解析到 {len(page_reviews)} 条评论")
                
                # 添加到总列表
                for review in page_reviews:
                    if len(all_reviews) >= max_reviews:
                        break
                    
                    review['page'] = page
                    review['sight_url'] = sight_url
                    all_reviews.append(review)
                
                # 检查是否还有更多页面
                if not self.has_more_pages(html):
                    self.logger.info(f"第{page}页是最后一页")
                    break
                
                # 如果达到目标数量
                if len(all_reviews) >= max_reviews:
                    self.logger.info(f"已达到目标评论数: {max_reviews}")
                    break
                
                # 翻页前延时
                page += 1
                self.random_delay(2, 4)  # 增加延时防止被封
                
            except Exception as e:
                self.logger.error(f"获取第{page}页评论失败: {e}")
                import traceback
                self.logger.error(traceback.format_exc())
                break
        
        self.logger.info(f"评论获取完成，共获取 {len(all_reviews)} 条评论")
        return all_reviews
    
    def get_review_base_url(self, sight_url):
        """获取评论页基础URL（稳定方法）"""
        # 尝试多种模式
        patterns = []
        
        # 提取景点ID
        sight_id = self.extract_sight_id_from_url(sight_url)
        if sight_id:
            # 尝试从URL提取城市ID
            try:
                city_match = re.search(r'/sight/([^/]+)/', sight_url)
                if city_match:
                    city_id = city_match.group(1)
                    patterns.append(f"https://you.ctrip.com/sight/{city_id}/{sight_id}/review.html")
            except re.error:
                pass
        
        # 通用模式
        patterns.extend([
            sight_url.replace('.html', '/review.html'),
            sight_url.replace('.html', '/comment.html'),
            f"{sight_url}#reviews",
            f"{sight_url}#comments",
        ])
        
        # 测试每个模式
        for pattern in patterns:
            self.logger.debug(f"测试评论页模式: {pattern}")
            html = self.get_page(pattern)
            if html and self.contains_reviews(html):
                return pattern
            time.sleep(0.5)
        
        # 如果没有找到，使用详情页
        return sight_url
    
    def contains_reviews(self, html):
        """检查页面是否包含评论"""
        soup = BeautifulSoup(html, 'lxml')
        
        # 检查评论相关的关键词
        review_keywords = ['评论', '点评', 'review', 'comment', '评价']
        text = soup.get_text()
        
        for keyword in review_keywords:
            if keyword in text:
                return True
        
        # 检查评论元素
        review_elements = soup.select('.commentItem, .reviewItem, .comment-item, .review-item')
        return len(review_elements) > 0
    
    def build_review_page_url(self, base_url, page):
        """构建评论分页URL（增强版）"""
        if page == 1:
            return base_url
        
        # 携程分页常见格式
        if '/review.html' in base_url:
            return base_url.replace('/review.html', f'/review-p{page}.html')
        elif '/comment.html' in base_url:
            return base_url.replace('/comment.html', f'/comment-p{page}.html')
        elif '/review-p' in base_url:
            try:
                return re.sub(r'/review-p\d+\.html', f'/review-p{page}.html', base_url)
            except re.error:
                return f"{base_url.rsplit('-', 1)[0]}-p{page}.html"
        elif '/comment-p' in base_url:
            try:
                return re.sub(r'/comment-p\d+\.html', f'/comment-p{page}.html', base_url)
            except re.error:
                return f"{base_url.rsplit('-', 1)[0]}-p{page}.html"
        elif '?' in base_url:
            if 'page=' in base_url:
                try:
                    return re.sub(r'page=\d+', f'page={page}', base_url)
                except re.error:
                    return f"{base_url.split('?')[0]}?page={page}"
            else:
                return f"{base_url}&page={page}"
        else:
            return f"{base_url}?page={page}"
    
    def has_more_pages(self, html):
        """检查是否有更多页面（增强检查）"""
        soup = BeautifulSoup(html, 'lxml')
        
        # 检查是否有下一页按钮
        next_selectors = [
            '.next:not(.disabled)',
            '.next-page:not(.disabled)',
            '.page-next:not(.disabled)',
            'a.next:not(.disabled)',
            'a:contains("下一页")',
            'a:contains("Next")',
            '[class*="next"]:not([class*="disabled"])'
        ]
        
        for selector in next_selectors:
            elements = soup.select(selector)
            if elements:
                return True
        
        # 检查页码
        page_links = soup.select('.pagination a, .page a, [class*="page"] a')
        current_page = 1
        
        for link in page_links:
            text = link.get_text(strip=True)
            if text.isdigit():
                page_num = int(text)
                if page_num > current_page:
                    current_page = page_num
                    return True
        
        return False
    
    def parse_reviews_page(self, html, sight_url):
        """解析评论页面（稳定版）"""
        soup = BeautifulSoup(html, 'lxml')
        reviews = []
        
        # 方法1：使用标准选择器
        review_elements = self.find_review_elements(soup)
        
        if review_elements:
            self.logger.info(f"找到 {len(review_elements)} 个评论元素")
            
            for elem in review_elements:
                review = self.parse_single_review_element(elem)
                if review:
                    reviews.append(review)
            
            if reviews:
                return reviews
        
        # 方法2：备用解析方法
        self.logger.info("使用备用评论解析方法")
        return self.parse_reviews_backup(html, 50)
    
    def find_review_elements(self, soup):
        """查找评论元素（增强选择器）"""
        review_selectors = [
            '.commentItem',
            '.comment-item',
            '.reviewItem',
            '.review-item',
            '.commentList li',
            '.reviewList li',
            '.comment-list li',
            '.review-list li',
            '.comment_block',
            '.review_block',
            '.comment-container',
            '.review-container',
            '.comment-box',
            '.review-box'
        ]
        
        for selector in review_selectors:
            elements = soup.select(selector)
            if elements:
                return elements
        
        return []
    
    def parse_single_review_element(self, elem):
        """解析单个评论元素（增强容错）"""
        try:
            review = {}
            
            # 用户名
            review['user_name'] = self.extract_username(elem)
            
            # 评分
            review['rating'] = self.extract_rating(elem)
            
            # 内容（必需字段）
            review['content'] = self.extract_content(elem)
            if not review['content'] or len(review['content']) < 10:
                return None
            
            # 时间
            review['review_time'] = self.extract_time(elem)
            
            # 有用数（可选）
            review['useful_count'] = self.extract_useful_count(elem)
            
            # 其他信息
            review['user_level'] = self.extract_user_level(elem)
            review['travel_type'] = self.extract_travel_type(elem)
            
            # 设置默认值
            if not review['user_name']:
                review['user_name'] = '匿名用户'
            
            if not review['review_time']:
                review['review_time'] = datetime.now().strftime('%Y-%m-%d')
            
            return review
            
        except Exception as e:
            self.logger.debug(f"解析评论元素失败: {e}")
            return None
    
    def extract_username(self, elem):
        """提取用户名（增强版）"""
        username_selectors = [
            '.userName',
            '.user-name',
            '.name',
            '.username',
            '.user',
            '.author',
            '.nickname',
            '.userInfo .name',
            '.user-name-text',
            '.user-info .name'
        ]
        
        for selector in username_selectors:
            user_elem = elem.select_one(selector)
            if user_elem:
                username = user_elem.get_text(strip=True)
                if username and 2 <= len(username) <= 30:
                    return username
        
        # 从图片alt属性提取
        img_elem = elem.select_one('img[alt]')
        if img_elem:
            alt_text = img_elem.get('alt', '').strip()
            if alt_text and len(alt_text) < 30 and 'http' not in alt_text:
                return alt_text
        
        return '匿名用户'
    
    def extract_rating(self, elem):
        """提取评分（增强版）"""
        # 方法1：从评分元素提取
        rating_selectors = [
            '.averageScore',
            '.score',
            '.rating',
            '.star-score',
            '.comment-score',
            '.review-score',
            '.rating-stars',
            '.star-rating'
        ]
        
        for selector in rating_selectors:
            rating_elem = elem.select_one(selector)
            if rating_elem:
                # 尝试从文本提取
                rating_text = rating_elem.get_text(strip=True)
                if not rating_text:
                    # 尝试从属性提取
                    rating_text = rating_elem.get('title') or rating_elem.get('data-score') or rating_elem.get('data-rating') or ''
                
                numbers = re.findall(r'\d+\.?\d*', rating_text)
                if numbers:
                    try:
                        rating = float(numbers[0])
                        if 0 <= rating <= 5:
                            return rating
                    except ValueError:
                        continue
        
        # 方法2：从文本中查找
        elem_text = elem.get_text()
        rating_patterns = [
            r'([0-5]\.?\d*)\s*分',
            r'评分[：:]\s*([0-5]\.?\d*)',
            r'([0-5])星',
            r'(\d+)\s*颗星',
            r'rating:\s*(\d+\.?\d*)'
        ]
        
        for pattern in rating_patterns:
            try:
                matches = re.findall(pattern, elem_text, re.IGNORECASE)
                if matches:
                    try:
                        rating = float(matches[0])
                        if 0 <= rating <= 5:
                            return rating
                    except (ValueError, IndexError):
                        continue
            except re.error:
                continue
        
        return 0.0
    
    def extract_content(self, elem):
        """提取评论内容（增强版）"""
        content_selectors = [
            '.commentDetail',
            '.comment-detail',
            '.content',
            '.review-text',
            '.text',
            '.comment-content',
            '.review-content',
            '.detail',
            '.desc',
            '.comment',
            '.review',
            '.comment-text',
            '.review-body'
        ]
        
        for selector in content_selectors:
            content_elem = elem.select_one(selector)
            if content_elem:
                content = content_elem.get_text(strip=True)
                if content and len(content) > 10:
                    # 清理内容
                    content = re.sub(r'\s+', ' ', content)
                    content = re.sub(r'[\u200b\u200c\u200d\ufeff]', '', content)  # 移除零宽字符
                    return content[:1000]  # 增加长度限制
        
        # 备用：提取整个元素的文本
        all_text = elem.get_text(strip=True)
        if len(all_text) > 50:
            # 尝试移除用户名、时间等非内容部分
            lines = all_text.split('\n')
            content_lines = []
            for line in lines:
                line = line.strip()
                if len(line) > 10 and not re.match(r'^(发布于|发表于|时间|评分|有用)', line):
                    content_lines.append(line)
            
            if content_lines:
                content = ' '.join(content_lines)
                return content[:1000]
        
        return ''
    
    def extract_time(self, elem):
        """提取评论时间（增强版）"""
        time_selectors = [
            '.time',
            '.date',
            '.review-time',
            '.comment-time',
            '.post-time',
            '.publish-time',
            '.time-info',
            '.date-info'
        ]
        
        for selector in time_selectors:
            time_elem = elem.select_one(selector)
            if time_elem:
                time_text = time_elem.get_text(strip=True)
                if time_text:
                    return self.normalize_time(time_text)
        
        # 从文本中查找时间
        elem_text = elem.get_text()
        time_patterns = [
            r'发表于\s*([^\s]+)',
            r'发布于\s*([^\s]+)',
            r'时间[：:]\s*([^\s]+)',
            r'(\d{4}[-/年]\d{1,2}[-/月]\d{1,2}[日]?)',
            r'(\d+天前)',
            r'(\d+个月前)',
            r'(\d+年前)'
        ]
        
        for pattern in time_patterns:
            try:
                matches = re.findall(pattern, elem_text)
                if matches:
                    return self.normalize_time(matches[0])
            except re.error:
                continue
        
        return datetime.now().strftime('%Y-%m-%d')
    
    def extract_useful_count(self, elem):
        """提取有用数"""
        useful_selectors = [
            '.useful',
            '.like',
            '.helpful',
            '.useful-count',
            '.like-count',
            '.helpful-count'
        ]
        
        for selector in useful_selectors:
            useful_elem = elem.select_one(selector)
            if useful_elem:
                text = useful_elem.get_text(strip=True)
                numbers = re.findall(r'\d+', text)
                if numbers:
                    try:
                        return int(numbers[0])
                    except ValueError:
                        continue
        
        return 0
    
    def extract_user_level(self, elem):
        """提取用户等级（可选）"""
        level_selectors = ['.user-level', '.level', '.user-rank']
        for selector in level_selectors:
            level_elem = elem.select_one(selector)
            if level_elem:
                return level_elem.get_text(strip=True)
        return ''
    
    def extract_travel_type(self, elem):
        """提取旅游类型（可选）"""
        type_keywords = ['独自旅行', '情侣出游', '家庭亲子', '朋友同行', '商务出差']
        elem_text = elem.get_text()
        for keyword in type_keywords:
            if keyword in elem_text:
                return keyword
        return ''
    
    def normalize_time(self, time_text):
        """标准化时间格式（增强版）"""
        if not time_text:
            return datetime.now().strftime('%Y-%m-%d')
        
        time_text = str(time_text).strip()
        
        # 处理相对时间
        if '天前' in time_text:
            try:
                days = int(re.findall(r'\d+', time_text)[0])
                return (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d')
            except:
                pass
        elif '个月前' in time_text or '月前' in time_text:
            try:
                months = int(re.findall(r'\d+', time_text)[0])
                return (datetime.now() - timedelta(days=months*30)).strftime('%Y-%m-%d')
            except:
                pass
        elif '年前' in time_text:
            try:
                years = int(re.findall(r'\d+', time_text)[0])
                return (datetime.now() - timedelta(days=years*365)).strftime('%Y-%m-%d')
            except:
                pass
        
        # 处理标准日期格式
        date_patterns = [
            r'(\d{4})[-/年](\d{1,2})[-/月](\d{1,2})日?',
            r'(\d{1,2})[-/月](\d{1,2})[-/日](\d{4})'
        ]
        
        for pattern in date_patterns:
            try:
                match = re.search(pattern, time_text)
                if match:
                    groups = match.groups()
                    if len(groups) == 3:
                        if len(groups[0]) == 4:  # yyyy-mm-dd
                            year, month, day = groups[0], groups[1], groups[2]
                        else:  # mm-dd-yyyy
                            month, day, year = groups[0], groups[1], groups[2]
                        
                        month = month.zfill(2)
                        day = day.zfill(2)
                        return f"{year}-{month}-{day}"
            except re.error:
                continue
        
        # 如果无法解析，返回原文本或当前日期
        if re.match(r'\d{4}-\d{2}-\d{2}', time_text):
            return time_text
        
        return datetime.now().strftime('%Y-%m-%d')
    
    def parse_reviews_backup(self, html, max_reviews):
        """备用评论解析方法（增强版）"""
        soup = BeautifulSoup(html, 'lxml')
        reviews = []
        
        # 查找所有可能包含评论的容器
        possible_containers = []
        try:
            possible_containers = soup.find_all(['div', 'li', 'article'], class_=re.compile(r'comment|review|评价|点评', re.I))
        except re.error:
            # 如果正则失败，使用简单搜索
            for tag in ['div', 'li', 'article']:
                elements = soup.find_all(tag)
                for elem in elements:
                    class_attr = elem.get('class', [])
                    if class_attr:
                        class_str = ' '.join(class_attr).lower()
                        if any(keyword in class_str for keyword in ['comment', 'review', '评价', '点评']):
                            possible_containers.append(elem)
        
        for container in possible_containers:
            if len(reviews) >= max_reviews:
                break
            
            # 检查容器是否包含足够的文本
            text = container.get_text(strip=True)
            if len(text) < 30 or len(text) > 2000:
                continue
            
            # 检查是否包含评分或用户名
            if not (re.search(r'[0-5][\.\d]*分', text) or re.search(r'用户|会员|游客', text)):
                continue
            
            # 尝试解析
            review = self.parse_single_review_element(container)
            if review:
                reviews.append(review)
        
        return reviews
    
    def extract_sight_id_from_url(self, url):
        """从URL中提取景点ID"""
        try:
            match = re.search(r'/sight/[^/]+/(\d+)', url)
            if match:
                return match.group(1)
        except re.error:
            pass
        return None
    
    def crawl_all_sights(self, max_sights=None):
        """爬取所有景点信息（增强版）"""
        if max_sights is None:
            max_sights = config.MAX_SIGHTS
        
        self.logger.info(f"开始爬取景点列表，最多爬取 {max_sights} 个景点...")
        
        # 获取景点链接
        sight_links = self.get_sight_list()
        self.logger.info(f"共获取到 {len(sight_links)} 个景点链接")
        
        # 如果链接太多，进行采样
        if len(sight_links) > max_sights * 2:
            self.logger.info(f"链接过多({len(sight_links)})，进行采样")
            import random
            sight_links = random.sample(sight_links, min(max_sights * 2, len(sight_links)))
        
        sights_data = []
        count = 0
        
        for link in sight_links:
            if count >= max_sights:
                self.logger.info(f"已达到最大爬取数量 {max_sights}，停止爬取")
                break
            
            try:
                self.logger.info(f"爬取第 {count+1}/{max_sights} 个景点: {link}")
                
                sight_info = self.get_sight_detail(link)
                if sight_info and sight_info.name != '未知':
                    sights_data.append(sight_info)
                    count += 1
                    self.logger.info(f"成功爬取: {sight_info.name} (城市: {sight_info.city})")
                else:
                    self.logger.warning(f"跳过无效景点: {link}")
                
                # 随机延时
                self.random_delay(1.5, 3)
                
            except Exception as e:
                self.logger.error(f"爬取景点失败 {link}: {e}")
                continue
        
        self.logger.info(f"景点爬取完成，共爬取 {len(sight_links)} 个有效景点")
        return sights_data
    
    def test_address_extraction(self, test_urls):
        """测试地址提取功能"""
        for url in test_urls:
            self.logger.info(f"\n{'='*60}")
            self.logger.info(f"测试URL: {url}")
            
            html = self.get_page(url)
            if not html:
                self.logger.warning("页面获取失败")
                continue
            
            soup = BeautifulSoup(html, 'lxml')
            
            # 查找所有baseInfoItem
            items = soup.select('.baseInfoItem')
            self.logger.info(f"找到 {len(items)} 个baseInfoItem")
            
            for i, item in enumerate(items[:5]):
                title = item.select_one('.baseInfoTitle')
                text = item.select_one('.baseInfoText')
                if title and text:
                    self.logger.info(f"Item {i}: {title.get_text(strip=True)} → {text.get_text(strip=True)}")
            
            # 测试地址解析
            address = self.parse_address(soup)
            self.logger.info(f"解析到的地址: {address}")
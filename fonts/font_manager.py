# fonts/font_manager.py - 字体管理模块（修复版）
import os
import platform
import logging

logger = logging.getLogger(__name__)

def setup_chinese_font():
    """
    设置中文字体 - 简化安全版
    返回：是否成功设置中文字体
    """
    try:
        import matplotlib
        
        print("🔄 正在设置中文字体...")
        
        # 获取项目根目录
        project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        fonts_dir = os.path.join(project_root, 'fonts')
        
        # 你的字体文件
        custom_font = 'simsunb.ttf'
        font_path = os.path.join(fonts_dir, custom_font)
        
        print(f"🔍 查找字体文件: {font_path}")
        
        # 1. 首先尝试使用你的自定义字体
        if os.path.exists(font_path):
            print(f"✅ 找到自定义字体: {font_path}")
            
            try:
                # 安全地清除matplotlib字体缓存
                self._safe_clear_font_cache()
                
                # 添加字体到matplotlib
                import matplotlib.font_manager as fm
                fm.fontManager.addfont(font_path)
                font_name = fm.FontProperties(fname=font_path).get_name()
                
                # 设置matplotlib使用这个字体
                matplotlib.rcParams['font.sans-serif'] = [font_name]
                matplotlib.rcParams['axes.unicode_minus'] = False
                
                print(f"✅ 已设置字体: {font_name}")
                return True
                
            except Exception as font_error:
                print(f"❌ 加载自定义字体失败: {font_error}")
        
        # 2. 尝试系统字体
        print("🔄 尝试使用系统字体...")
        system = platform.system()
        
        if system == 'Windows':
            # Windows系统字体
            system_fonts = [
                ('SimHei', 'C:/Windows/Fonts/simhei.ttf'),      # 黑体
                ('Microsoft YaHei', 'C:/Windows/Fonts/msyh.ttc'), # 微软雅黑
                ('SimSun', 'C:/Windows/Fonts/simsun.ttc'),      # 宋体
            ]
            
            import matplotlib.font_manager as fm
            for font_name, font_path in system_fonts:
                if os.path.exists(font_path):
                    try:
                        fm.fontManager.addfont(font_path)
                        font_props = fm.FontProperties(fname=font_path)
                        actual_font_name = font_props.get_name()
                        
                        matplotlib.rcParams['font.sans-serif'] = [actual_font_name]
                        matplotlib.rcParams['axes.unicode_minus'] = False
                        
                        print(f"✅ 使用系统字体: {actual_font_name}")
                        return True
                    except Exception as e:
                        print(f"⚠️  加载系统字体失败 {font_path}: {e}")
                        continue
        
        # 3. 使用DejaVu Sans（内置Unicode支持）
        print("🔄 使用DejaVu Sans字体...")
        matplotlib.rcParams['font.sans-serif'] = ['DejaVu Sans', 'Arial Unicode MS', 'Bitstream Vera Sans']
        matplotlib.rcParams['axes.unicode_minus'] = False
        
        return True
        
    except Exception as e:
        print(f"❌ 字体设置失败: {e}")
        
        # 无论如何都设置一些基本配置
        import matplotlib
        matplotlib.rcParams['font.sans-serif'] = ['DejaVu Sans']
        matplotlib.rcParams['axes.unicode_minus'] = False
        
        return False

def get_font_path_for_wordcloud():
    """获取词云使用的字体路径"""
    try:
        # 获取项目根目录
        project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        fonts_dir = os.path.join(project_root, 'fonts')
        
        # 你的字体文件
        custom_font = 'simsunb.ttf'
        font_path = os.path.join(fonts_dir, custom_font)
        
        if os.path.exists(font_path):
            return font_path
        
        # 如果自定义字体不存在，尝试系统字体
        system = platform.system()
        
        if system == 'Windows':
            system_fonts = [
                'C:/Windows/Fonts/simhei.ttf',      # 黑体
                'C:/Windows/Fonts/simsun.ttc',      # 宋体
                'C:/Windows/Fonts/msyh.ttc',        # 微软雅黑
            ]
            
            for font_path in system_fonts:
                if os.path.exists(font_path):
                    return font_path
        
        return None
        
    except Exception as e:
        print(f"❌ 获取词云字体失败: {e}")
        return None

def _safe_clear_font_cache():
    """安全清除字体缓存"""
    try:
        import matplotlib
        import os
        
        cache_dir = matplotlib.get_cachedir()
        if os.path.exists(cache_dir):
            # 查找并删除字体缓存文件
            import glob
            font_cache_patterns = ['fontlist*.json', 'fontlist*.cache']
            
            for pattern in font_cache_patterns:
                for cache_file in glob.glob(os.path.join(cache_dir, pattern)):
                    try:
                        os.remove(cache_file)
                        print(f"✅ 已清除缓存文件: {os.path.basename(cache_file)}")
                    except:
                        pass
                        
    except Exception as e:
        print(f"⚠️  清除缓存失败（可忽略）: {e}")
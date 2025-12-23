# fonts/font_helper.py - 简化字体帮助模块
import os
import platform

def get_font_path():
    """获取字体路径 - 简化版"""
    try:
        # 1. 先尝试项目字体
        project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        project_font = os.path.join(project_root, 'fonts', 'simsunb.ttf')
        
        if os.path.exists(project_font):
            return project_font
        
        # 2. 尝试Windows系统字体
        if platform.system() == 'Windows':
            system_fonts = [
                'C:/Windows/Fonts/simhei.ttf',      # 黑体
                'C:/Windows/Fonts/simsun.ttc',      # 宋体
                'C:/Windows/Fonts/msyh.ttc',        # 微软雅黑
                'C:/Windows/Fonts/arial.ttf',       # Arial（英文字体，肯定存在）
            ]
            
            for font_path in system_fonts:
                if os.path.exists(font_path):
                    return font_path
        
        return None
        
    except Exception:
        return None

def setup_simple_matplotlib():
    """简单设置matplotlib"""
    try:
        import matplotlib
        matplotlib.use('Agg')  # 非GUI模式
        
        # 重置设置
        matplotlib.rcParams.update(matplotlib.rcParamsDefault)
        
        # 使用Arial字体（肯定存在）
        matplotlib.rcParams['font.sans-serif'] = ['Arial', 'DejaVu Sans', 'Helvetica']
        matplotlib.rcParams['axes.unicode_minus'] = False
        
        # 基本设置
        matplotlib.rcParams['font.size'] = 12
        matplotlib.rcParams['figure.dpi'] = 100
        
        return True
    except Exception:
        return False
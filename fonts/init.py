# fonts/__init__.py - 字体管理模块
import os

def get_font_path():
    """
    获取项目字体文件路径
    返回：字体文件的完整路径，如果不存在则返回None
    """
    # 获取项目根目录
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    fonts_dir = os.path.join(project_root, 'fonts')
    
    # 支持的字体文件列表（按优先级）
    font_files = [
        'wqy-microhei.ttc',      # 文泉驿微米黑
        'wqy-zenhei.ttc',        # 文泉驿正黑
        'simsun.ttc',            # 宋体
        'simhei.ttf',            # 黑体
        'msyh.ttf',              # 微软雅黑
        'msyhbd.ttf',            # 微软雅黑粗体
        'STHeiti Medium.ttc',    # 华文黑体（macOS）
        'PingFang.ttc',          # 苹方字体（macOS）
    ]
    
    # 查找存在的字体文件
    for font_file in font_files:
        font_path = os.path.join(fonts_dir, font_file)
        if os.path.exists(font_path):
            return font_path
    
    return None

def get_system_font_path():
    """
    获取系统字体路径（备选方案）
    """
    import platform
    
    system = platform.system()
    
    if system == 'Windows':
        font_paths = [
            'C:/Windows/Fonts/simsun.ttc',      # 宋体
            'C:/Windows/Fonts/simhei.ttf',      # 黑体
            'C:/Windows/Fonts/msyh.ttc',        # 微软雅黑
            'C:/Windows/Fonts/msyhbd.ttc',      # 微软雅黑粗体
        ]
    elif system == 'Darwin':  # macOS
        font_paths = [
            '/System/Library/Fonts/PingFang.ttc',
            '/System/Library/Fonts/STHeiti Medium.ttc',
            '/System/Library/Fonts/Hiragino Sans GB.ttc',
        ]
    else:  # Linux
        font_paths = [
            '/usr/share/fonts/truetype/wqy/wqy-microhei.ttc',
            '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',
            '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',
        ]
    
    for font_path in font_paths:
        if os.path.exists(font_path):
            return font_path
    
    return None
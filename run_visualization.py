#!/usr/bin/env python3
# run_visualization.py - 快速启动可视化调试
import os
import sys

# 添加项目路径
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.append(current_dir)

def main():
    print("=" * 60)
    print("🚀 携程旅行可视化调试工具")
    print("=" * 60)
    
    print("\n请选择数据源:")
    print("1. 从数据库加载最新数据")
    print("2. 从文件加载数据")
    print("3. 退出")
    
    choice = input("\n请输入选择 (1-3): ").strip()
    
    if choice == '3':
        print("👋 再见!")
        return
    
    # 构建命令
    if choice == '1':
        cmd = f"python {os.path.join(current_dir, 'debug_visualizations.py')}"
    elif choice == '2':
        # 列出数据文件
        data_dir = os.path.join(current_dir, 'data')
        if os.path.exists(data_dir):
            files = [f for f in os.listdir(data_dir) if f.endswith(('.json', '.csv'))]
            if files:
                print("\n📁 可用的数据文件:")
                for i, file in enumerate(files[:10], 1):
                    print(f"  {i}. {file}")
                
                file_choice = input("\n请选择文件编号 (或直接输入文件名): ").strip()
                
                try:
                    # 如果是数字，选择对应的文件
                    if file_choice.isdigit():
                        idx = int(file_choice) - 1
                        if 0 <= idx < len(files):
                            filename = os.path.join(data_dir, files[idx])
                        else:
                            print("❌ 无效的选择")
                            return
                    else:
                        # 直接输入文件名
                        if os.path.exists(file_choice):
                            filename = file_choice
                        elif os.path.exists(os.path.join(data_dir, file_choice)):
                            filename = os.path.join(data_dir, file_choice)
                        else:
                            print(f"❌ 文件不存在: {file_choice}")
                            return
                    
                    cmd = f"python {os.path.join(current_dir, 'debug_visualizations.py')} --file \"{filename}\""
                except Exception as e:
                    print(f"❌ 选择文件失败: {e}")
                    return
            else:
                print("❌ 数据目录中没有数据文件")
                return
        else:
            print("❌ 数据目录不存在")
            return
    else:
        print("❌ 无效的选择")
        return
    
    print(f"\n🔧 执行命令: {cmd}")
    print("⏳ 正在生成可视化图表，请稍候...\n")
    
    # 执行命令
    os.system(cmd)
    
    print("\n✅ 任务完成!")
    print("📁 生成的图表保存在 charts/ 目录")
    print("📄 详细日志查看 logs/ 目录")

if __name__ == "__main__":
    main()
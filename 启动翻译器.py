import os
import sys

# 切换到脚本所在目录
script_dir = os.path.dirname(os.path.abspath(__file__))
os.chdir(script_dir)

print("=" * 60)
print("PDF智能翻译器 启动中...")
print("=" * 60)
print(f"工作目录: {script_dir}")
print()

# 检查配置文件
config_file = os.path.join(script_dir, "config.py")
if not os.path.exists(config_file):
    print("[错误] 找不到 config.py 文件")
    input("按回车键退出...")
    sys.exit(1)

# 检查API密钥配置
try:
    from config import QWEN_API_KEY
    if QWEN_API_KEY == "your-api-key-here":
        print("[警告] 请先配置千问API密钥！")
        print("请编辑 config.py 文件，将 QWEN_API_KEY 改为你的真实密钥")
        print()
        choice = input("是否仍要继续启动？(y/n): ")
        if choice.lower() != 'y':
            sys.exit(0)
except Exception as e:
    print(f"[错误] 读取配置文件失败: {e}")
    input("按回车键退出...")
    sys.exit(1)

# 启动主程序
try:
    print("[启动] 正在打开图形界面...")
    import main_gui
    main_gui.main()
except ImportError as e:
    print(f"[错误] 导入模块失败: {e}")
    print("请确保已安装所有依赖: pip install -r requirements.txt")
    input("按回车键退出...")
    sys.exit(1)
except Exception as e:
    print(f"[错误] 启动失败: {e}")
    import traceback
    traceback.print_exc()
    input("按回车键退出...")
    sys.exit(1)

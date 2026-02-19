@echo off
chcp 65001 >nul
echo ====================================
echo    PDF智能翻译器 启动中...
echo ====================================
echo.

REM 检查Python是否安装
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未检测到Python，请先安装Python 3.7+
    pause
    exit /b
)

REM 检查配置文件
if not exist config.py (
    echo [提示] 未找到配置文件，正在从模板创建...
    copy config_example.py config.py >nul
    echo [重要] 请编辑 config.py 文件，填入你的千问API密钥！
    echo.
    notepad config.py
)

REM 启动图形界面
echo [启动] 正在打开图形界面...
python main_gui.py

pause

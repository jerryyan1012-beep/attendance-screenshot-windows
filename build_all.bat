@echo off
chcp 65001 >nul
title 考勤截图工具 - 打包脚本

echo ========================================
echo    考勤批量截图工具 - EXE打包
echo ========================================
echo.

:: 检查Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未找到Python!
    echo 请先安装Python 3.10+ 并添加到PATH
    pause
    exit /b 1
)

:: 安装依赖
echo [1/5] 安装依赖...
pip install -q pyinstaller pillow

echo.
echo [2/5] 清理旧文件...
if exist "build" rd /s /q "build"
if exist "dist" rd /s /q "dist"
if exist "发布包" rd /s /q "发布包"

echo.
echo [3/5] 打包GUI版本...
pyinstaller --onefile --windowed ^
    --name "考勤批量截图工具" ^
    --add-data "config.py;." ^
    --hidden-import "numpy" ^
    --hidden-import "cv2" ^
    --icon "NONE" ^
    attendance_gui.py

echo.
echo [4/5] 打包命令行版本...
pyinstaller --onefile --console ^
    --name "考勤批量截图工具_CLI" ^
    --add-data "config.py;." ^
    --hidden-import "numpy" ^
    --hidden-import "cv2" ^
    attendance_batch.py

echo.
echo [5/5] 创建发布包...
mkdir "发布包\考勤截图工具"
copy "dist\考勤批量截图工具.exe" "发布包\考勤截图工具\" >nul
copy "dist\考勤批量截图工具_CLI.exe" "发布包\考勤截图工具\" >nul
copy "config.py" "发布包\考勤截图工具\" >nul

:: 创建示例CSV
echo 姓名,工号,通道,时间 > "发布包\考勤截图工具\考勤记录示例.csv"
echo 张三,1001,1,2025-01-15 08:30:00 >> "发布包\考勤截图工具\考勤记录示例.csv"
echo 李四,1002,2,2025-01-15 12:00:00 >> "发布包\考勤截图工具\考勤记录示例.csv"

:: 创建使用说明
echo 考勤批量截图工具 > "发布包\考勤截图工具\使用说明.txt"
echo ==================== >> "发布包\考勤截图工具\使用说明.txt"
echo. >> "发布包\考勤截图工具\使用说明.txt"
echo 【使用方法】 >> "发布包\考勤截图工具\使用说明.txt"
echo 1. 双击运行"考勤批量截图工具.exe" (GUI版本) >> "发布包\考勤截图工具\使用说明.txt"
echo 2. 或运行命令行版本: 考勤批量截图工具_CLI.exe --records 考勤表.csv >> "发布包\考勤截图工具\使用说明.txt"
echo. >> "发布包\考勤截图工具\使用说明.txt"
echo 【配置文件】 >> "发布包\考勤截图工具\使用说明.txt"
echo - 编辑config.py修改NVR的IP、用户名、密码 >> "发布包\考勤截图工具\使用说明.txt"
echo. >> "发布包\考勤截图工具\使用说明.txt"
echo 【CSV格式】 >> "发布包\考勤截图工具\使用说明.txt"
echo 姓名,工号,通道,时间 >> "发布包\考勤截图工具\使用说明.txt"
echo 张三,1001,1,2025-01-15 08:30:00 >> "发布包\考勤截图工具\使用说明.txt"

echo.
echo ========================================
echo    打包完成！
echo ========================================
echo.
echo 发布包位置: 发布包\考勤截图工具\
echo.
dir /b "发布包\考勤截图工具\"
echo.
pause

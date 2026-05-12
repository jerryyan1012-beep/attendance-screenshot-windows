@echo off
chcp 65001 >nul
echo ==========================================
echo   考勤批量截图工具 - 一键打包脚本
echo ==========================================
echo.

:: 检查Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未找到Python，请先安装Python 3.11+
    echo 下载地址: https://www.python.org/downloads/
    pause
    exit /b 1
)

:: 检查PyInstaller
pyinstaller --version >nul 2>&1
if errorlevel 1 (
    echo [信息] 正在安装PyInstaller...
    pip install pyinstaller
    if errorlevel 1 (
        echo [错误] PyInstaller安装失败
        pause
        exit /b 1
    )
)

:: 检查ffmpeg
if not exist "ffmpeg.exe" (
    echo [警告] 未找到ffmpeg.exe
    echo 请从以下地址下载并放到当前目录：
    echo https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/ffmpeg-master-latest-win64-gpl.zip
    echo.
    echo 按任意键继续打包（不包括ffmpeg）...
    pause >nul
)

echo [信息] 正在清理旧文件...
rmdir /s /q build 2>nul
rmdir /s /q dist 2>nul

echo [信息] 正在打包GUI版本...
pyinstaller --onefile --windowed --name "AttendanceScreenshot_GUI" --clean attendance_gui.py

if errorlevel 1 (
    echo [错误] GUI版本打包失败
    pause
    exit /b 1
)

echo [信息] 正在打包命令行版本...
pyinstaller --onefile --console --name "AttendanceScreenshot_CLI" --clean attendance_batch.py

if errorlevel 1 (
    echo [错误] 命令行版本打包失败
    pause
    exit /b 1
)

echo [信息] 正在创建发布包...
mkdir "发布包\考勤截图工具" 2>nul

copy "dist\AttendanceScreenshot_GUI.exe" "发布包\考勤截图工具\" >nul
copy "dist\AttendanceScreenshot_CLI.exe" "发布包\考勤截图工具\" >nul
if exist "ffmpeg.exe" copy "ffmpeg.exe" "发布包\考勤截图工具\" >nul
copy "config.py" "发布包\考勤截图工具\" >nul

:: 创建示例CSV
echo 姓名,工号,通道,时间> "发布包\考勤截图工具\考勤记录示例.csv"
echo 张三,1001,1,2025-01-15 08:30:00>> "发布包\考勤截图工具\考勤记录示例.csv"
echo 李四,1002,2,2025-01-15 12:00:00>> "发布包\考勤截图工具\考勤记录示例.csv"
echo 王五,1003,3,2025-01-15 18:30:00>> "发布包\考勤截图工具\考勤记录示例.csv"

:: 创建使用说明
echo 考勤批量截图工具 - 使用说明> "发布包\考勤截图工具\使用说明.txt"
echo ==========================================>> "发布包\考勤截图工具\使用说明.txt"
echo.>> "发布包\考勤截图工具\使用说明.txt"
echo 1. 准备工作>> "发布包\考勤截图工具\使用说明.txt"
echo    - 确保电脑可以访问NVR>> "发布包\考勤截图工具\使用说明.txt"
echo    - 准备考勤记录CSV文件（参考"考勤记录示例.csv"）>> "发布包\考勤截图工具\使用说明.txt"
echo.>> "发布包\考勤截图工具\使用说明.txt"
echo 2. GUI版本使用>> "发布包\考勤截图工具\使用说明.txt"
echo    - 双击运行 "AttendanceScreenshot_GUI.exe">> "发布包\考勤截图工具\使用说明.txt"
echo    - 选择CSV文件，填写NVR信息>> "发布包\考勤截图工具\使用说明.txt"
echo    - 点击"开始截图"按钮>> "发布包\考勤截图工具\使用说明.txt"
echo.>> "发布包\考勤截图工具\使用说明.txt"
echo 3. 命令行版本使用>> "发布包\考勤截图工具\使用说明.txt"
echo    AttendanceScreenshot_CLI.exe --records 考勤表.csv --ip 172.17.0.23 -u admin -p toefl121>> "发布包\考勤截图工具\使用说明.txt"
echo.>> "发布包\考勤截图工具\使用说明.txt"
echo 4. CSV文件格式>> "发布包\考勤截图工具\使用说明.txt"
echo    姓名,工号,通道,时间>> "发布包\考勤截图工具\使用说明.txt"
echo    张三,1001,1,2025-01-15 08:30:00>> "发布包\考勤截图工具\使用说明.txt"
echo    李四,1002,2,2025-01-15 12:00:00>> "发布包\考勤截图工具\使用说明.txt"
echo.>> "发布包\考勤截图工具\使用说明.txt"
echo 5. 输出结果>> "发布包\考勤截图工具\使用说明.txt"
echo    截图保存在程序目录，命名格式：>> "发布包\考勤截图工具\使用说明.txt"
echo    张三_1001_20250115_083000_ch1.jpg>> "发布包\考勤截图工具\使用说明.txt"
echo.>> "发布包\考勤截图工具\使用说明.txt"
echo 6. 配置说明>> "发布包\考勤截图工具\使用说明.txt"
echo    可编辑 config.py 修改默认NVR配置>> "发布包\考勤截图工具\使用说明.txt"
echo.>> "发布包\考勤截图工具\使用说明.txt"
echo 技术支持：如遇问题请检查网络连接和NVR配置>> "发布包\考勤截图工具\使用说明.txt"

echo.
echo ==========================================
echo [成功] 打包完成！
echo ==========================================
echo.
echo 发布包位置：发布包\考勤截图工具\
echo.
echo 包含文件：
dir "发布包\考勤截图工具\" /b
echo.
echo 可直接将整个"考勤截图工具"文件夹分发给用户使用。
echo.
pause

# Windows本地打包指南

## 快速开始（5分钟搞定）

### 步骤1：准备环境

1. **安装Python 3.11**
   - 下载：https://www.python.org/downloads/release/python-3119/
   - 安装时勾选 **"Add Python to PATH"**

2. **安装PyInstaller**
   ```cmd
   pip install pyinstaller
   ```

3. **下载FFmpeg**
   - 下载：https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/ffmpeg-master-latest-win64-gpl.zip
   - 解压后将 `ffmpeg.exe` 放到项目目录

### 步骤2：打包EXE

在项目目录打开CMD或PowerShell：

```cmd
:: 打包GUI版本（推荐）
pyinstaller --onefile --windowed --name "考勤批量截图工具" attendance_gui.py

:: 或者打包命令行版本
pyinstaller --onefile --console --name "考勤批量截图工具_CLI" attendance_batch.py
```

### 步骤3：获取EXE

打包完成后，EXE文件在 `dist/` 目录：
```
dist/
├── 考勤批量截图工具.exe          ← GUI版本
└── 考勤批量截图工具_CLI.exe      ← 命令行版本
```

### 步骤4：分发使用

将以下文件打包发给同事：
```
考勤截图工具/
├── 考勤批量截图工具.exe
├── ffmpeg.exe
├── config.py
├── 使用说明.txt
└── 考勤记录示例.csv
```

---

## 详细说明

### 必要文件清单

打包前确保有以下文件：

| 文件 | 说明 | 必需 |
|------|------|------|
| `attendance_gui.py` | GUI主程序 | ✅ |
| `attendance_batch.py` | 命令行版本 | 可选 |
| `config.py` | 配置文件 | ✅ |
| `ffmpeg.exe` | 视频处理工具 | ✅ |
| `requirements.txt` | 依赖列表 | 可选 |

### 配置文件修改

编辑 `config.py` 设置默认NVR信息：

```python
NVR_CONFIG = {
    "ip": "172.17.0.23",        # 你的NVR IP
    "port": 8000,
    "username": "admin",        # 用户名
    "password": "toefl121",     # 密码
}
```

### 高级打包选项

```cmd
:: 添加图标
pyinstaller --onefile --windowed --icon=icon.ico attendance_gui.py

:: 隐藏控制台（完全静默）
pyinstaller --onefile --windowed --noconsole attendance_gui.py

:: 减小文件大小（使用UPX压缩）
pyinstaller --onefile --windowed --upx-dir "C:\upx" attendance_gui.py
```

---

## 常见问题

### Q1: 提示"'pyinstaller' 不是内部或外部命令"
**解决**：Python的Scripts目录未添加到PATH，重启CMD或手动添加路径

### Q2: 打包后的EXE被杀毒软件拦截
**解决**：
- 添加信任目录
- 或使用 `--onefile` 改为 `--onedir` 生成文件夹形式

### Q3: 运行时提示缺少DLL
**解决**：安装Visual C++ Redistributable
- 下载：https://aka.ms/vs/17/release/vc_redist.x64.exe

### Q4: 文件太大
**解决**：
- 使用UPX压缩
- 或改用 `--onedir` 代替 `--onefile`

---

## 使用示例

### GUI版本使用

1. 双击运行 `考勤批量截图工具.exe`
2. 点击"浏览"选择CSV文件
3. 填写NVR信息（如config.py已配置则自动填充）
4. 点击"开始截图"
5. 等待完成，查看输出目录

### 命令行版本使用

```cmd
考勤批量截图工具_CLI.exe --records 考勤表.csv --ip 172.17.0.23 -u admin -p toefl121
```

---

## 文件大小优化

如果生成的EXE太大（通常50-100MB），可以：

1. **使用UPX压缩**（可减小30-50%）
   ```cmd
   pyinstaller --onefile --windowed --upx-dir "C:\upx" attendance_gui.py
   ```

2. **排除不必要的模块**
   编辑 `attendance_gui.spec` 文件，添加：
   ```python
   excludes=['matplotlib', 'numpy', 'pandas']
   ```

3. **使用虚拟环境**
   ```cmd
   python -m venv venv
   venv\Scripts\activate
   pip install pyinstaller
   pyinstaller attendance_gui.py
   ```

---

## 一键打包脚本

创建 `build.bat` 文件：

```bat
@echo off
echo 正在打包考勤截图工具...

:: 清理旧文件
rmdir /s /q build dist 2>nul

:: 打包GUI版本
pyinstaller --onefile --windowed --name "考勤批量截图工具" attendance_gui.py

:: 复制必要文件
mkdir "发布包\考勤截图工具" 2>nul
copy "dist\考勤批量截图工具.exe" "发布包\考勤截图工具\"
copy "ffmpeg.exe" "发布包\考勤截图工具\"
copy "config.py" "发布包\考勤截图工具\"

:: 创建示例CSV
echo 姓名,工号,通道,时间> "发布包\考勤截图工具\考勤记录示例.csv"
echo 张三,1001,1,2025-01-15 08:30:00>> "发布包\考勤截图工具\考勤记录示例.csv"
echo 李四,1002,2,2025-01-15 12:00:00>> "发布包\考勤截图工具\考勤记录示例.csv"

:: 创建说明文件
echo 考勤批量截图工具> "发布包\考勤截图工具\使用说明.txt"
echo 1. 运行"考勤批量截图工具.exe">> "发布包\考勤截图工具\使用说明.txt"
echo 2. 选择CSV考勤记录文件>> "发布包\考勤截图工具\使用说明.txt"
echo 3. 点击"开始截图"按钮>> "发布包\考勤截图工具\使用说明.txt"

echo.
echo 打包完成！发布包在 "发布包\考勤截图工具\" 目录
echo.
pause
```

双击运行 `build.bat` 即可完成所有步骤。

# Windows EXE 打包说明

## 方案对比

| 方案 | 难度 | 适用场景 | 说明 |
|------|------|----------|------|
| **方案1: GitHub Actions自动构建** | ⭐⭐ 简单 | 推荐 | 上传到GitHub后自动构建 |
| **方案2: 本地Windows打包** | ⭐⭐⭐ 中等 | 有Windows电脑 | 在Windows上安装Python打包 |
| **方案3: 在线打包服务** | ⭐ 最简单 | 临时使用 | 使用在线工具转换 |

---

## 方案1: GitHub Actions自动构建（推荐）

### 步骤

1. **创建GitHub仓库**
   - 访问 https://github.com/new
   - 创建新仓库（如 `attendance-screenshot-tool`）

2. **上传代码**
   ```bash
   cd ~/.openclaw/workspace/hikvision-screenshot
   
   # 初始化git
   git init
   git add .
   git commit -m "Initial commit"
   
   # 连接到GitHub仓库
   git remote add origin https://github.com/你的用户名/attendance-screenshot-tool.git
   git push -u origin main
   ```

3. **自动构建**
   - 创建 `.github/workflows/build.yml` 文件
   - 推送到GitHub后自动触发构建
   - 构建完成后在 Releases 页面下载EXE

### 优势
- ✅ 完全自动化
- ✅ 无需Windows电脑
- ✅ 每次代码更新自动重新构建

---

## 方案2: 本地Windows打包

### 准备工作

在Windows电脑上安装：
1. Python 3.8+ (https://python.org)
2. Git (https://git-scm.com)

### 步骤

1. **克隆代码**
   ```bash
   git clone https://github.com/你的用户名/attendance-screenshot-tool.git
   cd attendance-screenshot-tool
   ```

2. **安装依赖**
   ```bash
   pip install pyinstaller
   ```

3. **下载FFmpeg**
   - 访问 https://github.com/BtbN/FFmpeg-Builds/releases
   - 下载 `ffmpeg-master-latest-win64-gpl.zip`
   - 解压并将 `ffmpeg.exe` 放到项目目录

4. **打包EXE**
   ```bash
   # 命令行版本
   pyinstaller --onefile --console attendance_batch.py
   
   # GUI版本
   pyinstaller --onefile --windowed attendance_gui.py
   ```

5. **分发**
   - EXE文件在 `dist/` 目录
   - 需要同时分发 `ffmpeg.exe`

---

## 方案3: 使用配置文件打包

使用提供的spec文件打包：

```bash
# 安装PyInstaller
pip install pyinstaller

# 使用spec文件打包（同时生成命令行和GUI版本）
pyinstaller attendance_batch.spec

# 打包完成后，dist目录会包含：
# - 考勤批量截图工具_命令行.exe
# - 考勤批量截图工具_GUI.exe
```

---

## 分发包结构

最终给用户的内容应该包括：

```
考勤截图工具/
├── 考勤批量截图工具_GUI.exe      # GUI版本（推荐）
├── 考勤批量截图工具_命令行.exe    # 命令行版本
├── ffmpeg.exe                    # FFmpeg工具
├── config.json                   # 配置文件（可选）
├── 考勤记录示例.csv               # 示例文件
└── 使用说明.txt                  # 说明文档
```

---

## 推荐使用方式

### 对于最终用户

1. 下载并解压分发包
2. 准备CSV考勤记录文件
3. 双击运行 `考勤批量截图工具_GUI.exe`
4. 填写NVR信息和选择文件
5. 点击"开始截图"
6. 查看输出目录中的截图

### 对于管理员

使用命令行版本批量处理：
```bash
考勤批量截图工具_命令行.exe --records 考勤表.csv --ip 172.17.0.23 -u admin -p toefl121
```

---

## 常见问题

### Q1: EXE被杀毒软件拦截
**解决**: 
- 添加信任目录
- 或者使用代码签名证书（需要购买）

### Q2: 找不到FFmpeg
**解决**: 
- 确保 `ffmpeg.exe` 和EXE在同一目录
- 或者将FFmpeg添加到系统PATH

### Q3: 文件太大
**解决**: 
- 使用UPX压缩: `pyinstaller --upx-dir=/path/to/upx`
- 或者只打包必要文件

### Q4: 运行时报错缺少DLL
**解决**: 
- 安装Visual C++ Redistributable
- 下载地址: https://aka.ms/vs/17/release/vc_redist.x64.exe

---

## 建议

对于公司使用，建议：
1. 先用方案2在Windows上本地打包测试
2. 确认没问题后，用方案1设置GitHub Actions自动构建
3. 将FFmpeg和EXE一起打包分发
4. 提供详细的使用文档

需要我帮你设置GitHub Actions自动构建吗？

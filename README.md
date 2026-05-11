# 海康威视监控截图工具

一个简单的海康威视NVR历史截图工具。提供日期时间和摄像头编号，获取该时刻的画面截图。

## 功能

- 按时间查询历史录像
- 截取指定时间点的画面
- 支持多通道
- 自定义文件命名

## 安装说明

### 1. 安装海康SDK

#### Windows
1. 从海康官网下载 **HIKVISION Device Network SDK for Windows**
2. 将SDK文件复制到项目目录的 `sdk/` 文件夹
3. 确保 `HCNetSDK.dll` 和 `HCNetSDKCom/` 目录存在

目录结构示例:
```
hikvision-screenshot/
├── sdk/
│   ├── HCNetSDK.dll
│   └── HCNetSDKCom/
├── screenshot.py
└── config.py
```

#### Linux
```bash
# 安装SDK（需要海康提供的Linux版SDK）
sudo cp libhcnetsdk.so /usr/lib/
sudo ldconfig
```

### 2. 配置NVR信息

编辑 `config.py` 文件，修改以下配置项：

```python
NVR_CONFIG = {
    "ip": "192.168.1.100",      # 你的NVR IP地址
    "port": 8000,               # NVR端口
    "username": "admin",        # 用户名
    "password": "password123",  # 密码
}
```

### 3. 配置通道映射（可选）

```python
CHANNEL_MAP = {
    1: "大门",
    2: "客厅",
    3: "后院",
}
```

## 使用方法

### 基本用法

```bash
# 截取通道1当前画面
python screenshot.py --channel 1

# 截取通道1在指定时间的画面
python screenshot.py --channel 1 --time "2025-01-15 14:30:00"

# 截取并保存到指定目录
python screenshot.py --channel 2 --time "2025-01-15 14:30:00" --output ./my_screenshots

# 列出已配置的通道
python screenshot.py --list-channels
```

### 支持的时间格式

- `2025-01-15 14:30:00`
- `2025-01-15 14:30`
- `2025-01-15`
- `20250115143000`

### 输出文件

截图保存在 `screenshots/` 目录（可配置），文件命名格式：
```
camera_01_20250115_143000.jpg
camera_大门_20250115_143000.jpg  (如果配置了通道映射)
```

## 配置说明

### config.py 配置项

```python
# NVR连接配置
NVR_CONFIG = {
    "ip": "192.168.1.100",
    "port": 8000,
    "username": "admin",
    "password": "password123",
}

# 通道名称映射
CHANNEL_MAP = {
    1: "大门",
    2: "客厅",
}

# 输出配置
OUTPUT_CONFIG = {
    "save_dir": "./screenshots",
    "filename_template": "camera_{channel}_{datetime}.jpg",
    "image_quality": 90,
}
```

## 注意事项

1. 确保NVR已正确配置并可以访问
2. 确保SDK版本与NVR兼容
3. Windows下需要确保 `HCNetSDKCom` 目录与 `HCNetSDK.dll` 在同一目录
4. 如果截图失败，请检查目标时间是否在录像范围内

## 常见问题

### Q: 提示"未找到HCNetSDK库"
A: 请确保已正确安装海康SDK，并且库文件路径正确

### Q: 登录失败
A: 请检查：
- IP地址和端口是否正确
- 用户名密码是否正确
- 网络连接是否正常
- NVR的登录权限是否设置正确

### Q: 找不到录像文件
A: 请确保：
- 该通道在指定日期有录像
- NVR的录像计划已正确配置
- 时间范围在录像保存周期内

## 技术支持

如遇到问题，请检查：
1. 海康官方SDK文档
2. NVR的网络设置
3. 本项目的错误日志输出

## 免责声明

本工具仅供学习和个人使用，请遵守相关法律法规。

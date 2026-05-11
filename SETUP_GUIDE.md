# 海康SDK配置指南

## 第一步：下载SDK

1. 访问海康威视开放平台：
   https://open.hikvision.com/

2. 注册/登录账号

3. 进入"下载中心" → "SDK下载"

4. 选择适合你的版本：
   - Windows：HCNetSDK V6.x Windows版
   - Linux：HCNetSDK V6.x Linux版

5. 下载并解压

## 第二步：配置文件结构

在项目目录下创建 sdk 文件夹：

```
hikvision-screenshot/
├── screenshot.py
├── config.py
└── sdk/                    ← 新建的文件夹
    ├── HCNetSDK.dll        ← 从下载的SDK复制
    ├── HCCore.dll          ← 一并复制
    ├── HCNetSDKCom/        ← 整个文件夹复制
    │   ├── HCPreview.dll
    │   ├── HCPlayback.dll
    │   └── ...
    ├── libeay32.dll        ← 加密库
    ├── ssleay32.dll        ← 加密库
    └── ...
```

## 第三步：配置NVR设备

### 1. 确认NVR网络设置
- IP地址: 192.168.1.xxx（你的实际IP）
- 端口: 8000（SDK默认端口）
- RTSP端口: 554

### 2. 开启SDK服务
进入NVR后台 → 网络设置 → 高级配置 → 开启SDK
确保"启用SDK"选项已打开

### 3. 检查用户权限
确保使用的账号有API访问权限（admin或其他管理员账号）

## 第四步：修改配置文件

打开 config.py，修改以下内容：

```python
# NVR设备配置
NVR_CONFIG = {
    "ip": "192.168.1.100",      # 修改为你的NVR IP
    "port": 8000,               # SDK端口（默认8000）
    "username": "admin",        # 你的用户名
    "password": "your_password", # 你的密码
}

# 通道名称映射（可选）
CHANNEL_MAP = {
    1: "大门",
    2: "客厅",
    3: "后院",
}
```

## 第五步：测试运行

### 1. 首先测试RTSP方案（确认网络连通）
```bash
python rtsp_capture.py --channel 1
```

### 2. 如果RTSP成功，再测试SDK方案
```bash
python screenshot.py --channel 1
```

### 3. 测试指定时间
```bash
python screenshot.py --channel 1 --time "2025-01-15 14:30:00"
```

## 常见问题排查

### Q1: 提示"未找到HCNetSDK.dll"

- 确认sdk文件夹在项目目录下
- 确认HCNetSDK.dll文件存在
- Windows需要安装VC++运行库
  下载地址：https://aka.ms/vs/17/release/vc_redist.x64.exe

### Q2: 登录失败（错误码 1 或 153）

- 确认IP地址和端口正确
- 确认用户名密码正确（注意大小写）
- ping测试NVR IP是否通
- 确认NVR的SDK端口已开启（8000）
- 确认防火墙没有阻止连接

### Q3: 找不到录像文件

- 确认该日期有录像（在NVR界面查看）
- 确认通道号正确（从1开始）
- 确认录像计划已启用
- 时间格式必须正确（年-月-日 时:分:秒）

## 测试命令快速参考

```bash
# 基本测试
python screenshot.py -c 1

# 指定时间
python screenshot.py -c 1 -t "2025-01-15 14:30:00"

# 指定输出路径
python screenshot.py -c 2 -t "2025-01-15 14:30" -o ./pics

# 列出通道
python screenshot.py --list-channels
```

## 联系支持

如果配置过程中遇到问题：
1. 检查NVR网络设置和SDK服务是否开启
2. 确认SDK版本与NVR固件兼容
3. 查看海康官方文档

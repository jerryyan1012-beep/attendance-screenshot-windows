"""
海康威视截图工具配置
"""

# NVR设备配置
NVR_CONFIG = {
    "ip": "172.17.0.23",        # NVR IP地址
    "port": 8000,               # NVR端口（默认8000）
    "username": "admin",        # 用户名
    "password": "toefl121",     # 密码
}

# 摄像头通道映射（可选，不配置则使用数字通道号）
CHANNEL_MAP = {
    # 1: "大门",
    # 2: "客厅",
    # 3: "后院",
}

# 截图保存配置
OUTPUT_CONFIG = {
    "save_dir": "./screenshots",                    # 保存目录
    "filename_template": "camera_{channel}_{datetime}.jpg",  # 文件名模板
    "image_quality": 90,                            # JPEG质量 (0-100)
}

# SDK路径配置（Windows/Linux不同）
# 注意: macOS不支持海康SDK，请使用RTSP方案
SDK_CONFIG = {
    "windows": {
        "dll_path": "./sdk/HCNetSDK.dll",
        "hccore_path": "./sdk/HCNetSDKCom/",
    },
    "linux": {
        "so_path": "/usr/lib/libhcnetsdk.so",
    },
    "darwin": {  # macOS
        "supported": False,
        "alternative": "请使用RTSP方案 (rtsp_capture.py)",
    }
}

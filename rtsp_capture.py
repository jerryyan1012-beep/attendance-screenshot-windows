#!/usr/bin/env python3
"""
RTSP流截图备选方案
当没有海康SDK时，可以使用RTSP流截取实时画面
"""
import os
import sys
import cv2
import argparse
from datetime import datetime


def capture_rtsp_frame(rtsp_url: str, output_path: str) -> bool:
    """
    从RTSP流截取一帧
    
    Args:
        rtsp_url: RTSP流地址
        output_path: 输出图片路径
    Returns:
        bool: 是否成功
    """
    try:
        print(f"[INFO] 连接RTSP流: {rtsp_url}")
        
        # 打开视频流
        cap = cv2.VideoCapture(rtsp_url)
        
        if not cap.isOpened():
            print("[ERROR] 无法打开RTSP流")
            return False
        
        # 读取一帧
        ret, frame = cap.read()
        
        if not ret:
            print("[ERROR] 无法读取视频帧")
            cap.release()
            return False
        
        # 保存图片
        cv2.imwrite(output_path, frame)
        
        # 释放资源
        cap.release()
        
        print(f"[SUCCESS] 截图已保存: {output_path}")
        return True
        
    except Exception as e:
        print(f"[ERROR] RTSP截图异常: {e}")
        return False


def generate_rtsp_url(ip: str, port: int, username: str, password: str, channel: int) -> str:
    """
    生成海康设备的RTSP URL
    
    海康RTSP格式: rtsp://username:password@ip:port/Streaming/Channels/101
    其中101表示通道1的主码流
    """
    # 通道编号格式：通道号 * 100 + 码流类型(01=主码流)
    stream_id = f"{channel}01"
    return f"rtsp://{username}:{password}@{ip}:{port}/Streaming/Channels/{stream_id}"


def main():
    parser = argparse.ArgumentParser(description='RTSP截图工具')
    parser.add_argument('-u', '--url', type=str, help='RTSP流地址')
    parser.add_argument('-o', '--output', type=str, default='screenshot.jpg', help='输出文件路径')
    parser.add_argument('--ip', type=str, default='192.168.1.100', help='NVR IP地址')
    parser.add_argument('--port', type=int, default=554, help='RTSP端口')
    parser.add_argument('--username', type=str, default='admin', help='用户名')
    parser.add_argument('--password', type=str, default='password123', help='密码')
    parser.add_argument('--channel', type=int, default=1, help='通道号')
    
    args = parser.parse_args()
    
    # 确定RTSP URL
    if args.url:
        rtsp_url = args.url
    else:
        rtsp_url = generate_rtsp_url(
            args.ip, args.port,
            args.username, args.password,
            args.channel
        )
    
    # 执行截图
    success = capture_rtsp_frame(rtsp_url, args.output)
    
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()

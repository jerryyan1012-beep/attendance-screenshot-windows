#!/usr/bin/env python3
"""
海康威视监控截图工具
用法: python screenshot.py --channel 1 --time "2025-01-15 14:30:00"
"""
import os
import sys
import argparse
from datetime import datetime
from pathlib import Path

from config import NVR_CONFIG, CHANNEL_MAP, OUTPUT_CONFIG
from hikvision_sdk import HikvisionSDK


def parse_time(time_str: str) -> datetime:
    """
    解析时间字符串
    支持格式: 2025-01-15 14:30:00 或 2025-01-15
    """
    formats = [
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%d %H:%M",
        "%Y-%m-%d",
        "%Y%m%d%H%M%S",
    ]
    
    for fmt in formats:
        try:
            return datetime.strptime(time_str, fmt)
        except ValueError:
            continue
    
    raise ValueError(f"无法解析时间格式: {time_str}")


def generate_filename(channel: int, capture_time: datetime) -> str:
    """
    生成截图文件名
    """
    template = OUTPUT_CONFIG.get("filename_template", "camera_{channel}_{datetime}.jpg")
    
    # 获取通道名称
    channel_name = CHANNEL_MAP.get(channel, f"{channel:02d}")
    
    # 替换模板变量
    filename = template.format(
        channel=channel_name,
        datetime=capture_time.strftime("%Y%m%d_%H%M%S")
    )
    
    return filename


def take_screenshot(channel: int, capture_time: datetime, output_dir: str = None) -> bool:
    """
    截取指定通道、指定时间的画面
    
    Args:
        channel: 通道号（从1开始）
        capture_time: 截图时间
        output_dir: 输出目录（可选）
    Returns:
        bool: 是否成功
    """
    # 确定输出目录
    if not output_dir:
        output_dir = OUTPUT_CONFIG.get("save_dir", "./screenshots")
    
    # 创建输出目录
    os.makedirs(output_dir, exist_ok=True)
    
    # 生成输出文件路径
    filename = generate_filename(channel, capture_time)
    output_path = os.path.join(output_dir, filename)
    
    # 初始化SDK
    sdk = HikvisionSDK()
    
    try:
        # 初始化
        if not sdk.init():
            print("[ERROR] SDK初始化失败")
            return False
        
        # 登录NVR
        print(f"[INFO] 正在连接NVR: {NVR_CONFIG['ip']}:{NVR_CONFIG['port']}")
        if not sdk.login(
            NVR_CONFIG['ip'],
            NVR_CONFIG['port'],
            NVR_CONFIG['username'],
            NVR_CONFIG['password']
        ):
            print("[ERROR] NVR登录失败，请检查配置")
            return False
        
        # 执行截图
        print(f"[INFO] 正在截取通道{channel}在{capture_time}的画面...")
        success = sdk.capture_at_time(channel, capture_time, output_path)
        
        if success:
            print(f"[SUCCESS] 截图已保存: {output_path}")
            # 检查文件大小
            if os.path.exists(output_path):
                size = os.path.getsize(output_path)
                print(f"[INFO] 文件大小: {size / 1024:.1f} KB")
        else:
            print("[ERROR] 截图失败")
        
        return success
        
    except KeyboardInterrupt:
        print("\n[INFO] 用户中断")
        return False
    except Exception as e:
        print(f"[ERROR] 发生异常: {e}")
        return False
    finally:
        # 清理资源
        sdk.cleanup()


def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description='海康威视监控截图工具',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 截取通道1当前画面
  python screenshot.py --channel 1
  
  # 截取通道1在指定时间的画面
  python screenshot.py --channel 1 --time "2025-01-15 14:30:00"
  
  # 指定输出目录
  python screenshot.py --channel 2 --time "2025-01-15" --output ./my_screenshots
        """
    )
    
    parser.add_argument(
        '-c', '--channel',
        type=int,
        required=True,
        help='摄像头通道号（从1开始）'
    )
    
    parser.add_argument(
        '-t', '--time',
        type=str,
        default=None,
        help='截图时间（格式: "YYYY-MM-DD HH:MM:SS"，默认为当前时间）'
    )
    
    parser.add_argument(
        '-o', '--output',
        type=str,
        default=None,
        help='输出目录（默认为配置中的save_dir）'
    )
    
    parser.add_argument(
        '--list-channels',
        action='store_true',
        help='列出已配置的通道映射'
    )
    
    args = parser.parse_args()
    
    # 列出通道
    if args.list_channels:
        print("[INFO] 已配置的通道映射:")
        if CHANNEL_MAP:
            for ch, name in CHANNEL_MAP.items():
                print(f"  通道{ch}: {name}")
        else:
            print("  未配置通道映射，使用数字通道号")
        return
    
    # 解析时间
    if args.time:
        try:
            capture_time = parse_time(args.time)
        except ValueError as e:
            print(f"[ERROR] {e}")
            print("[INFO] 支持的时间格式:")
            print("  - \"2025-01-15 14:30:00\"")
            print("  - \"2025-01-15 14:30\"")
            print("  - \"2025-01-15\"")
            print("  - \"20250115143000\"")
            sys.exit(1)
    else:
        capture_time = datetime.now()
        print(f"[INFO] 未指定时间，使用当前时间: {capture_time}")
    
    # 执行截图
    success = take_screenshot(args.channel, capture_time, args.output)
    
    # 返回退出码
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()

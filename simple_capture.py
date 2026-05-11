#!/usr/bin/env python3
"""
简化版截图工具 - 使用FFmpeg命令行
不需要安装OpenCV，只需要FFmpeg
"""
import os
import sys
import argparse
import subprocess
from datetime import datetime
from config import NVR_CONFIG, OUTPUT_CONFIG, CHANNEL_MAP


def generate_rtsp_url(ip, port, username, password, channel):
    """生成海康设备的RTSP URL"""
    stream_id = f"{channel}01"
    return f"rtsp://{username}:{password}@{ip}:{port}/Streaming/Channels/{stream_id}"


def capture_with_ffmpeg(rtsp_url, output_path, duration=2):
    """
    使用FFmpeg截图
    
    Args:
        rtsp_url: RTSP流地址
        output_path: 输出图片路径
        duration: 读取流的时间（秒）
    Returns:
        bool: 是否成功
    """
    try:
        # 检查本地是否有ffmpeg
        script_dir = os.path.dirname(os.path.abspath(__file__))
        local_ffmpeg = os.path.join(script_dir, 'ffmpeg')
        
        if os.path.exists(local_ffmpeg):
            ffmpeg_cmd = local_ffmpeg
        else:
            ffmpeg_cmd = 'ffmpeg'
        
        # 构建ffmpeg命令
        cmd = [
            ffmpeg_cmd,
            '-y',                    # 覆盖输出文件
            '-rtsp_transport', 'tcp', # 使用TCP传输（更稳定）
            '-i', rtsp_url,          # 输入RTSP流
            '-ss', '00:00:01',       # 跳过前1秒（让画面稳定）
            '-vframes', '1',         # 只截取一帧
            '-q:v', '2',             # 图片质量（2-31，越小越好）
            output_path
        ]
        
        print(f"[INFO] 执行命令: {' '.join(cmd)}")
        print(f"[INFO] 正在连接RTSP流，请等待{duration}秒...")
        
        # 运行ffmpeg
        result = subprocess.run(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=30
        )
        
        if result.returncode == 0 and os.path.exists(output_path):
            file_size = os.path.getsize(output_path)
            if file_size > 1000:  # 文件大于1KB才算成功
                print(f"[SUCCESS] 截图已保存: {output_path}")
                print(f"[INFO] 文件大小: {file_size / 1024:.1f} KB")
                return True
        
        # 失败
        error_msg = result.stderr.decode('utf-8', errors='ignore')
        print(f"[ERROR] FFmpeg执行失败")
        if "401 Unauthorized" in error_msg:
            print("[ERROR] 认证失败，请检查用户名密码")
        elif "404" in error_msg:
            print("[ERROR] 通道不存在，请检查通道号")
        elif "Connection refused" in error_msg:
            print("[ERROR] 连接被拒绝，请检查RTSP端口554是否开启")
        else:
            print(f"[DEBUG] 错误信息: {error_msg[:200]}")
        
        return False
        
    except subprocess.TimeoutExpired:
        print("[ERROR] 超时：FFmpeg执行超过30秒")
        return False
    except FileNotFoundError:
        print("[ERROR] 未找到FFmpeg")
        print("[INFO] 请先安装FFmpeg:")
        print("  macOS: brew install ffmpeg")
        print("  Linux: sudo apt-get install ffmpeg")
        return False
    except Exception as e:
        print(f"[ERROR] 发生异常: {e}")
        return False


def generate_filename(channel, timestamp=None):
    """生成截图文件名"""
    template = OUTPUT_CONFIG.get("filename_template", "camera_{channel}_{datetime}.jpg")
    channel_name = CHANNEL_MAP.get(channel, f"{channel:02d}")
    
    if timestamp is None:
        timestamp = datetime.now()
    
    return template.format(
        channel=channel_name,
        datetime=timestamp.strftime("%Y%m%d_%H%M%S")
    )


def main():
    parser = argparse.ArgumentParser(
        description='海康监控截图工具 (简化版)',
        epilog='''示例:
  python3 simple_capture.py --channel 1
  python3 simple_capture.py --channel 2 --output ./my_screenshot.jpg
        '''
    )
    
    parser.add_argument(
        '-c', '--channel',
        type=int,
        required=True,
        help='摄像头通道号（从1开始）'
    )
    
    parser.add_argument(
        '-o', '--output',
        type=str,
        default=None,
        help='输出文件路径（默认自动生成）'
    )
    
    parser.add_argument(
        '-t', '--time',
        type=str,
        default=None,
        help='时间标记（用于文件命名，格式: YYYY-MM-DD_HHMMSS）'
    )
    
    args = parser.parse_args()
    
    # 确定输出路径
    if args.output:
        output_path = args.output
    else:
        save_dir = OUTPUT_CONFIG.get("save_dir", "./screenshots")
        os.makedirs(save_dir, exist_ok=True)
        
        # 如果有时间参数，使用它作为文件名
        if args.time:
            # 解析时间参数
            try:
                # 支持格式: 2025-01-15_143000 或 2025-01-15 14:30:00
                time_str = args.time.replace(' ', '_').replace(':', '')
                if '_' in time_str:
                    date_part, time_part = time_str.split('_')
                    if len(time_part) == 4:  # 1430 -> 143000
                        time_part = time_part + '00'
                    formatted_time = f"{date_part}_{time_part}"
                else:
                    formatted_time = time_str
                
                channel_name = CHANNEL_MAP.get(args.channel, f"{args.channel:02d}")
                filename = f"camera_{channel_name}_{formatted_time}.jpg"
            except:
                # 如果解析失败，使用当前时间
                filename = generate_filename(args.channel)
        else:
            filename = generate_filename(args.channel)
        
        output_path = os.path.join(save_dir, filename)
    
    # 生成RTSP URL
    rtsp_url = generate_rtsp_url(
        NVR_CONFIG['ip'],
        554,  # RTSP默认端口
        NVR_CONFIG['username'],
        NVR_CONFIG['password'],
        args.channel
    )
    
    print("=" * 60)
    print("海康监控截图工具 (简化版)")
    print("=" * 60)
    print(f"\nNVR: {NVR_CONFIG['ip']}")
    print(f"通道: {args.channel}")
    if args.time:
        print(f"时间标记: {args.time}")
    print(f"RTSP: {rtsp_url}")
    print(f"输出: {output_path}")
    print()
    
    # 执行截图
    success = capture_with_ffmpeg(rtsp_url, output_path)
    
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()

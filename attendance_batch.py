#!/usr/bin/env python3
"""
考勤批量截图工具 - 简化版
适合Windows环境，支持批量处理Excel/CSV考勤记录
"""
import os
import sys
import csv
import time
import subprocess
from datetime import datetime, timedelta
from pathlib import Path
import argparse


def generate_rtsp_url(ip, port, username, password, channel):
    """生成RTSP URL"""
    stream_id = f"{channel}01"
    return f"rtsp://{username}:{password}@{ip}:{port}/Streaming/Channels/{stream_id}"


def capture_with_ffmpeg(ffmpeg_path, rtsp_url, output_path, timestamp=None):
    """使用FFmpeg截图"""
    try:
        cmd = [
            ffmpeg_path,
            '-y',
            '-rtsp_transport', 'tcp',
            '-i', rtsp_url,
            '-ss', '00:00:01',
            '-vframes', '1',
            '-q:v', '2',
            output_path
        ]
        
        result = subprocess.run(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=30
        )
        
        if result.returncode == 0 and os.path.exists(output_path):
            size = os.path.getsize(output_path)
            if size > 1000:
                return True
        return False
    except:
        return False


def process_attendance_records(config):
    """处理考勤记录"""
    records_file = config['records_file']
    output_dir = config['output_dir']
    
    # 创建输出目录
    os.makedirs(output_dir, exist_ok=True)
    
    # 读取记录
    records = []
    try:
        with open(records_file, 'r', encoding='utf-8-sig') as f:
            reader = csv.DictReader(f)
            for row in reader:
                records.append(row)
    except Exception as e:
        print(f"[ERROR] 读取文件失败: {e}")
        return
    
    print(f"[INFO] 共 {len(records)} 条考勤记录待处理\n")
    
    # 处理每条记录
    success_count = 0
    for i, record in enumerate(records, 1):
        try:
            name = record.get('姓名', record.get('name', f'人员{i}'))
            emp_id = record.get('工号', record.get('id', ''))
            channel = int(record.get('通道', record.get('channel', 1)))
            dt_str = record.get('时间', record.get('datetime', ''))
            
            print(f"[{i}/{len(records)}] {name} ({emp_id}) - {dt_str} 通道{channel}")
            
            # 生成文件名
            dt = datetime.strptime(dt_str, '%Y-%m-%d %H:%M:%S')
            safe_name = name.replace(' ', '_').replace('/', '_')
            filename = f"{safe_name}_{emp_id}_{dt.strftime('%Y%m%d_%H%M%S')}_ch{channel}.jpg"
            output_path = os.path.join(output_dir, filename)
            
            # 生成RTSP URL
            rtsp_url = generate_rtsp_url(
                config['nvr_ip'],
                554,
                config['username'],
                config['password'],
                channel
            )
            
            # 截图
            if capture_with_ffmpeg(config['ffmpeg_path'], rtsp_url, output_path, dt):
                print(f"      ✓ 截图成功: {filename}")
                success_count += 1
            else:
                print(f"      ✗ 截图失败")
            
            # 防止请求过快
            time.sleep(0.5)
            
        except Exception as e:
            print(f"      ✗ 错误: {e}")
    
    print(f"\n[SUCCESS] 处理完成！成功: {success_count}/{len(records)}")
    print(f"[INFO] 截图保存位置: {output_dir}")


def create_sample_csv():
    """创建示例CSV文件"""
    sample_data = """姓名,工号,通道,时间
张三,1001,1,2025-01-15 08:30:00
李四,1002,2,2025-01-15 12:00:00
王五,1003,1,2025-01-15 18:30:00
"""
    with open('attendance_sample.csv', 'w', encoding='utf-8') as f:
        f.write(sample_data.strip())
    print("[INFO] 已创建示例文件: attendance_sample.csv")


def main():
    parser = argparse.ArgumentParser(
        description='考勤批量截图工具 - 简化版',
        epilog='''
使用示例:
  # 批量处理
  python attendance_batch.py --records attendance.csv --ip 172.17.0.23 -u admin -p toefl121
  
  # 生成示例文件
  python attendance_batch.py --sample
        '''
    )
    
    parser.add_argument('--records', help='CSV考勤记录文件路径')
    parser.add_argument('--ip', required=True, help='NVR IP地址')
    parser.add_argument('-u', '--username', required=True, help='用户名')
    parser.add_argument('-p', '--password', required=True, help='密码')
    parser.add_argument('-o', '--output', default='./attendance_screenshots/', help='输出目录')
    parser.add_argument('--ffmpeg', default='ffmpeg.exe', help='FFmpeg路径')
    parser.add_argument('--sample', action='store_true', help='生成示例CSV文件')
    
    args = parser.parse_args()
    
    if args.sample:
        create_sample_csv()
        return
    
    if not args.records:
        print("[ERROR] 请指定 --records CSV文件，或使用 --sample 生成示例")
        sys.exit(1)
    
    config = {
        'records_file': args.records,
        'nvr_ip': args.ip,
        'username': args.username,
        'password': args.password,
        'output_dir': args.output,
        'ffmpeg_path': args.ffmpeg
    }
    
    print("=" * 60)
    print("考勤批量截图工具")
    print("=" * 60)
    print(f"NVR: {config['nvr_ip']}")
    print(f"用户名: {config['username']}")
    print(f"输出: {config['output_dir']}")
    print("=" * 60 + "\n")
    
    process_attendance_records(config)


if __name__ == '__main__':
    main()

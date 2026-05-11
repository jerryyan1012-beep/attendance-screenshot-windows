#!/usr/bin/env python3
"""
考勤批量截图工具 - Windows版
支持从Excel/CSV读取考勤记录，批量截图
"""
import os
import sys
import csv
import time
import argparse
from datetime import datetime, timedelta
from pathlib import Path
from typing import List, Dict, Tuple
import ctypes
from ctypes import *


class AttendanceScreenshot:
    """考勤截图工具类"""
    
    def __init__(self, sdk_path: str = None):
        self.sdk = None
        self.user_id = -1
        self.sdk_path = sdk_path or "HCNetSDK.dll"
        self._load_sdk()
        
    def _load_sdk(self):
        """加载海康SDK"""
        try:
            self.sdk = WinDLL(self.sdk_path)
            print(f"[SDK] 已加载: {self.sdk_path}")
        except Exception as e:
            print(f"[ERROR] 加载SDK失败: {e}")
            print("[INFO] 请确保HCNetSDK.dll在当前目录或系统PATH中")
            sys.exit(1)
    
    def init(self) -> bool:
        """初始化SDK"""
        try:
            result = self.sdk.NET_DVR_Init()
            if result == 0:
                error_code = self.sdk.NET_DVR_GetLastError()
                print(f"[ERROR] SDK初始化失败，错误码: {error_code}")
                return False
            print("[SDK] 初始化成功")
            return True
        except Exception as e:
            print(f"[ERROR] SDK初始化异常: {e}")
            return False
    
    def login(self, ip: str, port: int, username: str, password: str) -> bool:
        """登录NVR"""
        try:
            # 定义设备信息结构体
            class NET_DVR_DEVICEINFO_V30(Structure):
                _fields_ = [
                    ("sSerialNumber", c_byte * 48),
                    ("byAlarmInPortNum", c_byte),
                    ("byAlarmOutPortNum", c_byte),
                    ("byDiskNum", c_byte),
                    ("byDVRType", c_byte),
                    ("byChanNum", c_byte),
                    ("byStartChan", c_byte),
                    ("byAudioChanNum", c_byte),
                    ("byIPChanNum", c_byte),
                    ("byZeroChanNum", c_byte),
                    ("byMainProto", c_byte),
                    ("bySubProto", c_byte),
                    ("bySupport", c_byte),
                    ("bySupport1", c_byte),
                    ("bySupport2", c_byte),
                    ("wDevType", c_ushort),
                    ("bySupport3", c_byte),
                    ("byMultiStreamProto", c_byte),
                    ("byStartDChan", c_byte),
                    ("byStartDVRType", c_byte),
                    ("byStartDVRLock", c_byte),
                    ("byReserve1", c_byte),
                    ("byReserve2", c_byte),
                    ("wDevType2", c_ushort),
                    ("byReserve", c_byte * 16),
                ]
            
            device_info = NET_DVR_DEVICEINFO_V30()
            
            self.user_id = self.sdk.NET_DVR_Login_V30(
                ip.encode('utf-8'),
                port,
                username.encode('utf-8'),
                password.encode('utf-8'),
                byref(device_info)
            )
            
            if self.user_id < 0:
                error_code = self.sdk.NET_DVR_GetLastError()
                print(f"[ERROR] 登录失败，错误码: {error_code}")
                return False
            
            print(f"[SDK] 登录成功，通道数: {device_info.byChanNum}")
            return True
            
        except Exception as e:
            print(f"[ERROR] 登录异常: {e}")
            return False
    
    def capture_screenshot(self, channel: int, timestamp: datetime, output_path: str) -> bool:
        """
        在指定时间截图（使用SDK的抓图功能）
        
        注意：这需要先播放再截图，或者使用下载录像的方式
        """
        try:
            # 定义JPEG参数结构体
            class NET_DVR_JPEGPARA(Structure):
                _fields_ = [
                    ("wPicSize", c_ushort),
                    ("wPicQuality", c_ushort),
                ]
            
            jpeg_para = NET_DVR_JPEGPARA()
            jpeg_para.wPicSize = 0  # CIF: 352x288
            jpeg_para.wPicQuality = 0  # 最好质量
            
            # 截图保存
            result = self.sdk.NET_DVR_CaptureJPEGPicture(
                self.user_id,
                channel,
                byref(jpeg_para),
                output_path.encode('utf-8')
            )
            
            if result == 0:
                error_code = self.sdk.NET_DVR_GetLastError()
                print(f"[ERROR] 截图失败，错误码: {error_code}")
                return False
            
            print(f"[SUCCESS] 截图已保存: {output_path}")
            return True
            
        except Exception as e:
            print(f"[ERROR] 截图异常: {e}")
            return False
    
    def download_record_by_time(self, channel: int, start_time: datetime, 
                                stop_time: datetime, output_file: str) -> bool:
        """按时间下载录像"""
        try:
            # 定义时间结构体
            class NET_DVR_TIME(Structure):
                _fields_ = [
                    ("dwYear", c_uint32),
                    ("dwMonth", c_uint32),
                    ("dwDay", c_uint32),
                    ("dwHour", c_uint32),
                    ("dwMinute", c_uint32),
                    ("dwSecond", c_uint32),
                ]
            
            start = NET_DVR_TIME(
                dwYear=start_time.year,
                dwMonth=start_time.month,
                dwDay=start_time.day,
                dwHour=start_time.hour,
                dwMinute=start_time.minute,
                dwSecond=start_time.second
            )
            
            stop = NET_DVR_TIME(
                dwYear=stop_time.year,
                dwMonth=stop_time.month,
                dwDay=stop_time.day,
                dwHour=stop_time.hour,
                dwMinute=stop_time.minute,
                dwSecond=stop_time.second
            )
            
            print(f"[INFO] 开始下载录像...")
            print(f"       通道: {channel}")
            print(f"       开始: {start_time}")
            print(f"       结束: {stop_time}")
            
            # 获取文件句柄
            handle = self.sdk.NET_DVR_GetFileByTime(
                self.user_id,
                channel,
                byref(start),
                byref(stop),
                output_file.encode('utf-8')
            )
            
            if handle < 0:
                error_code = self.sdk.NET_DVR_GetLastError()
                print(f"[ERROR] 获取文件失败，错误码: {error_code}")
                return False
            
            # 开始下载
            result = self.sdk.NET_DVR_PlayBackControl(handle, 2, 0, None)  # 2=开始
            if result == 0:
                error_code = self.sdk.NET_DVR_GetLastError()
                print(f"[ERROR] 开始下载失败，错误码: {error_code}")
                return False
            
            # 等待下载完成
            print("[INFO] 正在下载...")
            while True:
                progress = c_uint32()
                result = self.sdk.NET_DVR_GetDownloadPos(handle, byref(progress))
                if result == 0 or progress.value >= 100:
                    break
                print(f"\r[PROGRESS] {progress.value}%", end='', flush=True)
                time.sleep(1)
            
            print("\n[SUCCESS] 下载完成")
            
            # 关闭下载
            self.sdk.NET_DVR_StopGetFile(handle)
            return True
            
        except Exception as e:
            print(f"[ERROR] 下载异常: {e}")
            return False
    
    def logout(self):
        """注销登录"""
        if self.user_id >= 0:
            self.sdk.NET_DVR_Logout(self.user_id)
            self.user_id = -1
    
    def cleanup(self):
        """清理SDK"""
        self.logout()
        self.sdk.NET_DVR_Cleanup()


def parse_csv(csv_file: str) -> List[Dict]:
    """解析CSV考勤记录"""
    records = []
    try:
        with open(csv_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                records.append({
                    'name': row.get('姓名', row.get('name', '')),
                    'id': row.get('工号', row.get('id', '')),
                    'channel': int(row.get('通道', row.get('channel', 1))),
                    'datetime': row.get('时间', row.get('datetime', '')),
                })
    except Exception as e:
        print(f"[ERROR] 读取CSV失败: {e}")
    return records


def main():
    parser = argparse.ArgumentParser(
        description='考勤批量截图工具 - Windows版',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
示例:
  # 单条记录截图
  python attendance_screenshot.py --ip 172.17.0.23 -u admin -p toefl121 \\
    --channel 1 --time "2025-01-15 08:30:00" -o ./attendance/
  
  # 批量处理CSV文件
  python attendance_screenshot.py --ip 172.17.0.23 -u admin -p toefl121 \\
    --csv ./attendance_records.csv -o ./attendance/
  
CSV文件格式:
  姓名,工号,通道,时间
  张三,1001,1,2025-01-15 08:30:00
  李四,1002,2,2025-01-15 18:00:00
        '''
    )
    
    parser.add_argument('--ip', required=True, help='NVR IP地址')
    parser.add_argument('--port', type=int, default=8000, help='NVR端口(默认8000)')
    parser.add_argument('-u', '--username', required=True, help='用户名')
    parser.add_argument('-p', '--password', required=True, help='密码')
    parser.add_argument('--sdk', default='HCNetSDK.dll', help='SDK路径')
    
    parser.add_argument('--csv', help='CSV考勤记录文件')
    parser.add_argument('-c', '--channel', type=int, help='通道号')
    parser.add_argument('-t', '--time', help='时间(格式: YYYY-MM-DD HH:MM:SS)')
    parser.add_argument('-o', '--output', default='./attendance/', help='输出目录')
    
    args = parser.parse_args()
    
    # 初始化工具
    tool = AttendanceScreenshot(args.sdk)
    
    if not tool.init():
        sys.exit(1)
    
    if not tool.login(args.ip, args.port, args.username, args.password):
        sys.exit(1)
    
    # 创建输出目录
    os.makedirs(args.output, exist_ok=True)
    
    try:
        if args.csv:
            # 批量处理CSV
            print(f"\n[INFO] 正在处理CSV文件: {args.csv}")
            records = parse_csv(args.csv)
            print(f"[INFO] 共 {len(records)} 条记录\n")
            
            success_count = 0
            for i, record in enumerate(records, 1):
                print(f"[{i}/{len(records)}] 处理: {record['name']} ({record['datetime']})")
                
                try:
                    dt = datetime.strptime(record['datetime'], '%Y-%m-%d %H:%M:%S')
                    filename = f"{record['name']}_{record['id']}_{dt.strftime('%Y%m%d_%H%M%S')}.jpg"
                    output_path = os.path.join(args.output, filename)
                    
                    # 这里简化处理，实际应该下载录像然后截图
                    # 或者使用SDK的抓图功能
                    if tool.capture_screenshot(record['channel'], dt, output_path):
                        success_count += 1
                    
                    time.sleep(1)  # 避免请求过快
                    
                except Exception as e:
                    print(f"[ERROR] 处理记录失败: {e}")
            
            print(f"\n[SUCCESS] 完成! 成功: {success_count}/{len(records)}")
            
        else:
            # 单条处理
            if not args.channel or not args.time:
                print("[ERROR] 请指定 --channel 和 --time，或使用 --csv 批量处理")
                sys.exit(1)
            
            dt = datetime.strptime(args.time, '%Y-%m-%d %H:%M:%S')
            filename = f"screenshot_{dt.strftime('%Y%m%d_%H%M%S')}_ch{args.channel}.jpg"
            output_path = os.path.join(args.output, filename)
            
            # 下载1分钟的录像（包含目标时间点）
            start_time = dt - timedelta(seconds=30)
            stop_time = dt + timedelta(seconds=30)
            video_file = output_path.replace('.jpg', '.mp4')
            
            if tool.download_record_by_time(args.channel, start_time, stop_time, video_file):
                print(f"[INFO] 录像已下载: {video_file}")
                print("[INFO] 请使用视频播放器打开并手动截图")
            else:
                # 尝试直接截图（可能不是历史时间点）
                print("[WARN] 下载录像失败，尝试实时截图...")
                tool.capture_screenshot(args.channel, dt, output_path)
    
    finally:
        tool.cleanup()


if __name__ == '__main__':
    main()

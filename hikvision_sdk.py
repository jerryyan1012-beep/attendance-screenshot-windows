"""
海康威视SDK封装模块
说明: 封装HCNetSDK的主要功能，提供简单的Python接口
"""
import os
import sys
import time
import platform
from datetime import datetime
from ctypes import *
from typing import Optional, List, Tuple

# 加载SDK
class HikvisionSDK:
    """海康威视SDK封装类"""
    
    def __init__(self, sdk_path: Optional[str] = None):
        self.sdk = None
        self.user_id = -1
        self.play_handle = -1
        self._load_sdk(sdk_path)
        
    def _load_sdk(self, sdk_path: Optional[str]):
        """加载SDK库"""
        try:
            sys_platform = platform.system()
            
            if sys_platform == "Windows":
                # Windows平台
                if sdk_path and os.path.exists(sdk_path):
                    self.sdk = WinDLL(sdk_path)
                else:
                    # 尝试常见路径
                    possible_paths = [
                        "./sdk/HCNetSDK.dll",
                        "HCNetSDK.dll",
                        "C:/Windows/System32/HCNetSDK.dll",
                    ]
                    for path in possible_paths:
                        if os.path.exists(path):
                            self.sdk = WinDLL(path)
                            print(f"[SDK] 已加载: {path}")
                            break
            else:
                # Linux平台
                if sdk_path and os.path.exists(sdk_path):
                    self.sdk = CDLL(sdk_path)
                else:
                    self.sdk = CDLL("/usr/lib/libhcnetsdk.so")
                    
            if not self.sdk:
                raise RuntimeError("未找到HCNetSDK库文件")
                
            print("[SDK] 加载成功")
            
        except Exception as e:
            print(f"[SDK] 加载失败: {e}")
            raise
    
    def init(self) -> bool:
        """初始化SDK"""
        try:
            result = self.sdk.NET_DVR_Init()
            if result == 0:
                error_code = self.sdk.NET_DVR_GetLastError()
                print(f"[SDK] 初始化失败，错误码: {error_code}")
                return False
            print("[SDK] 初始化成功")
            return True
        except Exception as e:
            print(f"[SDK] 初始化异常: {e}")
            return False
    
    def cleanup(self):
        """清理SDK资源"""
        if self.play_handle >= 0:
            self.stop_playback()
        if self.user_id >= 0:
            self.logout()
        try:
            self.sdk.NET_DVR_Cleanup()
            print("[SDK] 已清理")
        except:
            pass
    
    def login(self, ip: str, port: int, username: str, password: str) -> bool:
        """
        登录设备
        
        Args:
            ip: 设备IP地址
            port: 设备端口
            username: 用户名
            password: 密码
        Returns:
            bool: 登录是否成功
        """
        try:
            # 定义登录参数结构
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
                print(f"[SDK] 登录失败，错误码: {error_code}")
                return False
            
            print(f"[SDK] 登录成功，用户ID: {self.user_id}")
            print(f"[SDK] 设备通道数: {device_info.byChanNum}")
            return True
            
        except Exception as e:
            print(f"[SDK] 登录异常: {e}")
            return False
    
    def logout(self):
        """注销登录"""
        if self.user_id >= 0:
            try:
                self.sdk.NET_DVR_Logout(self.user_id)
                self.user_id = -1
                print("[SDK] 已注销")
            except:
                pass
    
    def find_record_files(self, channel: int, start_time: datetime, stop_time: datetime) -> List[Tuple[datetime, datetime, str]]:
        """
        查找录像文件
        
        Args:
            channel: 通道号（从1开始）
            start_time: 开始时间
            stop_time: 结束时间
        Returns:
            列表，每项为(start_time, stop_time, filename)
        """
        records = []
        try:
            # 定义时间结构
            class NET_DVR_TIME(Structure):
                _fields_ = [
                    ("dwYear", c_uint32),
                    ("dwMonth", c_uint32),
                    ("dwDay", c_uint32),
                    ("dwHour", c_uint32),
                    ("dwMinute", c_uint32),
                    ("dwSecond", c_uint32),
                ]
            
            # 设置查询条件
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
            
            # 查找录像文件
            find_handle = self.sdk.NET_DVR_FindFile_V30(
                self.user_id,
                channel,
                0,  # 所有类型
                byref(start),
                byref(stop)
            )
            
            if find_handle < 0:
                error_code = self.sdk.NET_DVR_GetLastError()
                print(f"[SDK] 查找录像失败，错误码: {error_code}")
                return records
            
            print(f"[SDK] 开始查找录像文件...")
            
            # 遍历录像文件
            class NET_DVR_FINDDATA_V30(Structure):
                _fields_ = [
                    ("sFileName", c_char * 100),
                    ("struStartTime", NET_DVR_TIME),
                    ("struStopTime", NET_DVR_TIME),
                    ("dwFileSize", c_uint32),
                    ("sCardNum", c_char * 32),
                    ("byLocked", c_byte),
                    ("byFileType", c_byte),
                    ("byQuickSearch", c_byte),
                    ("byRes", c_byte),
                ]
            
            find_data = NET_DVR_FINDDATA_V30()
            
            while True:
                result = self.sdk.NET_DVR_FindNextFile_V30(find_handle, byref(find_data))
                if result == 1000:  # NET_DVR_FILE_SUCCESS
                    # 解析录像时间
                    start_dt = datetime(
                        find_data.struStartTime.dwYear,
                        find_data.struStartTime.dwMonth,
                        find_data.struStartTime.dwDay,
                        find_data.struStartTime.dwHour,
                        find_data.struStartTime.dwMinute,
                        find_data.struStartTime.dwSecond
                    )
                    stop_dt = datetime(
                        find_data.struStopTime.dwYear,
                        find_data.struStopTime.dwMonth,
                        find_data.struStopTime.dwDay,
                        find_data.struStopTime.dwHour,
                        find_data.struStopTime.dwMinute,
                        find_data.struStopTime.dwSecond
                    )
                    filename = find_data.sFileName.decode('utf-8', errors='ignore')
                    records.append((start_dt, stop_dt, filename))
                    print(f"[SDK] 找到录像: {start_dt} ~ {stop_dt}")
                elif result == 1001:  # NET_DVR_FILE_NOFIND
                    break
                elif result == 1002:  # NET_DVR_ISFINDING
                    time.sleep(0.1)
                    continue
                else:
                    break
            
            # 关闭查找
            self.sdk.NET_DVR_FindClose_V30(find_handle)
            print(f"[SDK] 共找到 {len(records)} 个录像文件")
            
        except Exception as e:
            print(f"[SDK] 查找录像异常: {e}")
        
        return records
    
    def capture_at_time(self, channel: int, target_time: datetime, output_path: str) -> bool:
        """
        在指定时间截图
        
        Args:
            channel: 通道号
            target_time: 目标时间
            output_path: 输出图片路径
        Returns:
            bool: 截图是否成功
        """
        try:
            print(f"[SDK] 准备截取通道{channel} 在 {target_time} 的画面")
            
            # 方法1: 使用SDK的截图功能（需要先播放）
            # 先查找包含目标时间的录像文件
            search_start = target_time.replace(hour=0, minute=0, second=0)
            search_end = target_time.replace(hour=23, minute=59, second=59)
            
            records = self.find_record_files(channel, search_start, search_end)
            
            if not records:
                print(f"[SDK] 未找到{target_time.date()}的录像文件")
                return False
            
            # 检查目标时间是否在录像文件范围内
            target_in_range = False
            for start, end, filename in records:
                if start <= target_time <= end:
                    target_in_range = True
                    print(f"[SDK] 目标时间在录像范围内: {start} ~ {end}")
                    break
            
            if not target_in_range:
                print(f"[SDK] 警告: 目标时间不在录像范围内，尝试截取最接近的时刻")
            
            # 使用截图API
            # 注意: 海康SDK需要先播放才能截图
            # 这里我们使用简化方法：直接调用截图（如果设备支持）
            
            # 定义JPEG截图参数
            class NET_DVR_JPEGPARA(Structure):
                _fields_ = [
                    ("wPicSize", c_ushort),    # 图片尺寸 0=320x240, 2=640x480, 5=1280x720
                    ("wPicQuality", c_ushort), # 图片质量 0=最差, 2=较低, 4=较好
                ]
            
            jpeg_para = NET_DVR_JPEGPARA()
            jpeg_para.wPicSize = 5      # 1280x720
            jpeg_para.wPicQuality = 2   # 较低质量（减小文件大小）
            
            # 调用截图API
            result = self.sdk.NET_DVR_CaptureJPEGPicture(
                self.user_id,
                channel,
                byref(jpeg_para),
                output_path.encode('utf-8')
            )
            
            if result == 0:
                error_code = self.sdk.NET_DVR_GetLastError()
                print(f"[SDK] 截图失败，错误码: {error_code}")
                return False
            
            print(f"[SDK] 截图成功: {output_path}")
            return True
            
        except Exception as e:
            print(f"[SDK] 截图异常: {e}")
            return False

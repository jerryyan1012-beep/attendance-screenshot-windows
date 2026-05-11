#!/usr/bin/env python3
"""
配置测试脚本 - 验证NVR配置是否正确
"""
import socket
import sys
from config import NVR_CONFIG, CHANNEL_MAP, OUTPUT_CONFIG


def test_network_connectivity(ip, port, timeout=3):
    """测试网络连通性"""
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(timeout)
        result = sock.connect_ex((ip, port))
        sock.close()
        return result == 0
    except Exception as e:
        return False


def main():
    print("=" * 60)
    print("海康监控截图工具 - 配置测试")
    print("=" * 60)
    
    # 显示当前配置
    print("\n📋 当前配置:")
    print(f"  NVR IP: {NVR_CONFIG['ip']}")
    print(f"  用户名: {NVR_CONFIG['username']}")
    print(f"  密码: {'*' * len(NVR_CONFIG['password'])}")
    
    if CHANNEL_MAP:
        print("\n📹 通道映射:")
        for ch, name in CHANNEL_MAP.items():
            print(f"  通道{ch}: {name}")
    else:
        print("\n📹 通道映射: 未配置（使用数字通道号）")
    
    print(f"\n💾 截图保存: {OUTPUT_CONFIG['save_dir']}")
    
    # 测试网络连接
    print("\n🔍 网络测试:")
    
    # 测试RTSP端口 (554)
    rtsp_port = 554
    rtsp_ok = test_network_connectivity(NVR_CONFIG['ip'], rtsp_port)
    if rtsp_ok:
        print(f"  ✅ RTSP端口 {rtsp_port}: 可连接")
    else:
        print(f"  ❌ RTSP端口 {rtsp_port}: 无法连接")
        print(f"     请检查:")
        print(f"     1. NVR IP地址是否正确")
        print(f"     2. 网络是否连通 (ping {NVR_CONFIG['ip']})")
        print(f"     3. NVR的RTSP服务是否开启 (端口554)")
    
    # 测试SDK端口 (8000)
    sdk_port = NVR_CONFIG['port']
    sdk_ok = test_network_connectivity(NVR_CONFIG['ip'], sdk_port)
    if sdk_ok:
        print(f"  ✅ SDK端口 {sdk_port}: 可连接")
    else:
        print(f"  ⚠️  SDK端口 {sdk_port}: 无法连接 (仅Windows/Linux需要)")
    
    print("\n" + "=" * 60)
    print("💡 使用说明:")
    print("=" * 60)
    print(f"\n1. RTSP截图 (推荐macOS使用):")
    print(f"   python3 rtsp_capture.py --channel 1")
    print(f"   \n   生成的RTSP地址:")
    rtsp_url = f"rtsp://{NVR_CONFIG['username']}:{NVR_CONFIG['password']}@{NVR_CONFIG['ip']}:554/Streaming/Channels/101"
    print(f"   {rtsp_url}")
    
    print(f"\n2. 如需要安装OpenCV:")
    print(f"   pip3 install opencv-python")
    
    print("\n" + "=" * 60)


if __name__ == "__main__":
    main()

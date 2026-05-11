#!/usr/bin/env python3
"""
Windows EXE 打包脚本
使用PyInstaller将考勤截图工具打包成单独可执行文件
"""
import os
import sys
import shutil
import subprocess
from pathlib import Path


def clean_build():
    """清理旧的打包文件"""
    dirs_to_remove = ['build', 'dist', '__pycache__', '*.spec']
    for pattern in dirs_to_remove:
        for path in Path('.').glob(pattern):
            if path.is_dir():
                shutil.rmtree(path, ignore_errors=True)
                print(f"[删除目录] {path}")
            elif path.is_file():
                path.unlink()
                print(f"[删除文件] {path}")


def download_ffmpeg():
    """下载FFmpeg到打包目录"""
    ffmpeg_dir = Path('ffmpeg_windows')
    ffmpeg_exe = ffmpeg_dir / 'ffmpeg.exe'
    
    if ffmpeg_exe.exists():
        print("[FFmpeg] 已存在，跳过下载")
        return str(ffmpeg_exe)
    
    print("[FFmpeg] 请手动下载 ffmpeg.exe")
    print("        下载地址: https://github.com/BtbN/FFmpeg-Builds/releases")
    print("        下载后将 ffmpeg.exe 放到 ffmpeg_windows/ 目录")
    print()
    
    # 创建目录
    ffmpeg_dir.mkdir(exist_ok=True)
    
    return None


def build_exe():
    """使用PyInstaller打包"""
    
    # 确认PyInstaller安装
    try:
        subprocess.run(['pyinstaller', '--version'], check=True, capture_output=True)
    except FileNotFoundError:
        print("[ERROR] 未找到PyInstaller")
        print("        请先安装: pip install pyinstaller")
        return False
    
    # 打包配置
    cmd = [
        'pyinstaller',
        '--onefile',                    # 单文件
        '--windowed',                   # 无控制台窗口（GUI版可选）
        '--name', '考勤批量截图工具',
        '--add-data', 'ffmpeg_windows/ffmpeg.exe;ffmpeg_windows',  # 包含FFmpeg
        '--icon', 'NONE',               # 可添加图标
        '--clean',                      # 清理缓存
        'attendance_batch.py'
    ]
    
    print("[PyInstaller] 开始打包...")
    print(f"              命令: {' '.join(cmd)}")
    print()
    
    try:
        result = subprocess.run(cmd, check=True)
        print("\n[SUCCESS] 打包完成!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"\n[ERROR] 打包失败: {e}")
        return False


def create_distribution():
    """创建发布包"""
    dist_dir = Path('dist')
    release_dir = Path('release') / '考勤截图工具'
    
    if not dist_dir.exists():
        print("[ERROR] dist目录不存在，请先执行打包")
        return
    
    # 清理旧的发布包
    if release_dir.exists():
        shutil.rmtree(release_dir)
    
    # 创建目录结构
    release_dir.mkdir(parents=True)
    (release_dir / '考勤记录示例').mkdir()
    (release_dir / '截图输出').mkdir()
    
    # 复制EXE文件
    exe_source = dist_dir / '考勤批量截图工具.exe'
    exe_target = release_dir / '考勤批量截图工具.exe'
    
    if exe_source.exists():
        shutil.copy2(exe_source, exe_target)
        print(f"[复制] {exe_target}")
    else:
        # 尝试找英文名称
        exe_source = dist_dir / 'attendance_batch.exe'
        if exe_source.exists():
            shutil.copy2(exe_source, exe_target)
            print(f"[复制] {exe_target}")
    
    # 创建示例CSV
    sample_csv = release_dir / '考勤记录示例' / 'example.csv'
    sample_csv.write_text('''姓名,工号,通道,时间
张三,1001,1,2025-01-15 08:30:00
李四,1002,2,2025-01-15 12:00:00
王五,1003,3,2025-01-15 18:30:00
'''.strip(), encoding='utf-8')
    print(f"[创建] {sample_csv}")
    
    # 创建使用说明
    readme = release_dir / '使用说明.txt'
    readme.write_text('''考勤批量截图工具 - 使用说明
========================================

1. 准备工作
   - 确保电脑可以访问NVR（ping NVR_IP）
   - 准备考勤记录CSV文件（参考"考勤记录示例"目录）

2. 命令行使用
   考勤批量截图工具.exe --records 考勤表.csv --ip 172.17.0.23 -u admin -p toefl121

3. 参数说明
   --records  CSV文件路径
   --ip       NVR IP地址
   -u         用户名
   -p         密码
   -o         输出目录（默认是"截图输出"）

4. CSV文件格式
   姓名,工号,通道,时间
   张三,1001,1,2025-01-15 08:30:00
   李四,1002,2,2025-01-15 12:00:00

5. 输出结果
   截图保存在"截图输出"目录，命名格式：
   张三_1001_20250115_083000_ch1.jpg

6. 注意事项
   - 时间格式必须是 YYYY-MM-DD HH:MM:SS
   - 通道号从1开始
   - 确保NVR的RTSP服务已开启（端口554）

7. 常见问题
   Q: 提示"找不到FFmpeg"
   A: 请确保 ffmpeg.exe 在同目录下
   
   Q: 截图失败，401错误
   A: 检查用户名密码是否正确，NVR是否允许RTSP访问

8. 技术支持
   如遇问题，请检查网络连接和NVR配置。
''', encoding='utf-8')
    print(f"[创建] {readme}")
    
    print(f"\n[SUCCESS] 发布包已创建: {release_dir}")
    print(f"          请将整个 release/考勤截图工具 目录分发给用户")


def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Windows EXE 打包脚本')
    parser.add_argument('--clean', action='store_true', help='清理打包文件')
    parser.add_argument('--download', action='store_true', help='下载FFmpeg')
    parser.add_argument('--build', action='store_true', help='执行打包')
    parser.add_argument('--release', action='store_true', help='创建发布包')
    parser.add_argument('--all', action='store_true', help='执行所有步骤')
    
    args = parser.parse_args()
    
    if args.all:
        args.clean = True
        args.build = True
        args.release = True
    
    if args.clean:
        print("[1/4] 清理旧文件...")
        clean_build()
        print()
    
    if args.download:
        print("[2/4] 下载FFmpeg...")
        download_ffmpeg()
        print()
    
    if args.build:
        print("[3/4] 打包EXE...")
        if not build_exe():
            return 1
        print()
    
    if args.release:
        print("[4/4] 创建发布包...")
        create_distribution()
        print()
    
    if not any([args.clean, args.download, args.build, args.release]):
        print("[INFO] 请指定操作:")
        print("  --clean     清理打包文件")
        print("  --download  下载FFmpeg")
        print("  --build     执行打包")
        print("  --release   创建发布包")
        print("  --all       执行所有步骤")
        print()
        print("示例: python build_exe.py --all")
    
    return 0


if __name__ == '__main__':
    sys.exit(main())

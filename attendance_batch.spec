# -*- mode: python ; coding: utf-8 -*-
"""
PyInstaller配置文件 - 考勤批量截图工具
"""
block_cipher = None

# 分析脚本
a = Analysis(
    ['attendance_batch.py'],
    pathex=[],
    binaries=[
        # 如果有ffmpeg.exe，加进来
        # ('ffmpeg_windows/ffmpeg.exe', 'ffmpeg_windows'),
    ],
    datas=[
        # 包含配置文件
        ('config.py', '.'),
    ],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

# 命令行版本
exe_cli = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='考勤批量截图工具_命令行',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,  # 有控制台窗口
    disable_windowed_traceback=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    # icon='图标.ico',  # 可添加图标
)

# GUI版本
a_gui = Analysis(
    ['attendance_gui.py'],
    pathex=[],
    binaries=[
        # ('ffmpeg_windows/ffmpeg.exe', 'ffmpeg_windows'),
    ],
    datas=[
        ('config.py', '.'),
    ],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz_gui = PYZ(a_gui.pure, a_gui.zipped_data, cipher=block_cipher)

exe_gui = EXE(
    pyz_gui,
    a_gui.scripts,
    a_gui.binaries,
    a_gui.zipfiles,
    a_gui.datas,
    [],
    name='考勤批量截图工具_GUI',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,  # 无控制台窗口（GUI程序）
    disable_windowed_traceback=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    # icon='图标.ico',
)

#!/usr/bin/env python3
"""
考勤批量截图工具 - GUI版本
图形界面，适合非技术人员使用
"""
import os
import sys
import csv
import time
import subprocess
import threading
from datetime import datetime
from pathlib import Path

try:
    import tkinter as tk
    from tkinter import ttk, filedialog, messagebox, scrolledtext
    GUI_AVAILABLE = True
except ImportError:
    GUI_AVAILABLE = False
    print("[ERROR] 无法导入tkinter，请安装Python的GUI支持")
    sys.exit(1)


class AttendanceGUI:
    """考勤截图工具GUI类"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("考勤批量截图工具 v1.0")
        self.root.geometry("700x600")
        self.root.minsize(700, 600)
        
        # 变量
        self.csv_path = tk.StringVar()
        self.nvr_ip = tk.StringVar(value="172.17.0.23")
        self.username = tk.StringVar(value="admin")
        self.password = tk.StringVar(value="toefl121")
        self.output_dir = tk.StringVar(value="./考勤截图/")
        self.ffmpeg_path = tk.StringVar(value="ffmpeg.exe")
        
        self.is_running = False
        self.total_records = 0
        self.success_count = 0
        
        self._create_ui()
    
    def _create_ui(self):
        """创建UI界面"""
        # 主框架
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 配置网格权重
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        
        # 标题
        title_label = ttk.Label(
            main_frame, 
            text="考勤批量截图工具", 
            font=('Microsoft YaHei', 16, 'bold')
        )
        title_label.grid(row=0, column=0, columnspan=3, pady=10)
        
        # CSV文件选择
        ttk.Label(main_frame, text="考勤记录文件:").grid(row=1, column=0, sticky=tk.W, pady=5)
        ttk.Entry(main_frame, textvariable=self.csv_path).grid(row=1, column=1, sticky=(tk.W, tk.E), padx=5)
        ttk.Button(main_frame, text="浏览...", command=self._browse_csv).grid(row=1, column=2)
        
        # NVR配置框架
        nvr_frame = ttk.LabelFrame(main_frame, text="NVR配置", padding="10")
        nvr_frame.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=10)
        nvr_frame.columnconfigure(1, weight=1)
        
        ttk.Label(nvr_frame, text="NVR IP:").grid(row=0, column=0, sticky=tk.W)
        ttk.Entry(nvr_frame, textvariable=self.nvr_ip).grid(row=0, column=1, sticky=(tk.W, tk.E), padx=5)
        
        ttk.Label(nvr_frame, text="用户名:").grid(row=1, column=0, sticky=tk.W, pady=5)
        ttk.Entry(nvr_frame, textvariable=self.username).grid(row=1, column=1, sticky=(tk.W, tk.E), padx=5)
        
        ttk.Label(nvr_frame, text="密码:").grid(row=2, column=0, sticky=tk.W)
        ttk.Entry(nvr_frame, textvariable=self.password, show="*").grid(row=2, column=1, sticky=(tk.W, tk.E), padx=5)
        
        # 输出目录
        ttk.Label(main_frame, text="输出目录:").grid(row=3, column=0, sticky=tk.W, pady=5)
        ttk.Entry(main_frame, textvariable=self.output_dir).grid(row=3, column=1, sticky=(tk.W, tk.E), padx=5)
        ttk.Button(main_frame, text="浏览...", command=self._browse_output).grid(row=3, column=2)
        
        # 进度条
        self.progress_var = tk.DoubleVar()
        self.progress = ttk.Progressbar(main_frame, variable=self.progress_var, maximum=100)
        self.progress.grid(row=4, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=10)
        
        # 状态标签
        self.status_label = ttk.Label(main_frame, text="就绪")
        self.status_label.grid(row=5, column=0, columnspan=3)
        
        # 日志区域
        log_frame = ttk.LabelFrame(main_frame, text="处理日志", padding="5")
        log_frame.grid(row=6, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=10)
        log_frame.columnconfigure(0, weight=1)
        log_frame.rowconfigure(0, weight=1)
        main_frame.rowconfigure(6, weight=1)
        
        self.log_text = scrolledtext.ScrolledText(log_frame, height=15, wrap=tk.WORD)
        self.log_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 按钮框架
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=7, column=0, columnspan=3, pady=10)
        
        self.start_btn = ttk.Button(button_frame, text="开始截图", command=self._start_capture)
        self.start_btn.pack(side=tk.LEFT, padx=5)
        
        ttk.Button(button_frame, text="创建示例文件", command=self._create_sample).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="退出", command=self.root.quit).pack(side=tk.LEFT, padx=5)
        
        # 说明文字
        help_text = """使用说明:
1. 准备CSV格式的考勤记录文件（姓名,工号,通道,时间）
2. 填写NVR的IP地址、用户名和密码
3. 选择截图保存目录
4. 点击"开始截图"按钮
5. 等待处理完成，截图保存在输出目录中"""
        
        help_label = ttk.Label(main_frame, text=help_text, justify=tk.LEFT, foreground="gray")
        help_label.grid(row=8, column=0, columnspan=3, sticky=tk.W, pady=5)
    
    def _browse_csv(self):
        """浏览CSV文件"""
        filename = filedialog.askopenfilename(
            title="选择考勤记录文件",
            filetypes=[("CSV文件", "*.csv"), ("所有文件", "*.*")]
        )
        if filename:
            self.csv_path.set(filename)
            self._log(f"已选择文件: {filename}")
    
    def _browse_output(self):
        """浏览输出目录"""
        dirname = filedialog.askdirectory(title="选择截图保存目录")
        if dirname:
            self.output_dir.set(dirname)
            self._log(f"输出目录: {dirname}")
    
    def _log(self, message):
        """添加日志"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.log_text.insert(tk.END, f"[{timestamp}] {message}\n")
        self.log_text.see(tk.END)
        self.root.update_idletasks()
    
    def _create_sample(self):
        """创建示例CSV文件"""
        sample_path = "attendance_sample.csv"
        try:
            with open(sample_path, 'w', encoding='utf-8-sig', newline='') as f:
                writer = csv.writer(f)
                writer.writerow(["姓名", "工号", "通道", "时间"])
                writer.writerow(["张三", "1001", "1", "2025-01-15 08:30:00"])
                writer.writerow(["李四", "1002", "2", "2025-01-15 12:00:00"])
                writer.writerow(["王五", "1003", "3", "2025-01-15 18:30:00"])
            
            self.csv_path.set(sample_path)
            messagebox.showinfo("成功", f"已创建示例文件: {sample_path}")
            self._log(f"创建示例文件: {sample_path}")
        except Exception as e:
            messagebox.showerror("错误", f"创建文件失败: {e}")
    
    def _start_capture(self):
        """开始截图"""
        if self.is_running:
            return
        
        # 验证输入
        if not self.csv_path.get():
            messagebox.showerror("错误", "请选择考勤记录文件")
            return
        
        if not os.path.exists(self.csv_path.get()):
            messagebox.showerror("错误", "考勤记录文件不存在")
            return
        
        if not self.nvr_ip.get():
            messagebox.showerror("错误", "请填写NVR IP地址")
            return
        
        # 启动处理线程
        self.is_running = True
        self.start_btn.config(state=tk.DISABLED)
        self.log_text.delete(1.0, tk.END)
        
        thread = threading.Thread(target=self._process_records)
        thread.daemon = True
        thread.start()
    
    def _process_records(self):
        """处理记录的后台线程"""
        try:
            self._process_records_internal()
        except Exception as e:
            self.root.after(0, lambda: self._log(f"错误: {e}"))
        finally:
            self.root.after(0, self._process_complete)
    
    def _process_records_internal(self):
        """内部处理逻辑"""
        csv_file = self.csv_path.get()
        output_dir = self.output_dir.get()
        
        # 创建输出目录
        os.makedirs(output_dir, exist_ok=True)
        
        # 读取记录
        records = []
        try:
            with open(csv_file, 'r', encoding='utf-8-sig') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    records.append(row)
        except Exception as e:
            self.root.after(0, lambda: self._log(f"读取文件失败: {e}"))
            return
        
        self.total_records = len(records)
        self.root.after(0, lambda: self._log(f"共 {self.total_records} 条记录待处理"))
        
        # 处理每条记录
        for i, record in enumerate(records, 1):
            if not self.is_running:
                break
            
            try:
                name = record.get('姓名', record.get('name', f'人员{i}'))
                emp_id = record.get('工号', record.get('id', ''))
                channel = int(record.get('通道', record.get('channel', 1)))
                dt_str = record.get('时间', record.get('datetime', ''))
                
                self.root.after(0, lambda n=name, e=emp_id, t=dt_str: 
                    self._log(f"[{i}/{self.total_records}] 处理: {n} ({e}) - {t}"))
                
                # 生成文件名
                dt = datetime.strptime(dt_str, '%Y-%m-%d %H:%M:%S')
                safe_name = name.replace(' ', '_').replace('/', '_')
                filename = f"{safe_name}_{emp_id}_{dt.strftime('%Y%m%d_%H%M%S')}_ch{channel}.jpg"
                output_path = os.path.join(output_dir, filename)
                
                # 生成RTSP URL
                rtsp_url = f"rtsp://{self.username.get()}:{self.password.get()}@{self.nvr_ip.get()}:554/Streaming/Channels/{channel}01"
                
                # 截图
                if self._capture(rtsp_url, output_path):
                    self.success_count += 1
                    self.root.after(0, lambda f=filename: self._log(f"  ✓ 成功: {f}"))
                else:
                    self.root.after(0, lambda: self._log(f"  ✗ 失败"))
                
                # 更新进度
                progress = (i / self.total_records) * 100
                self.root.after(0, lambda p=progress: self.progress_var.set(p))
                self.root.after(0, lambda: self.status_label.config(
                    text=f"处理中... {i}/{self.total_records} (成功: {self.success_count})"))
                
                time.sleep(0.5)  # 防止请求过快
                
            except Exception as e:
                self.root.after(0, lambda e=e: self._log(f"  ✗ 错误: {e}"))
    
    def _capture(self, rtsp_url, output_path):
        """执行截图"""
        try:
            ffmpeg_exe = self.ffmpeg_path.get()
            cmd = [
                ffmpeg_exe,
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
            
            return (result.returncode == 0 and 
                    os.path.exists(output_path) and 
                    os.path.getsize(output_path) > 1000)
        except:
            return False
    
    def _process_complete(self):
        """处理完成"""
        self.is_running = False
        self.start_btn.config(state=tk.NORMAL)
        self.progress_var.set(100)
        
        message = f"处理完成！成功: {self.success_count}/{self.total_records}"
        self.status_label.config(text=message)
        self._log(message)
        self._log(f"截图保存在: {self.output_dir.get()}")
        
        messagebox.showinfo("完成", message)


def main():
    """主函数"""
    root = tk.Tk()
    app = AttendanceGUI(root)
    root.mainloop()


if __name__ == '__main__':
    main()

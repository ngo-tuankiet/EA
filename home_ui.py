import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import os
import time
import pandas as pd
from mapping_core import MappingCore
from manual_mapping_ui import ManualMappingUI

class HomeUI:
    def __init__(self, root):
        self.root = root
        self.root.title("MTerminal Launcher")
        self.root.geometry("550x450")
        self.root.resizable(False, False)
        
        self.dict_file = "GOM TEN SAN PHAM 2.xlsx"
        self.config_file = "mapping_config.xlsx"
        
        self.setup_launcher()
        
    def check_status(self):
        # Check CSV/Dict
        dict_status = "❌ Không tìm thấy"
        dict_color = "red"
        if os.path.exists(self.dict_file):
            try:
                df = pd.read_excel(self.dict_file, header=None, engine='openpyxl')
                cols = len(df.columns) if not df.empty else 0
                dict_status = f"✅ OK ({cols} Mã Chuẩn)"
                dict_color = "green"
            except:
                dict_status = "⚠️ Lỗi đọc file"
                dict_color = "orange"
                
        # Check Config
        config_status = "❌ Chưa có (Cần tạo mới)"
        config_color = "gray"
        if os.path.exists(self.config_file):
            mtime = os.path.getmtime(self.config_file)
            mtime_str = time.strftime('%Y-%m-%d %H:%M', time.localtime(mtime))
            config_status = f"✅ OK (Lưu lúc {mtime_str})"
            config_color = "green"
            
        return dict_status, dict_color, config_status, config_color
        
    def setup_launcher(self):
        title_lbl = tk.Label(self.root, text="MTERMINAL MANAGER", font=("Arial", 20, "bold"), fg="#333")
        title_lbl.pack(pady=(20, 5))
        
        sub_lbl = tk.Label(self.root, text="Hệ thống tổng hợp & Gom nhóm Đa Sàn", font=("Arial", 10), fg="#666")
        sub_lbl.pack(pady=(0, 20))
        
        # Status Frame
        status_frame = tk.Frame(self.root, bg="#f5f5f5", bd=1, relief=tk.SOLID)
        status_frame.pack(fill=tk.X, padx=40, pady=10)
        
        dict_s, dict_c, conf_s, conf_c = self.check_status()
        
        tk.Label(status_frame, text="Từ điển Alias (Excel):", bg="#f5f5f5", font=("Arial", 10, "bold")).grid(row=0, column=0, sticky="w", padx=10, pady=5)
        tk.Label(status_frame, text=dict_s, bg="#f5f5f5", fg=dict_c, font=("Arial", 10)).grid(row=0, column=1, sticky="w", padx=10, pady=5)
        
        tk.Label(status_frame, text="Lịch sử Mapped:", bg="#f5f5f5", font=("Arial", 10, "bold")).grid(row=1, column=0, sticky="w", padx=10, pady=5)
        tk.Label(status_frame, text=conf_s, bg="#f5f5f5", fg=conf_c, font=("Arial", 10)).grid(row=1, column=1, sticky="w", padx=10, pady=5)
        
        tk.Label(status_frame, text="Tín hiệu Terminal:", bg="#f5f5f5", font=("Arial", 10, "bold")).grid(row=2, column=0, sticky="w", padx=10, pady=5)
        tk.Label(status_frame, text="🟢 Đang nhận Ticks (Mock)", bg="#f5f5f5", fg="green", font=("Arial", 10)).grid(row=2, column=1, sticky="w", padx=10, pady=5)
        
        # Buttons Frame
        btn_frame = tk.Frame(self.root)
        btn_frame.pack(fill=tk.BOTH, expand=True, padx=40, pady=20)
        
        # Nút 1: Làm mới
        btn_new = tk.Button(btn_frame, text="🚀 BẮT ĐẦU MỚI\n(Xóa lịch sử & Quét mới toàn bộ)", 
                            font=("Arial", 11, "bold"), bg="#ff5722", fg="white", bd=0, cursor="hand2",
                            command=self.start_fresh)
        btn_new.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))
        
        # Nút 2: Mở cũ
        btn_old = tk.Button(btn_frame, text="📂 TIẾP TỤC CẤU HÌNH CŨ\n(Giữ giá Thứ 6 làm mốc chặn Gap)", 
                            font=("Arial", 11, "bold"), bg="#4caf50", fg="white", bd=0, cursor="hand2",
                            command=self.load_history)
        btn_old.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(5, 0))
        
        # Import Excel Frame
        import_frame = tk.Frame(self.root)
        import_frame.pack(fill=tk.X, padx=40, pady=(0, 10))
        
        btn_import = tk.Button(import_frame, text="📊 NHẬP EXCEL & CHẠY LUỒNG 5 BƯỚC", 
                            font=("Arial", 11, "bold"), bg="#2196f3", fg="white", bd=0, cursor="hand2",
                            command=self.import_and_run_mapping)
        btn_import.pack(fill=tk.BOTH, expand=True, ipady=8)
        
        # Footer Disabled 
        footer = tk.Frame(self.root)
        footer.pack(fill=tk.X, padx=40, pady=(0, 20))
        btn_compare = tk.Button(footer, text="⚖️ Bảng So Giá (Sắp ra mắt)", font=("Arial", 9), state=tk.DISABLED, bg="#e0e0e0")
        btn_compare.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(0, 5))
        btn_data = tk.Button(footer, text="📊 Data Center (Sắp ra mắt)", font=("Arial", 9), state=tk.DISABLED, bg="#e0e0e0")
        btn_data.pack(side=tk.RIGHT, expand=True, fill=tk.X, padx=(5, 0))
        
    def import_and_run_mapping(self):
        file_path = filedialog.askopenfilename(
            title="Chọn file Excel để Mapping",
            filetypes=[("Excel Files", "*.xlsx *.xls")]
        )
        if not file_path:
            return
            
        try:
            df = pd.read_excel(file_path, skiprows=2, usecols=[1, 2], header=None, names=['Broker', 'Symbol'])
        except Exception as e:
            messagebox.showerror("Lỗi", f"Không thể đọc file Excel: {e}")
            return
            
        # Khởi tạo lõi và chuẩn bị dữ liệu
        core = MappingCore(excel_config=self.config_file, dict_file=self.dict_file)
        core.unmapped_symbols = []
        
        for index, row in df.iterrows():
            broker = str(row['Broker']).strip()
            symbol = str(row['Symbol']).strip()
            if broker == 'nan' or symbol == 'nan' or not broker or not symbol:
                continue
            core.unmapped_symbols.append({"broker": broker, "raw_name": symbol, "price": 1.5})
            
        # Chạy pipeline 5 bước
        core.run_auto_mapping_pipeline()
        
        mapped_count = len(core.mapping_cache)
        unmapped_count = len(core.unmapped_symbols)
        
        messagebox.showinfo("Báo Cáo Mapping", 
                            f"Đã xử lý xong file Excel!\n\n"
                            f"✅ Số mã chuẩn hóa auto: {mapped_count}\n"
                            f"⚠️ Cần xử lý thủ công: {unmapped_count}")
                            
        # Tự động điều hướng sang giao diện thủ công nếu còn sót mã lỗi
        if unmapped_count > 0:
            self.root.withdraw()
            mapping_window = tk.Toplevel(self.root)
            
            def on_close():
                mapping_window.destroy()
                self.root.deiconify() 
                for widget in self.root.winfo_children():
                    widget.destroy()
                self.setup_launcher()
                
            mapping_window.protocol("WM_DELETE_WINDOW", on_close)
            
            # Truyền core vừa chạy xong sang UI thủ công
            app = ManualMappingUI(mapping_window, core)

    def start_fresh(self):
        if messagebox.askyesno("Xác nhận Tái Tạo", "Xóa lịch sử mapping cũ và quét lại từ đầu?\n\n(Chế độ này sẽ dùng Giá Live làm mốc)."):
            if os.path.exists(self.config_file):
                try:
                    os.remove(self.config_file)
                except Exception as e:
                    messagebox.showerror("Lỗi", f"Không thể xóa file: {e}")
                    return
            self.open_mapping_ui(use_live_baseline=True)
            
    def load_history(self):
        if not os.path.exists(self.config_file):
            messagebox.showinfo("Chưa có cấu hình gốc", "Không tìm thấy file mapping_config.xlsx.\nVui lòng chọn 'Bắt đầu mới'.")
            return
        self.open_mapping_ui(use_live_baseline=False)
        
    def open_mapping_ui(self, use_live_baseline):
        self.root.withdraw()
        mapping_window = tk.Toplevel(self.root)
        
        def on_close():
            mapping_window.destroy()
            self.root.deiconify() 
            # Cập nhật lại trạng thái Launcher
            for widget in self.root.winfo_children():
                widget.destroy()
            self.setup_launcher()
            
        mapping_window.protocol("WM_DELETE_WINDOW", on_close)
        
        core = MappingCore(excel_config=self.config_file, dict_file=self.dict_file)
        core.use_live_baseline = use_live_baseline
        app = ManualMappingUI(mapping_window, core)

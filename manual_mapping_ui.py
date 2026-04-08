import tkinter as tk
from tkinter import ttk, messagebox
from mapping_core import MappingCore
import random

class ManualMappingUI:
    def __init__(self, root, core: MappingCore):
        self.root = root
        self.core = core
        self.root.title(f"Reviewer - Đã nạp {len(self.core.mapping_cache)} mã từ lịch sử {'(Freeze T6)' if not core.use_live_baseline else '(Live)'}")
        self.root.geometry("1100x650")
        
        self.setup_ui()
        self.populate_data()
        self.mock_ticks()
        
    def setup_ui(self):
        self.pane = ttk.PanedWindow(self.root, orient=tk.HORIZONTAL)
        self.pane.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # --- Bảng Unmapped ---
        self.left_frame = ttk.LabelFrame(self.pane, text="Bước 4: Mã chưa khớp (Unmapped)")
        self.pane.add(self.left_frame, weight=1)
        
        btn_frame = ttk.Frame(self.left_frame)
        btn_frame.pack(fill=tk.X, padx=5, pady=5)
        
        ttk.Button(btn_frame, text="✅ Chạy Auto Map (B1 -> B3)", command=self.run_auto_map_action).pack(side=tk.LEFT)
        
        self.affix_entry = ttk.Entry(btn_frame, width=15)
        self.affix_entry.pack(side=tk.LEFT, padx=(15, 5))
        
        ttk.Button(btn_frame, text="✂️ Chém đuôi rác & Quét lại", command=self.trim_garbage_action).pack(side=tk.LEFT)
        
        cols = ("raw_name", "price", "broker")
        self.unmapped_tree = ttk.Treeview(self.left_frame, columns=cols, show="headings")
        self.unmapped_tree.heading("raw_name", text="Tên mã gốc")
        self.unmapped_tree.heading("price", text="Giá hiện tại")
        self.unmapped_tree.heading("broker", text="Sàn")
        self.unmapped_tree.pack(fill=tk.BOTH, expand=True)
        
        # --- Bảng Reviewer ---
        self.right_frame = ttk.LabelFrame(self.pane, text="Bước 5: Bảng khái quát (Reviewer & Deploy)")
        self.pane.add(self.right_frame, weight=2)
        
        top_right_btn_frame = ttk.Frame(self.right_frame)
        top_right_btn_frame.pack(fill=tk.X, padx=5, pady=5)
        
        # Nút Switch Baseline
        self.btn_live = ttk.Button(top_right_btn_frame, text="🔄 Đổi sang Live Baseline" if not self.core.use_live_baseline else "✔️ Đang dùng Live Baseline", 
                                   command=self.switch_to_live, state=tk.NORMAL if not self.core.use_live_baseline else tk.DISABLED)
        self.btn_live.pack(side=tk.LEFT)
        
        ttk.Button(top_right_btn_frame, text="🚀 B6: Xác nhận & Deploy Excel", command=self.deploy_action).pack(side=tk.RIGHT)
        
        right_cols = ("price", "delta", "status")
        self.mapped_tree = ttk.Treeview(self.right_frame, columns=right_cols, show="tree headings")
        self.mapped_tree.heading("#0", text="Tên Mã (Nhấn Space để Verify Mismatch)")
        self.mapped_tree.heading("price", text="Giá hiện tại")
        self.mapped_tree.heading("delta", text="Độ lệch GAP (Delta)")
        self.mapped_tree.heading("status", text="Tình trạng")
        
        self.mapped_tree.column("#0", width=250)
        self.mapped_tree.column("price", width=100)
        self.mapped_tree.column("delta", width=120)
        self.mapped_tree.column("status", width=120)
        self.mapped_tree.pack(fill=tk.BOTH, expand=True)
        
        # Tags
        self.mapped_tree.tag_configure("auto", foreground="black")
        self.mapped_tree.tag_configure("manual", foreground="green")
        self.mapped_tree.tag_configure("history", foreground="blue")
        self.mapped_tree.tag_configure("mismatch", foreground="red")
        self.mapped_tree.tag_configure("verified", foreground="purple") # Không bao giờ đỏ lại
        
        self.mapped_tree.bind("<space>", self.verify_item)
        
        self.mapped_menu = tk.Menu(self.root, tearoff=0)
        self.mapped_menu.add_command(label="🗑️ Gỡ ra (Unmap)", command=self.unmap_item)
        self.mapped_tree.bind("<Button-3>", self.show_mapped_menu)
        
        self.unmapped_tree.bind("<ButtonPress-1>", self.on_drag_start_unmapped)
        self.root.bind("<ButtonRelease-1>", self.on_drop)
        self.drag_data = None

    def switch_to_live(self):
        self.core.use_live_baseline = True
        self.btn_live.config(text="✔️ Đang dùng Live Baseline", state=tk.DISABLED)
        self.root.title(f"Reviewer - Đã nạp {len(self.core.mapping_cache)} mã (Live)")
        self.populate_data()
        messagebox.showinfo("Live Mode", "Đã chuyển mốc Delta sang Giá Live mới nhất.")

    def run_auto_map_action(self):
        self.core.run_auto_mapping_pipeline()
        self.populate_data()
        messagebox.showinfo("Auto Map", "Tuyệt vời, mã rác đã được gom tự động!")
        
    def trim_garbage_action(self):
        garbage_txt = self.affix_entry.get().strip()
        if garbage_txt:
            # 1. Tách chuỗi thành mảng bằng dấu phẩy
            raw_list = garbage_txt.split(',')
            valid_affixes = []
            
            # 2. Lặp và nạp
            for item in raw_list:
                clean_item = item.strip()
                if clean_item:
                    self.core.custom_affixes.append(clean_item)
                    valid_affixes.append(clean_item)
                    
            self.affix_entry.delete(0, tk.END)
            
            if valid_affixes:
                # Quét lại
                self.core.run_auto_mapping_pipeline()
                self.populate_data()
                chuoi_hien_thi = ", ".join(valid_affixes)
                messagebox.showinfo("Quét Rác Đa Đuôi", f"Đã chém hàng loạt các chuỗi rác: [{chuoi_hien_thi}] và gộp tự động!")
        else:
            messagebox.showwarning("Nhắc nhở", "Hãy nhập các chuỗi rác cần cắt (cách nhau dấu phẩy).\nVD: ., .r, m_, .pro")
        
    def deploy_action(self):
        if self.core.step6_save_and_deploy():
            messagebox.showinfo("Deploy Thành công", f"Đã xuất cấu hình thành công với cột Last Price.")
            self.populate_data()
        else:
            messagebox.showerror("Lỗi", "Quá trình xuất bị lỗi, hãy đảm bảo đóng file Excel.")

    def verify_item(self, event):
        """Hotkey Space: Xác nhận Mismatch là đúng."""
        selected = self.mapped_tree.selection()
        if not selected: return
        iid = selected[0]
        if ":" in iid:
            status = self.core.mapping_cache[iid]["status"].lower()
            if status == "mismatch" or True: # Bất cứ trạng thái nào cũng verify được
                self.core.mapping_cache[iid]["status"] = "verified"
                self.mapped_tree.set(iid, column="status", value="VERIFIED")
                self.mapped_tree.item(iid, tags=("verified",))

    def show_mapped_menu(self, event):
        item = self.mapped_tree.identify_row(event.y)
        if item and item not in self.core.standard_symbols:
            self.mapped_tree.selection_set(item)
            self.mapped_menu.post(event.x_root, event.y_root)

    def unmap_item(self):
        selected = self.mapped_tree.selection()
        if not selected: return
        item = selected[0]
        if ":" in item:
            broker, raw = item.split(":", 1)
            self.core.remove_mapping(broker, raw)
            price = self.core.live_prices.get(item, 0.0)
            self.core.unmapped_symbols.append({"raw_name": raw, "price": price, "broker": broker})
            self.populate_data()

    def populate_data(self):
        for item in self.unmapped_tree.get_children():
            self.unmapped_tree.delete(item)
        for item in self.mapped_tree.get_children():
            self.mapped_tree.delete(item)
            
        for symbol in self.core.unmapped_symbols:
            iid = f"{symbol['broker']}:{symbol['raw_name']}"
            # CHỈ CHÈN VÀO BẢNG NẾU ID NÀY CHƯA TỒN TẠI (Lọc trùng tự động)
            if not self.unmapped_tree.exists(iid):
                self.unmapped_tree.insert("", tk.END, iid=iid, values=(symbol["raw_name"], symbol["price"], symbol["broker"]))
        for std in self.core.standard_symbols:
            self.mapped_tree.insert("", tk.END, std, text=f"📂 {std}", open=True)
            
        for key, data in self.core.mapping_cache.items():
            std = data.get("standard")
            status = data.get("status", "history")
            broker, raw = key.split(":", 1)
            
            current_price = self.core.live_prices.get(key, 0.0)
            delta = self.core.get_delta(std, current_price, key)
            
            delta_str = f"{abs(delta):.4f}"
            if delta > 0: delta_str = f"+{abs(delta):.4f}"
            elif delta < 0: delta_str = f"-{abs(delta):.4f}"
            
            thresh_type, thresh_val = self.core.get_threshold(std)
            # Khóa trạng thái Red nếu người dùng chưa Verify/History
            if abs(delta) > thresh_val and current_price > 0 and status.lower() not in ["history", "verified"]:
                status_display = "MISMATCH"
                tag = "mismatch"
                self.core.mapping_cache[key]["status"] = "mismatch"
            else:
                status_display = status.upper()
                tag = status.lower()
                
            if not self.mapped_tree.exists(std):
                self.mapped_tree.insert("", tk.END, std, text=f"📂 {std}", open=True)
                
            self.mapped_tree.insert(std, tk.END, key, text=f"[{broker}] {raw}", values=(current_price, delta_str, status_display), tags=(tag,))

    def on_drag_start_unmapped(self, event):
        item = self.unmapped_tree.identify_row(event.y)
        if item:
            values = self.unmapped_tree.item(item, "values")
            if values:
                raw_name, price, broker = values
                self.drag_data = {"broker": broker, "raw_name": raw_name}

    def on_drop(self, event):
        if not self.drag_data:
            return
            
        x, y = self.root.winfo_pointerxy()
        widget = self.root.winfo_containing(x, y)
        
        if widget == self.mapped_tree:
            rel_x = x - self.mapped_tree.winfo_rootx()
            rel_y = y - self.mapped_tree.winfo_rooty()
            target_item = self.mapped_tree.identify_row(rel_y)
            
            if target_item in self.core.standard_symbols:
                broker = self.drag_data["broker"]
                raw_name = self.drag_data["raw_name"]
                
                if messagebox.askyesno("Xác nhận Bước 4", f"Xác nhận gán {raw_name} vào {target_item}?"):
                    self.core.step4_manual_map(broker, raw_name, target_item)
                    self.populate_data() 
        self.drag_data = None

    def mock_ticks(self):
        new_ticks = {}
        for item in self.core.unmapped_symbols:
            key = f"{item['broker']}:{item['raw_name']}"
            price = self.core.live_prices.get(key, item["price"])
            new_price = price + random.uniform(-0.5, 0.5)
            self.core.live_prices[key] = new_price
            new_ticks[key] = new_price
            
        for key in self.core.mapping_cache.keys():
            price = self.core.live_prices.get(key, 0.0)
            if price > 0:
                std = self.core.mapping_cache[key]["standard"]
                t_type, t_val = self.core.get_threshold(std)
                
                # Sáng Thứ 2 tạo Gap lớn giả lập
                if random.random() < 0.02: 
                    new_price = price + t_val * 2.0 
                else:
                    new_price = price + random.uniform(-0.0001, 0.0001) if t_type=="pip" else price + random.uniform(-0.5, 0.5)
                    
                self.core.live_prices[key] = new_price
                new_ticks[key] = new_price

        self.process_incoming_ticks(new_ticks)
        self.root.after(300, self.mock_ticks)

    def process_incoming_ticks(self, incoming_data):
        for iid in self.unmapped_tree.get_children():
            values = self.unmapped_tree.item(iid, 'values')
            if not values: continue
            raw_name, old_price_str, broker = values
            tick_key = f"{broker}:{raw_name}"
            
            if tick_key in incoming_data:
                new_price = incoming_data[tick_key]
                old_p = float(old_price_str) if old_price_str else 0.0
                if abs(old_p - new_price) > 0.0001:
                    self.unmapped_tree.set(iid, column="price", value=f"{new_price:.4f}")

        for std_iid in self.mapped_tree.get_children():
            if not self.mapped_tree.item(std_iid, 'open'):
                continue
                
            for child_iid in self.mapped_tree.get_children(std_iid):
                if child_iid in incoming_data:
                    new_price = incoming_data[child_iid]
                    self.mapped_tree.set(child_iid, column="price", value=f"{new_price:.4f}")
                    
                    delta = self.core.get_delta(std_iid, new_price, child_iid)
                    delta_str = f"{abs(delta):.4f}"
                    if delta > 0: delta_str = f"+{abs(delta):.4f}"
                    elif delta < 0: delta_str = f"-{abs(delta):.4f}"
                    self.mapped_tree.set(child_iid, column="delta", value=delta_str)
                    
                    # Giữ nguyên màu History và Verified, chỉ đánh nhãn nếu là Auto/Manual/Mismatch
                    thresh_type, thresh_val = self.core.get_threshold(std_iid)
                    orig_status_cache = self.core.mapping_cache[child_iid]["status"].lower()
                    
                    if abs(delta) > thresh_val and orig_status_cache not in ["history", "verified"]:
                        self.mapped_tree.set(child_iid, column="status", value="MISMATCH")
                        self.mapped_tree.item(child_iid, tags=("mismatch",))
                        self.core.mapping_cache[child_iid]["status"] = "mismatch"
                    else:
                        self.mapped_tree.set(child_iid, column="status", value=orig_status_cache.upper())
                        self.mapped_tree.item(child_iid, tags=(orig_status_cache,))

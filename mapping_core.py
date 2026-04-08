import json
import os
import csv
import pandas as pd

class MappingCore:
    def __init__(self, excel_config="mapping_config.xlsx", dict_file="GOM TEN SAN PHAM 2.xlsx"):
        self.excel_config_file = excel_config
        self.dict_file = dict_file
        self.mapping_cache = {}    # key="Broker:RawName", val={"standard": std, "status": "...", "last_price": 0.0}
        self.standard_symbols = [] 
        self.alias_dict = {}
        self.use_live_baseline = False # Mặc định: Giữ mốc giá History (Sáng Thứ 2)
        self.custom_affixes = [] # Đuôi rác do người dùng định nghĩa
        
        self.live_prices = {
            "Gốc:XAUUSD": 2025.0,
            "Gốc:BTCUSD": 65000.0,
            "Gốc:US30": 38000.0,
            "Gốc:EURUSD": 1.0800,
            "Gốc:GBPUSD": 1.2600,
            "Gốc:UK100": 8000.0
        } 
        
        self.unmapped_symbols = [
            {"raw_name": "UK100_cash", "price": 8001.0, "broker": "Exness"},
            {"raw_name": "XAU_micro", "price": 2025.1, "broker": "XM"},
            {"raw_name": "GOLD", "price": 2024.5, "broker": "ICMarkets"},
            {"raw_name": "EURUSD.r", "price": 1.0850, "broker": "LiteFinance"}
        ]
        
        self.load_dict()
        self.step2_history_match_init()

    def get_threshold(self, std_symbol):
        """Adaptive Threshold: Trả về loại (pip/point) và giá trị Threshold."""
        if "USD" in std_symbol and std_symbol not in ["XAUUSD", "BTCUSD"]:
            return "pip", 0.0010  
        else:
            # Ngưỡng lớn cho Vàng, Indices 
            return "point", 1000.0 

    def load_dict(self):
        if not os.path.exists(self.dict_file):
            self.standard_symbols = ["XAUUSD", "BTCUSD", "US30", "EURUSD", "GBPUSD", "UK100"]
            self.alias_dict = {"GOLD": "XAUUSD", "UK100_CASH": "UK100"} 
            return
            
        try:
            if self.dict_file.endswith('.csv'):
                with open(self.dict_file, 'r', encoding='utf-8-sig') as f:
                    reader = csv.reader(f)
                    rows = list(reader)
            elif self.dict_file.endswith('.xlsx'):
                df = pd.read_excel(self.dict_file, header=None, engine='openpyxl')
                rows = df.values.tolist() if not df.empty else []
            else:
                return

            if not rows: return
            
            # --- TÌM DÒNG HEADER CHUẨN ---
            header_idx = -1
            header_row = []
            for idx, row in enumerate(rows):
                non_empty = [str(c).strip() for c in row if pd.notna(c) and str(c).strip()]
                # Dòng có >5 ô dữ liệu hoặc bất cứ ô nào chứa từ "XAUUSD"
                if len(non_empty) > 5 or any("XAUUSD" in str(c).upper() for c in non_empty):
                    header_idx = idx
                    header_row = row
                    break
                    
            if header_idx == -1:
                return # Vẫn xài fallback mặc định ở __init__ nếu không móc được file tử tế
                
            # Nạp Các Mã Chuẩn và Đánh dấu Cột (Index Column)
            self.standard_symbols = []
            valid_headers = {}
            for col_idx, cell in enumerate(header_row):
                if pd.notna(cell) and str(cell).strip():
                    std = str(cell).strip()
                    valid_headers[col_idx] = std
                    if std not in self.standard_symbols:
                        self.standard_symbols.append(std)
            
            # --- QUÉT ALIAS TỪ DÒNG NGAY DƯỚI HEADER CHUẨN ---
            for row in rows[header_idx + 1:]:
                for col_idx, cell in enumerate(row):
                    # Chỉ quét các ô ở cùng cột dọc nằm dưới những Mã Chuẩn hợp lệ
                    if col_idx in valid_headers:
                        std = valid_headers[col_idx]
                        if pd.notna(cell):
                            alias = str(cell).strip().upper()
                            if alias:
                                self.alias_dict[alias] = std
                                
        except Exception as e:
            print(f"Lỗi đọc file từ điển Alias: {e}")

    def step1_clean_and_translate(self, raw_name):
        clean_name = raw_name.strip().upper()
        
        # 1. Gọt đuôi rác động (Custom Affixes) trước
        for affix in self.custom_affixes:
            af_upper = affix.strip().upper()
            if af_upper and af_upper in clean_name:
                clean_name = clean_name.replace(af_upper, "")
                
        # 2. Các đuôi rác cố định
        suffixes = [".R", "_M", "_ECN", ".PRO", "_CASH", "-CASH"]
        for suf in suffixes:
            if clean_name.endswith(suf):
                clean_name = clean_name[:-len(suf)]
                
        if clean_name in self.alias_dict:
            return self.alias_dict[clean_name]
        return clean_name

    def step2_history_match_init(self):
        """Khởi tạo: Nếu có lịch sử, đọc cả Last Price để làm mốc Freeze (sáng T2)."""
        if os.path.exists(self.excel_config_file):
            try:
                xls = pd.ExcelFile(self.excel_config_file, engine='openpyxl')
                for sheet in xls.sheet_names:
                    df = pd.read_excel(xls, sheet_name=sheet)
                    if not df.empty and "Broker" in df.columns and "Raw Name" in df.columns:
                        for _, row in df.iterrows():
                            broker = str(row["Broker"]).strip()
                            raw = str(row["Raw Name"]).strip()
                            std = str(row["Standard Symbol"]).strip()
                            last_price = float(row.get("Last Price", 0.0))
                            
                            self.mapping_cache[f"{broker}:{raw}"] = {
                                "standard": std,
                                "status": "history",
                                "last_price": last_price
                            }
                            # Set mốc giá live ban đầu bằng last_price luôn để UI không bị "trắng" giá
                            self.live_prices[f"{broker}:{raw}"] = last_price
                            
            except Exception as e:
                print(f"Lỗi khởi tạo lịch sử: {e}")

    def step2_history_match(self, broker, raw_name):
        key = f"{broker}:{raw_name}"
        if key in self.mapping_cache:
            return self.mapping_cache[key]["standard"]
        return None

    def step3_price_match(self, raw_price):
        best_match = None
        min_diff = float('inf')
        
        for std in self.standard_symbols:
            thresh_type, thresh_val = self.get_threshold(std)
            
            # CHỈ DÙNG GIÁ GỐC LÀM MỐC SO SÁNH (Chống hiệu ứng Lỗ Đen tính trung bình)
            baseline_key = f"Gốc:{std}"
            std_price = self.live_prices.get(baseline_key, 0.0)
            
            if std_price > 0:
                diff = abs(raw_price - std_price)
                if diff <= thresh_val and diff < min_diff:
                    min_diff = diff
                    best_match = std
                    
        return best_match
  
    def step4_manual_map(self, broker, raw_name, standard_symbol):
        key = f"{broker}:{raw_name}"
        self.mapping_cache[key] = {
            "standard": standard_symbol,
            "status": "manual",
            "last_price": self.live_prices.get(key, 0.0)
        }
        self.remove_unmapped(broker, raw_name)

    def remove_unmapped(self, broker, raw_name):
        self.unmapped_symbols = [
            sym for sym in self.unmapped_symbols 
            if not (sym["raw_name"] == raw_name and sym["broker"] == broker)
        ]

    def remove_mapping(self, broker, raw_name):
        key = f"{broker}:{raw_name}"
        if key in self.mapping_cache:
            del self.mapping_cache[key]

    def run_auto_mapping_pipeline(self):
        still_unmapped = []
        log_file_path = "mapping_debug_log.txt"
        
        success_count = 0
        fail_count = 0
        
        with open(log_file_path, "w", encoding="utf-8") as log_file:
            log_file.write("=== BẮT ĐẦU CHẠY PIPELINE ===\n")
            
            for sym in self.unmapped_symbols:
                broker = sym["broker"]
                raw_name = sym["raw_name"]
                price = sym["price"]
                
                clean_name = self.step1_clean_and_translate(raw_name)
                
                # Check Step 1: Alias / Tên chuẩn
                if clean_name in self.standard_symbols:
                    self.mapping_cache[f"{broker}:{raw_name}"] = {
                        "standard": clean_name,
                        "status": "auto",
                        "last_price": price
                    }
                    log_file.write(f"✅ [STEP 1 - ALIAS/TÊN] {broker} : {raw_name} -> {clean_name}\n")
                    success_count += 1
                    continue
                    
                # Check Step 2: Lịch sử
                hist_match = self.step2_history_match(broker, raw_name)
                if hist_match:
                    log_file.write(f"✅ [STEP 2 - HISTORY] {broker} : {raw_name} -> {hist_match}\n")
                    success_count += 1
                    continue
                    
                # Check Step 3: So khớp Giá
                best_std = self.step3_price_match(price)
                if best_std:
                    self.mapping_cache[f"{broker}:{raw_name}"] = {
                        "standard": best_std,
                        "status": "auto",
                        "last_price": price
                    }
                    log_file.write(f"✅ [STEP 3 - PRICE] {broker} : {raw_name} -> {best_std} (Giá: {price})\n")
                    success_count += 1
                    continue
                    
                # Rớt toàn bộ -> Chờ xử lý thủ công
                log_file.write(f"❌ [FAIL - UNMAPPED] {broker} : {raw_name} (Đã gọt thành: {clean_name}, Giá: {price}) -> Không tìm thấy mốc\n")
                fail_count += 1
                still_unmapped.append(sym)
                
            self.unmapped_symbols = still_unmapped
            
            log_file.write("=======================================\n")
            log_file.write(f"TỔNG KẾT: THÀNH CÔNG: {success_count} | THẤT BẠI: {fail_count}\n")

    def step6_save_and_deploy(self):
        data_by_std = {}
        for key, info in self.mapping_cache.items():
            broker, raw = key.split(":", 1)
            std = info["standard"]
            
            # Khóa mọi status thành History khi Deploy
            info["status"] = "history"
            
            if std not in data_by_std:
                data_by_std[std] = []
                
            data_by_std[std].append({
                "Broker": broker,
                "Raw Name": raw,
                "Standard Symbol": std,
                "Last Status": "history",
                "Last Price": self.live_prices.get(key, info.get("last_price", 0.0))
            })
            
        try:
            with pd.ExcelWriter(self.excel_config_file, engine='openpyxl') as writer:
                if not data_by_std:
                    pd.DataFrame({"Message": ["No mappings"]}).to_excel(writer, sheet_name="MAPPING")
                for std, rows in data_by_std.items():
                    safe_sheet = str(std)[:31]
                    df = pd.DataFrame(rows)
                    df.to_excel(writer, sheet_name=safe_sheet, index=False)
            return True
        except Exception as e:
            print(f"Lỗi lưu Excel: {e}")
            return False

    def get_delta(self, standard, current_price, key=None):
        """
        Nghiệp vụ sáng Thứ 2: Delta được tính bằng cách so sánh với giá đóng cửa Thứ 6 của chính nó nếu có,
        nếu không thì so sánh với giá trị Gốc.
        Khi Live update được bật, Delta được so với Live Gốc.
        """
        if not self.use_live_baseline and key and key in self.mapping_cache:
            last_price = self.mapping_cache[key].get("last_price", 0.0)
            if last_price > 0:
                return current_price - last_price # Tracking Nhảy GAP
                
        # Fallback Live
        baseline_key = f"Gốc:{standard}"
        baseline_price = self.live_prices.get(baseline_key, 0.0)
        if baseline_price > 0:
            return current_price - baseline_price
        return 0.0
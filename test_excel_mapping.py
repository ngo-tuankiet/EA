import pandas as pd
from mapping_core import MappingCore

def run_test_excel():
    excel_file = 'thong_ke_70_san.xlsx'
    print(f"Bắt đầu đọc dữ liệu từ file Excel mốc: {excel_file}...")
    
    try:
        # skiprows=2 (bỏ 2 dòng đầu), usecols=[1, 2] (chỉ lấy cột 1 là Sàn, cột 2 là Mã)
        df = pd.read_excel(excel_file, skiprows=2, usecols=[1, 2])
    except Exception as e:
        print(f"Lỗi khởi tạo hoặc không tìm thấy file Excel: {e}")
        return

    print(f"Đã đọc xong file với {len(df)} dòng dữ liệu thô. Tiến hành khởi tạo bộ lõi MappingCore...")
    
    # Khởi tạo Hệ thống lõi
    core = MappingCore()
    
    # Reset danh sách unmapped mẫu mặc định trong core
    core.unmapped_symbols = []
    
    valid_count = 0
    # Bước lọc dữ liệu NaN và đưa vào pipeline
    for index, row in df.iterrows():
        broker = str(row.iloc[0]).strip()
        symbol = str(row.iloc[1]).strip()
        
        # Bỏ qua dòng trống
        if broker == 'nan' or symbol == 'nan' or not broker or not symbol:
            continue
            
        valid_count += 1
        
        # Đưa dữ liệu vào danh sách xử lý. Giả lập price = 1.5 (giữa bid 1.0 và ask 2.0)
        core.unmapped_symbols.append({
            "broker": broker,
            "raw_name": symbol,
            "price": 1.5 
        })
        
    print(f"Đã làm sạch mốc 1: Đưa {valid_count} mã vào hệ thống quét tự động 5 bước...")
    
    # ==============================================================
    # GỌI HÀM XỬ LÝ QUY TRÌNH CHÍNH
    # Tự động qua các step: Clean -> History Match -> Price Match
    # ==============================================================
    core.run_auto_mapping_pipeline()
    
    # Tính toán con số thống kê lưu vào bộ đệm (mapping_cache) và chờ thủ công (unmapped_symbols)
    mapped_count = len(core.mapping_cache)
    unmapped_count = len(core.unmapped_symbols)
    
    print("\n" + "="*50)
    print("📊 BÁO CÁO KẾT QUẢ TEST MAPPING 5 BƯỚC (Mock Data)")
    print("="*50)
    print(f"✅ Số mã CHUẨN HÓA THÀNH CÔNG (Auto, History, Price): {mapped_count}")
    print(f"⚠️ Số mã CHỜ XỬ LÝ THỦ CÔNG (Chưa khớp):            {unmapped_count}")
    
    # Thống kê lượng thành công chi tiết theo Sàn
    thong_ke_san = {}
    for key, info in core.mapping_cache.items():
        # Định dạng key là "Broker:RawName"
        broker = key.split(":")[0]
        thong_ke_san[broker] = thong_ke_san.get(broker, 0) + 1
        
    print("\n[CHI TIẾT MAPPED THEO SÀN]")
    for san, count in sorted(thong_ke_san.items(), key=lambda k: k[1], reverse=True):
        print(f" 🔹 {san:<20}: {count} mã")
    print("="*50)

if __name__ == "__main__":
    run_test_excel()

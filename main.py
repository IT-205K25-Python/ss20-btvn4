# PHÂN TÍCH THIẾT KẾ (CODE REVIEW & ARCHITECTURE)

# 1. Refactoring Plan (Kế hoạch tái cấu trúc):
# - Chuẩn đặt tên (PEP 8): Mọi biến và hàm (roster_list, calculate_actual_pay) đều dùng snake_case. 
# - Single Responsibility (SRP): Tách riêng logic tính toán lương thực nhận ra hàm calculate_actual_pay để không làm hàm in báo cáo bị phình to, đồng thời dễ viết Unit Test.
# - Docstrings: Mọi hàm đều có comment mô tả ngắn gọn chức năng ngay dưới tên hàm để code tự giải thích luồng chạy.

# 2. Logging Strategy (Chiến lược ghi log):
# - File lưu trữ: roster_app.log.
# - Format chuẩn: [%(asctime)s] - [%(levelname)s] - %(message)s.
# - Cấp độ: INFO (Ghi nhận thao tác xem, thêm, sửa thành công), WARNING (Ghi nhận lỗi nhập sai của HLV như trùng ID, nhập chữ vào ô tiền), ERROR (Báo lỗi dữ liệu hệ thống như mất key salary).

# 3. Phân tích I/O & Luồng xử lý cho hàm update_player_status:
# - Input: Tham số roster_list. Dữ liệu nhập từ HLV gồm player_id, lựa chọn (1 hoặc 2), và giá trị cập nhật (lương mới hoặc trạng thái mới).
# - Output: Cập nhật trực tiếp vào bộ nhớ của roster_list, in ra thông báo thành công hoặc báo lỗi nếu có.
# - Exceptions (Bẫy lỗi): Dùng try...except ValueError để chặn tình huống HLV gõ chữ vào ô nhập lương mới. Nếu sai, bắt nhập lại thay vì văng app.
# - Pseudocode (Mã giả):
#   + Nhận ID, strip() và upper() để làm sạch chuỗi.
#   + Tìm ID trong roster_list. Nếu không có -> In lỗi, ghi WARNING log, dừng.
#   + In thông tin hiện tại, hỏi muốn sửa lương hay trạng thái.
#   + Nếu sửa lương: Bẫy lỗi nhập liệu (phải là số dương), cập nhật, ghi INFO log.
#   + Nếu sửa trạng thái: Cho chọn Active/Benched, cập nhật, ghi INFO log.

# 4. Edge Cases (Bẫy dữ liệu):
# - Dữ liệu rỗng: Hàm display_roster và calculate_actual_pay dùng p.get("status", "Unknown") để không bị KeyError nếu API trả về thiếu trường status. Hàm tính lương có try...except KeyError nếu mất trường salary.
# - Lỗi logic ẩn: Hàm phụ trợ tính lương chia đôi (0.5) lương gốc nếu status là "Benched" để tính chuẩn tiền thực nhận.

import logging

# Cấu hình logging
logging.basicConfig(
    filename='roster_app.log',
    level=logging.INFO,
    format='[%(asctime)s] - [%(levelname)s] - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S,%f'[:-3]
)

# Dữ liệu ban đầu
roster = [
    {"player_id": "P01", "name": "Faker", "role": "Mid Lane", "salary": 5000.0, "status": "Active"},
    {"player_id": "P02", "name": "Oner", "role": "Jungle", "salary": 3500.0, "status": "Active"},
    {"player_id": "P03", "name": "Ruler", "role": "ADC", "salary": 6000.0, "status": "Benched"}
]

def calculate_actual_pay(player_dict):
    """Tính lương thực nhận: Active 100%, Benched 50%."""
    try:
        base_salary = float(player_dict["salary"])
        status = player_dict.get("status", "Unknown")
        
        if status == "Benched":
            return base_salary * 0.5
        return base_salary
    except KeyError:
        raise KeyError("Missing salary key")
    except ValueError:
        raise ValueError("Invalid salary format")

def display_roster(roster_list):
    """Chức năng 1: Xem đội hình thi đấu hiện tại."""
    logging.info("Coach viewed the team roster.")
    
    if not roster_list:
        print("Đội hình hiện đang trống.")
        return
        
    print("\n--- ĐỘI HÌNH RIKKEI ESPORTS ---")
    print(f"{'ID':<8} | {'Tên tuyển thủ':<20} | {'Vị trí':<15} | {'Lương':<12} | {'Trạng thái'}")
    
    for p in roster_list:
        status = p.get("status", "Unknown")
        name_display = f"{p['name']} [DỰ BỊ]" if status == "Benched" else p['name']
        
        try:
            salary_str = f"{p['salary']:,.1f}"
        except KeyError:
            salary_str = "N/A"
            
        print(f"{p['player_id']:<8} | {name_display:<20} | {p.get('role', 'N/A'):<15} | {salary_str:<12} | {status}")

def sign_player(roster_list):
    """Chức năng 2: Chiêu mộ tuyển thủ mới."""
    print("\n--- CHIÊU MỘ TUYỂN THỦ MỚI ---")
    
    player_id = input("Nhập mã tuyển thủ: ").strip().upper()
    
    if any(p.get("player_id") == player_id for p in roster_list):
        print(f"\nLỗi: Mã tuyển thủ {player_id} đã tồn tại.")
        logging.warning(f"Failed to sign player - Duplicate player ID {player_id}")
        return
        
    name = input("Nhập tên tuyển thủ: ").strip()
    role = input("Nhập vị trí thi đấu: ").strip()
    
    while True:
        try:
            salary_input = input("Nhập mức lương hàng tháng: ")
            salary = float(salary_input)
            if salary <= 0:
                print("\nLương phải là số dương. Vui lòng nhập lại.")
                continue
            break
        except ValueError:
            print("\nLương phải là số. Vui lòng nhập lại.")
            logging.warning("Failed to sign player - Invalid salary input")
            
    new_player = {
        "player_id": player_id,
        "name": name,
        "role": role,
        "salary": salary,
        "status": "Active"
    }
    roster_list.append(new_player)
    
    print(f"\nThành công: Đã chiêu mộ tuyển thủ {name}.")
    logging.info(f"Signed new player {name} with salary {salary}")

def update_player_status(roster_list):
    """Chức năng 3: Cập nhật lương & Trạng thái thi đấu."""
    print("\n--- CẬP NHẬT LƯƠNG & TRẠNG THÁI THI ĐẤU ---")
    player_id = input("Nhập mã tuyển thủ cần cập nhật: ").strip().upper()
    
    target_player = next((p for p in roster_list if p.get("player_id") == player_id), None)
    
    if not target_player:
        print(f"\nKhông tìm thấy tuyển thủ mang mã {player_id}.")
        logging.warning(f"Failed to update player - Player ID {player_id} not found")
        return
        
    print(f"\nTuyển thủ: {target_player['name']}")
    print(f"Vị trí: {target_player['role']}")
    print(f"Lương hiện tại: {target_player['salary']:,.1f}")
    print(f"Trạng thái hiện tại: {target_player['status']}")
    
    print("\nBạn muốn cập nhật:")
    print("1. Cập nhật lương")
    print("2. Cập nhật trạng thái thi đấu")
    
    choice = input("Chọn chức năng cập nhật (1-2): ").strip()
    
    if choice == '1':
        while True:
            try:
                new_salary = float(input("Nhập mức lương mới: "))
                if new_salary <= 0:
                    print("\nLương phải là số dương. Vui lòng nhập lại.")
                    continue
                break
            except ValueError:
                print("\nLương phải là số. Vui lòng nhập lại.")
                
        old_salary = target_player['salary']
        target_player['salary'] = new_salary
        print(f"\nThành công: Đã cập nhật lương cho tuyển thủ {player_id}.")
        logging.info(f"Updated player {player_id} salary from {old_salary} to {new_salary}")
        
    elif choice == '2':
        print("\nChọn trạng thái mới:")
        print("1. Active")
        print("2. Benched")
        status_choice = input("Nhập lựa chọn trạng thái (1-2): ").strip()
        
        if status_choice == '1':
            target_player['status'] = "Active"
            print(f"\nThành công: Đã cập nhật trạng thái cho tuyển thủ {player_id}.")
            logging.info(f"Updated player {player_id} status to Active")
        elif status_choice == '2':
            target_player['status'] = "Benched"
            print(f"\nThành công: Đã cập nhật trạng thái cho tuyển thủ {player_id}.")
            logging.info(f"Updated player {player_id} status to Benched")
        else:
            print("\nLựa chọn không hợp lệ.")
    else:
        print("\nLựa chọn không hợp lệ.")

def generate_payroll_report(roster_list):
    """Chức năng 4: Báo cáo quỹ lương hàng tháng."""
    if not roster_list:
        print("\n--- BÁO CÁO QUỸ LƯƠNG HÀNG THÁNG ---")
        print("Đội hình hiện đang trống. Tổng quỹ lương: 0.0")
        logging.info("Generated monthly payroll report. Total: 0.0")
        return

    print("\n--- BÁO CÁO QUỸ LƯƠNG HÀNG THÁNG ---")
    print(f"{'ID':<8} | {'Tên tuyển thủ':<15} | {'Trạng thái':<10} | {'Lương gốc':<12} | {'Lương thực nhận'}")
    
    total_payroll = 0.0
    error_occurred = False
    
    for p in roster_list:
        try:
            actual_pay = calculate_actual_pay(p)
            base_salary = float(p["salary"])
            status = p.get("status", "Unknown")
            
            print(f"{p['player_id']:<8} | {p['name']:<15} | {status:<10} | {base_salary:<12,.1f} | {actual_pay:,.1f}")
            total_payroll += actual_pay
            
        except KeyError as e:
            error_occurred = True
            logging.error(f"Missing key while generating payroll report: {e.args[0]}")
            
    if error_occurred:
        print("Lỗi: Một tuyển thủ đang bị thiếu dữ liệu.")
        
    print(f"Tổng quỹ lương hàng tháng: {total_payroll:,.1f}")
    
    if not error_occurred:
        logging.info(f"Generated monthly payroll report. Total: {total_payroll}")

def main():
    while True:
        print("\nHỆ THỐNG QUẢN LÝ ĐỘI HÌNH RIKKEI ESPORTS")
        print("1. Xem đội hình thi đấu hiện tại")
        print("2. Chiêu mộ tuyển thủ mới")
        print("3. Cập nhật lương & Trạng thái thi đấu")
        print("4. Báo cáo quỹ lương hàng tháng")
        print("5. Thoát hệ thống")
        
        choice = input("Chọn chức năng (1-5): ").strip()
        
        if choice == '1':
            display_roster(roster)
        elif choice == '2':
            sign_player(roster)
        elif choice == '3':
            update_player_status(roster)
        elif choice == '4':
            generate_payroll_report(roster)
        elif choice == '5':
            logging.info("System closed and exited.")
            print("\nĐang thoát hệ thống. Tạm biệt!")
            break
        else:
            print("\nLựa chọn không hợp lệ. Vui lòng nhập từ 1 đến 5.")

if __name__ == "__main__":
    main()


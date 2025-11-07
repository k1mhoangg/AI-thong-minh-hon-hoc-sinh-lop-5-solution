import socket
import time
import os

HOST = "instance-ctf.bkisc.com"
PORT = 51002

ANSWERS_FILE = "answers.txt"
EXPECTED_FILE = "expected_answers.txt"  # Tùy chọn dùng

# Đọc expected (nếu có)
expected = {}
if os.path.exists(EXPECTED_FILE):
    with open(EXPECTED_FILE, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line and "|" in line:
                q, a = line.split("|", 1)
                expected[q] = a

# Đọc fallback answers
with open(ANSWERS_FILE, "r", encoding="utf-8") as f:
    fallback_answers = [line.strip() for line in f.readlines()]

s = socket.socket()
s.connect((HOST, PORT))

def recv_line():
    data = b""
    while not data.endswith(b"\n"):
        try:
            chunk = s.recv(1)
            if not chunk:
                return None
            data += chunk
        except:
            return None
    return data.decode(errors='ignore').strip()

print("BẮT ĐẦU GỬI ĐÁP ÁN → TỰ ĐỘNG GHI & LÀM LẠI KHI SAI")

current_question = None
question_key = None
i = 0

while i < 100:
    line = recv_line()
    if line is None:
        print("Kết nối lỗi! Đóng kết nối.")
        s.close()
        exit()

    # Phát hiện prompt câu hỏi
    if line.startswith(">>>"):
        current_question = line[3:].strip()
        question_key = current_question

        # Ưu tiên expected
        if question_key in expected:
            ans = expected[question_key]
            print(f"[{i+1:3d}/100] [EXPECTED] Câu hỏi: {current_question}")
            print(f"          → Dùng đáp án đã biết: {ans}")
        else:
            ans = fallback_answers[i % len(fallback_answers)]
            print(f"[{i+1:3d}/100] [FALLBACK] Câu hỏi: {current_question}")
            print(f"          → Gửi đáp án: {ans}")

        s.sendall(f"{ans}\n".encode())
        i += 1
        continue  # Chờ phản hồi

    # Kiểm tra flag
    if "BKISC{" in line:
        print("\n" + line)
        s.close()
        exit()

    # Xử lý lỗi: lấy Expected và ghi vào answers.txt
    if "Wrong" in line or "failed" in line:
        print(f"\n❌ SAI TẠI CÂU {i}")
        print(f"   Câu hỏi: {current_question}")
        print(f"   Đáp án đã gửi: {ans}")
        print(f"   Phản hồi server: {line}")

        # Trích xuất Expected answer
        expected_ans = None
        if "Expected:" in line:
            try:
                expected_ans = line.split("Expected:")[1].strip().split()[0]
                expected_ans = expected_ans.rstrip(".,!?")  # Làm sạch
            except:
                expected_ans = None

        if expected_ans and current_question:
            # Ghi vào answers.txt: >>> question
            entry = f">>> {current_question}"
            with open(ANSWERS_FILE, "a", encoding="utf-8") as f:
                f.write(entry + "\n")
            print(f"   [GHI MỚI] Đã thêm vào answers.txt: {entry}")
            print(f"             Đáp án đúng: {expected_ans}")

            # Cập nhật expected (nếu dùng)
            expected[question_key] = expected_ans
            with open(EXPECTED_FILE, "a", encoding="utf-8") as f:
                f.write(f"{question_key}|{expected_ans}\n")

        # Đóng kết nối và restart
        s.close()
        print("\n" + "="*60)
        print("TỰ ĐỘNG KHỞI ĐỘNG LẠI TỪ ĐẦU...")
        print("="*60 + "\n")
        time.sleep(1)

        # Tạo kết nối mới
        s = socket.socket()
        s.connect((HOST, PORT))
        i = 0  # Reset về câu 1
        current_question = None
        continue

    # Nếu đúng (không lỗi) → lưu expected nếu chưa có
    elif current_question and question_key not in expected:
        # Giả sử không có "Wrong" → đúng
        expected[question_key] = ans
        with open(EXPECTED_FILE, "a", encoding="utf-8") as f:
            f.write(f"{question_key}|{ans}\n")
        print(f"   [LƯU EXPECTED] {question_key} → {ans}")

    time.sleep(0.03)

s.close()
print("HOÀN THÀNH! Không còn lỗi.")
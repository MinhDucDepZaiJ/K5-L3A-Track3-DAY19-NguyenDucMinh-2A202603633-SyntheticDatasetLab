# Team

LAB 19 · Dataset từ environment của bạn. Nhóm 1–3 người · 105 phút trong buổi · nộp 12:45–13:00.

Hai phần: **environment** (task + verifier) và **dataset** (sinh → chấm → lọc). Nộp ba thứ: code, dataset, README một trang. Cách chấm: [RUBRIC.md](RUBRIC.md).

## Thông tin nhóm

- Tên nhóm (`TenNhom`, không dấu, không khoảng trắng): `NguyenDucMinh` (cá nhân)
- Lớp: `L3A`
- Nơi nộp (repo, notebook hoặc thư mục; hình thức tự do, miễn người khác mở ra và hiểu được): Thư mục bài Day 19 trong gói ZIP.
- Task nhóm chọn: Tìm đường trên lưới 5×5 hoặc 6×6 có ô cản và ngân sách chi phí.

## Thành viên

Họ tên đầy đủ và MSSV của mọi thành viên. Nhóm một người chỉ điền dòng 1; nhóm hai người để trống dòng 3.

Vai do nhóm tự chia theo hai phần của lab:

- **Environment:** task, `reset` / action / `step`, chỗ model làm việc.
- **Verifier:** code trả PASS hoặc FAIL kèm lý do, và một ca đã thử lừa verifier (kết quả, và cách vá nếu lách được).
- **Dataset và README:** số lượt sinh, số giữ, vài mẫu bị loại kèm lý do, giới hạn còn thiếu.

| STT | Họ và tên | MSSV | Vai |
| --: | --------- | ---- | --- |
|   1 | Nguyễn Đức Minh | 2A202603633 | Environment, verifier, dataset và báo cáo |
|   2 |           |      |     |
|   3 |           |      |     |

## Cá nhân

Mỗi thành viên tự viết một mục bên dưới (chép mẫu, đổi tiêu đề thành họ tên không dấu và MSSV, ví dụ `## NguyenVanAn-20241234`).

## NguyenDucMinh-2A202603633

### Phần việc phụ trách

Phụ trách cả hai phần của bài cá nhân. [Environment và verifier](lab/environment.py), [sinh và lọc dataset](lab/generate.py), [kiểm thử](lab/test_lab.py) và [báo cáo kết quả](KET_QUA_DAY19.md).

### Đóng góp cụ thể

- Task yêu cầu đi từ góc trên trái đến góc dưới phải. Verifier phát lại từng bước, tự tính chi phí và kiểm tra đường đi hợp lệ trong ngân sách.
- Ca thử lách gửi trực tiếp đối tượng tự khai PASS và chi phí bằng 0. Verifier từ chối với `invalid_format`. Ca nối bước sau khi tới đích bị từ chối với `trailing_actions`.
- Chạy 30 task, mỗi task 6 lượt. Giữ 86/180 lượt (47,8%) và loại 94 lượt, gồm 78 lượt vượt ngân sách và 16 lượt chưa đến đích.
- ChatGPT Codex hỗ trợ triển khai, kiểm thử và soạn báo cáo. Đã chạy lại các lệnh sinh dữ liệu và kiểm thử trên máy cá nhân trong VS Code.

### Bằng chứng

[Dữ liệu giữ](data/kept.jsonl), [dữ liệu loại](data/rejected.jsonl), [thống kê](data/metrics.json) và [log kiểm thử](results/verification.txt).

```powershell
python -m lab.generate --out data
python -m unittest lab.test_lab -v
```

Kết quả chạy trên máy cá nhân: 180 lượt, 86 giữ, 94 loại và 3 nhóm test đạt. Bài dùng policy heuristic có seed chạy offline. Chưa chạy LLM, huấn luyện mô hình hoặc đánh giá khả năng tổng quát hóa.

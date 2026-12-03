# Day 19 · Dataset tổng hợp cho bài toán tìm đường có ngân sách

**Nguyễn Đức Minh · 2A202603633**

Agent nhận lưới chi phí 5×5 hoặc 6×6 và đề xuất danh sách bước N/S/W/E từ góc trên trái đến góc dưới phải. Ô 0 là tường. Chi phí bằng tổng trọng số các ô đi vào, bỏ qua ô xuất phát. Bài toán phù hợp để kiểm tra khả năng lập kế hoạch với ràng buộc có thể chấm bằng code. [Đề gốc](README.md) · [Rubric](RUBRIC.md) · [Guide](guide/index.html)

## Phần 1 · Environment và verifier

[environment.py](lab/environment.py) tạo lưới theo seed. Dijkstra kiểm tra khả năng giải và đặt ngân sách bằng chi phí tối ưu cộng 3. Verifier replay từng hành động từ state ban đầu và tự tính chi phí. Để PASS, đường đi phải đến đích trong ngân sách, tránh tường, không ra khỏi lưới, không lặp ô và kết thúc ngay tại đích. Chi phí vào ô dương nên loại chu trình vẫn bảo toàn khả năng tìm đường hợp lệ.

[Test verifier](lab/test_lab.py) xác nhận đường đi đúng ngân sách được chấp nhận. 11 ca sai bị loại, gồm tự khai PASS hoặc chi phí, đường rỗng, sai kiểu, vượt biên, xuyên tường, vòng lặp, vượt ngân sách và nối bước sau đích. Mỗi ca có mã lý do trong [log](results/verification.txt). Dijkstra có đường đi hợp lệ cho cả 30 task chính thức.

## Phần 2 · Sinh, chấm và lọc dataset

[generate.py](lab/generate.py) chạy policy offline chọn bước theo chi phí ô, khoảng cách Manhattan và nhiễu có seed. Policy dùng lưới quan sát được và không lấy đường đi tham chiếu. Mỗi lượt được verifier chấm độc lập. Các lượt PASS vào `kept.jsonl`, các lượt FAIL vào `rejected.jsonl`. Hai tệp lưu toàn bộ lượt, kể cả những lượt cùng task cho cùng chuỗi hành động.

| Lần chạy | Task × lượt | Giữ | Loại | Tỉ lệ PASS | Task có cả PASS và FAIL |
| --- | ---: | ---: | ---: | ---: | ---: |
| Pilot · seed 10–19 | 10 × 4 | 17 | 23 | 42,5% | 5/10 |
| Chính thức · seed 100–129 | 30 × 6 | 86 | 94 | 47,8% | 24/30 |

Chính thức có 27/30 task với ít nhất một PASS. Trong 94 lượt loại, 78 vượt ngân sách và 16 chưa tới đích. Mỗi dòng JSONL ghi task, seed của task và policy, danh sách bước, chi phí tham chiếu và verdict. Tỉ lệ PASS lấy số dòng giữ chia tổng số dòng giữ và loại. Số task có cả hai kết quả được đếm theo `task_id` xuất hiện ở cả hai tệp. [Mẫu giữ](data/kept.jsonl) · [Mẫu loại và lý do](data/rejected.jsonl) · [Số liệu](data/metrics.json) · [Pilot](results/pilot.json)

## Chạy lại trong VS Code

Mở thư mục chứa README này và chạy các lệnh trong terminal. Đã kiểm tra bằng Python 3.12.16. Chỉ dùng thư viện chuẩn.

```powershell
python -m lab.generate --out data
python -m unittest lab.test_lab -v
python -m lab.generate --first-seed 10 --tasks 10 --attempts 4 --out pilot
```

Bộ test chạy lại solver, kiểm tra 12 ca biên và chấm lại mọi dòng trong dataset. Hai lần sinh chính thức độc lập cho ba tệp đầu ra giống hệt nhau.

## Giới hạn và nguồn

Policy heuristic chạy offline. Chưa chạy LLM, chưa huấn luyện mô hình trên dataset và chưa đo khả năng tổng quát hóa. Tỉ lệ PASS phản ánh policy và nhóm seed trên, kiểu lưới còn đơn giản, 86 lượt giữ có thể chứa đường đi trùng. Khi dùng làm dữ liệu train/eval, cần chia theo task hoặc lưới và giữ chi phí tham chiếu ngoài đầu vào của agent để tránh rò nhãn. ChatGPT Codex hỗ trợ triển khai, chạy kiểm tra và ghi báo cáo dựa trên đề Day 19 đính kèm.

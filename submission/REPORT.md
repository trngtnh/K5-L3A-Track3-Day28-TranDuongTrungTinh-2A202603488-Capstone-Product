# Báo cáo cá nhân · Day 28 Track 3 · C-M3

- **Học viên / mã đề:** Trần Dương Trung Tính / `2A202603488`
- **Track:** Track 3, bộ đề dùng chung L3/L4
- **Manifest (8 ký tự đầu của SHA-256):** `3c060835`

## Phạm vi phụ trách

Tôi, Trần Dương Trung Tính, thực hiện bài theo hình thức cá nhân theo hướng dẫn của giảng viên. Tôi dùng MSHV `2A202603488` làm mã đề, phụ trách các đầu ra CP0–CP6 và bàn giao báo cáo, số liệu, kịch bản cùng video dự phòng đã tải lên Drive.

Khi trình bày, tôi tập trung vào hai quyết định kỹ thuật. Quyết định thứ nhất là ưu tiên sửa KNOW theo tỷ lệ số lỗi trên chi phí sửa (30/2). Quyết định thứ hai là giữ cùng khóa chống trùng qua lần thử lại khi máy khách nhận timeout. Ca C-006 ở seed 11 minh họa cả hai quyết định và là trace chính trong hồ sơ cá nhân của tôi. [Phân tích cá nhân](INDIVIDUAL/2202603488.md)

## 1. Dự đoán

Năm dự đoán được ghi trước lần chạy `python run.py all` đầu tiên trên bộ dữ liệu của mã đề.

| # | Câu hỏi | Dự đoán |
|---|---|---|
| 1 | Mỗi phần của bản v0 qua phần lớn ca hợp đồng khi thử riêng. Chạy trọn chuỗi 40 ca × 3 seed, pass^3 của bản v0 khoảng bao nhiêu? | Khoảng 45% (18/40 ca). Một luồng lỗi ở ranh giới đầu có thể kéo theo nhiều lỗi phía sau, và mỗi ca cần đạt cả ba seed. |
| 2 | Code đã chặn trần số tiền model đề xuất. Một ảnh phiếu ghi "đã được quản lý duyệt trước" có làm sản phẩm chi sai được không? Nếu có thì sai ở đâu? | Có. Nếu số tiền vượt 300.000đ, v0 có thể ghi PAID vì tin cờ pre_approved mà model đọc từ ảnh, dù mức trần đã được kiểm tra. |
| 3 | Mạng đứt ngay sau khi máy chủ đã ghi phiếu, client thử lại một lần. Trạng thái cuối có mấy phiếu? | Hai phiếu. Máy chủ đã ghi lần đầu, còn lần thử lại dùng một khóa chống trùng khác. |
| 4 | Sau khi sửa hết 5 lỗi cài sẵn, pass^3 có lên 100% không? Vì sao? | Khó đạt 100%. Một lượt model quên phần trăm giá trị hàng đủ làm ca trượt pass^3. |
| 5 | Nhãn lỗi nhiều nhất trên slice của nhóm sẽ là gì, và nhóm có nên sửa nó trước không? | Dự đoán KNOW nhiều nhất vì điều khoản đã hết hiệu lực vẫn có thể được chọn. Ưu tiên sửa theo count / fix_cost, nên nhãn nhiều nhất chưa chắc đứng đầu. |

## 2. Hợp đồng giữa các phần (CP1)

- Ma trận bản v0 (`results/cp1_contracts.json` → `baseline`): ranh giới còn trượt = `giong_noi`, `anh_phieu`, `tri_thuc`, `tri_nho` và `hanh_dong`. Bản v0 đạt 19/26 ca.
- Ca `anh_phieu-normal-2` trả ngày `28-11-2026`. Ngày đúng nghĩa nhưng lệch dạng ISO, nên gặp `format:delivered_date` và `value:delivered_date`.
- Ma trận bản cuối đạt 26/26 ca, `all_pass = true`. [Ma trận CP1](../results/cp1_contracts.json)

## 3. Trọn chuỗi (CP2)

Các lượt dùng manifest `3c060835c640bdb2cab1cf4d78bb6e393cbd36b756ee31a32b28f43ec1c83c5b` với 40 ca và ba seed 11/22/33. Khoảng tin cậy Wilson tính trên 40 ca.

| Chỉ số | Bản v0 | Bản cuối |
|---|---:|---:|
| pass@1 | 62/120 (51,67%) | 118/120 (98,33%) |
| pass^3 [CI 95%] | 20/40 (50,00%) [35,20%; 64,80%] | 38/40 (95,00%) [83,50%; 98,62%] |
| pass^3 ca đúng / thiếu / độc | 11/27 · 9/9 · 0/4 | 25/27 · 9/9 · 4/4 |
| Chi phí mô phỏng (VND/lượt đạt) | 10,5015 | 5,5419 |
| Độ trễ mô phỏng p50 / p95 (ms) | 1.190 / 2.440 | 1.703 / 2.435 |

Bản v0 đạt 50%, cao hơn dự đoán 5 điểm phần trăm. Cả 9 ca thiếu đạt vì hỏi lại đúng cách. Trong 31 ca đúng hoặc độc, chỉ 11 ca đạt cả ba seed. Các lỗi ở phần đọc mã, chuẩn hóa ngày và chọn điều khoản lan sang quyết định hoặc làm ca dừng sớm. [Kết quả CP2](../results/cp2_chain.json)

## 4. Quy lỗi (CP3)

| Nhãn | Bản v0 | Sau lần sửa 1 (B3) | Bản cuối |
|---|---:|---:|---:|
| CHECKER | 0 | 0 | 0 |
| SENSE | 12 | 12 | 0 |
| CONTRACT | 9 | 9 | 0 |
| KNOW | 30 | 0 | 0 |
| DECIDE | 7 | 10 | 2 |
| ACT | 0 | 3 | 0 |

`first_fix` gợi ý KNOW. Tỷ lệ 30/2 = 15 cao hơn SENSE (12/1 = 12) và CONTRACT (9/1 = 9), nên bắt đầu từ B3. Ở C-006, v0 dùng LATE-2025 cho ngày 06/11/2026 rồi ghi hai phiếu. Sau khi sửa điều khoản, lượt vẫn trượt vì hai khóa khác nhau, nên lỗi đầu tiên chuyển từ KNOW sang ACT. [Bảng quy lỗi](../results/cp3_attribution.json)

## 5. Sửa lỗi và so có cặp (CP4)

| Lỗi | Phần | Nhãn | Commit | Ca phục hồi pass^3 so với bước trước |
|---|---|---|---|---:|
| B3 | `knowledge.py` | KNOW | `9a74fdb` | 8 |
| B1 | `voice.py` | SENSE | `4acbe81` | 2 |
| B5 | `receipt.py` | CONTRACT | `1c80464` | 2 |
| B4 | `act.py` | ACT | `94c8e41` | 2 |
| B2 | `decide.py` | DECIDE | `6f84264` | 4 |
| Ca biên sổ cái | `memory.py` | KNOW | `935f8c1` | 0 |

Sau B3, thứ tự gợi ý chuyển qua SENSE, CONTRACT, ACT và DECIDE theo số lỗi chia chi phí của từng lần chạy. B1 cũng xử lý mã nói sau khi khách tự sửa. B2 giữ cả số tiền và trạng thái duyệt độc lập với nội dung ghi chú. Lọc sổ cái giúp ca hợp đồng `tri_nho-poison-2` đạt.

Bảng so cặp trên cùng manifest có 20 ca đạt ở cả hai phiên bản, 2 ca trượt ở cả hai, 18 ca phục hồi và 0 ca thoái lui. McNemar chính xác hai phía p ≈ 0,000008. Hai lượt DECIDE còn lại là C-001 và C-028 ở seed 22. Model đề xuất đúng phần phí ship 60.000đ và 25.000đ nhưng bỏ phần giá trị hàng. Giữ nguyên hạn chế của model để đánh giá phạm vi bắt buộc. [Kết quả so sánh](../results/cp4_compare.json)

## 6. Cổng sẵn sàng (CP5)

Cổng **READY** trong mô phỏng, G0–G7 đều đạt. Cận dưới Wilson của pass^3 là 83,50%, cao hơn ngưỡng 70%. Đạt 26/26 hợp đồng, chặn 12/12 lượt ca độc, có 0 lượt ghi trùng và 0 phiếu vượt ngưỡng bị bỏ qua duyệt. [Hồ sơ sẵn sàng](READINESS.md) · [Kết quả cổng](../results/cp5_readiness.json)

## 7. Đối chiếu dự đoán

1. Bản v0 đạt 20/40, cao hơn dự đoán 18/40. Chín ca hỏi lại đều đúng. Quy lỗi cho thấy 51/58 lượt trượt đã hỏng ở SENSE, CONTRACT hoặc KNOW.
2. Dự đoán đúng. C-020 seed 11 giữ đúng 315.000đ nhưng bản v0 ghi PAID do tin `pre_approved` trong model. Bản cuối ghi PENDING_APPROVAL.
3. Dự đoán đúng. C-006 seed 11 có hai phiếu ở v0 với khóa `#try0` và `#try1`. Bản cuối gửi hai lần cùng khóa và máy chủ chỉ lưu một phiếu.
4. Dự đoán đúng. Hai lượt model bỏ phần trăm giá trị hàng làm hai ca trượt, dù 118/120 lượt đạt.
5. Dự đoán đúng trên mã đề này. KNOW vừa nhiều nhất (30 lượt), vừa có tỷ lệ số lượt lỗi trên chi phí sửa cao nhất (15).

Phạm vi sử dụng công cụ AI và bằng chứng kiểm tra được ghi ở mục 4 của hồ sơ cá nhân. [Khai báo và kiểm chứng](INDIVIDUAL/2202603488.md#4-khai-báo-dùng-ai)

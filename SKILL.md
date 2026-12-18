---
name: fin-saas-arr-mrr-cohort-metrics
description: >-
  Kích hoạt khi: Doanh nghiệp phần mềm SaaS, EdTech, dịch vụ thuê bao B2B/B2C cần theo dõi sức khỏe tăng trưởng doanh thu định kỳ. Thiết lập hệ thống đo lường và báo cáo các chỉ số tài chính chuẩn SaaS và mô hình thuê bao (Subscription): MRR/ARR Waterfall, Gross & Net Revenue Retention (GRR/NRR), Churn theo Cohort, LTV/CAC và Rule of 40. Đầu ra: Bảng MRR/ARR Waterfall hàng tháng (Beginning -> New -> Expansion -> Contraction -> Churn -> Ending).
---

# Đo lường chỉ số tài chính SaaS (MRR, ARR, NRR, Churn Cohort)

> **Nhóm chuyên môn:** Tài chính Doanh nghiệp, Dòng tiền & Gọi vốn | **Repository:** `vbc-official/fin-saas-arr-mrr-cohort-metrics`

## 1. Khi nào kích hoạt
- Doanh nghiệp phần mềm SaaS, EdTech, dịch vụ thuê bao B2B/B2C cần theo dõi sức khỏe tăng trưởng doanh thu định kỳ.
- Cần tách bạch doanh thu thu trước cả năm (Deferred Revenue / Bookings) với doanh thu ghi nhận định kỳ hàng tháng (MRR).
- Chuẩn bị báo cáo chỉ số tăng trưởng cốt lõi cho nhà đầu tư công nghệ hoặc định giá doanh nghiệp SaaS.

## 2. Căn cứ pháp lý & Chuẩn nghiệp vụ
- Chuẩn mực ghi nhận doanh thu từ hợp đồng với khách hàng (IFRS 15 / VAS 14 về Doanh thu chưa thực hiện - TK 3387).
- Bộ chuẩn mực chỉ số SaaS (Bessemer Venture Partners, SaaS Capital, OpenView) về MRR, ARR, NRR và SaaS Magic Number.
- Nguyên tắc phân tích nhóm khách hàng theo thời điểm gia nhập (Cohort Analysis) để phát hiện suy giảm giữ chân.

## 3. Dữ liệu đầu vào cần thu thập
| Thông tin cần có | Mô tả & Yêu cầu cụ thể |
| :--- | :--- |
| **Dữ liệu hợp đồng thuê bao (Subscriptions)** | Mã khách hàng, gói dịch vụ, ngày bắt đầu - kết thúc, giá trị hợp đồng hàng tháng/năm, ngày nâng cấp/hủy gói. |
| **Dữ liệu hóa đơn & Thu tiền** | Số tiền khách trả trước (12 tháng, 24 tháng) để phân tách Cash Billings và MRR. |
| **Chi phí Sales & Marketing** | Tổng chi phí thu hút khách hàng mới theo từng tháng để tính Magic Number và CAC Payback. |
| **Giá vốn vận hành dịch vụ (COGS)** | Chi phí server/cloud (AWS/GCP), phí API bên thứ 3, lương đội ngũ Customer Support/Onboarding. |

## 4. Quy trình thực hiện từng bước
### Bước 1: Phân tách rạch ròi Bookings, Billings, Revenue và MRR/ARR
  - Chuẩn hóa quy tắc tính MRR: Hợp đồng trả trước 1 năm 120 triệu VND tương ứng MRR = 10 triệu/tháng (không tính dồn 120 triệu vào MRR tháng ký).
  - Loại trừ các khoản phí cài đặt một lần (One-time Setup/Implementation Fee) ra khỏi MRR.

### Bước 2: Xây dựng Thác nước MRR (MRR Movement Waterfall) hàng tháng
  - Phân rã biến động MRR hàng tháng thành 5 thành phần: Beginning MRR + New MRR (khách mới) + Expansion MRR (nâng gói/mua thêm user) - Contraction MRR (hạ gói) - Churned MRR (rời bỏ) = Ending MRR.
  - Tính Net New MRR = New + Expansion - Contraction - Churn.

### Bước 3: Tính tỷ lệ giữ chân doanh thu (GRR, NRR) và Logo Churn
  - Tính Gross Revenue Retention (GRR) để đo khả năng giữ doanh thu gốc (tối đa 100%) và Net Revenue Retention (NRR) bao gồm cả Expansion (>100% là xuất sắc).
  - Tách riêng Logo Churn (tỷ lệ khách hàng rời bỏ) và Revenue Churn (tỷ lệ doanh thu mất đi) để thấy tác động theo phân khúc khách hàng lớn/nhỏ.

### Bước 4: Lập Bảng phân tích Cohort (Cohort Retention Table)
  - Nhóm khách hàng theo tháng ký hợp đồng đầu tiên (Tháng 0 = 100%) và theo dõi tỷ lệ % khách hàng hoặc % MRR còn lại sau 3, 6, 12, 24 tháng.
  - Phát hiện điểm gãy giữ chân (ví dụ tháng thứ 3 hoặc tháng gia hạn năm 2) để cải thiện Onboarding và Customer Success.

### Bước 5: Đánh giá hiệu quả tăng trưởng tổng hợp (Rule of 40 & Magic Number)
  - Tính SaaS Gross Margin (mục tiêu >= 70-80%), SaaS Magic Number (hiệu quả chi tiêu S&M) và Rule of 40.
  - Tổng hợp Dashboard điều hành SaaS hàng tháng cho Ban giám đốc và Nhà đầu tư.

## 5. Công thức & Quy tắc kiểm soát
- ARR (Annual Recurring Revenue) = MRR cuối kỳ x 12.
- NRR (%) = (MRR đầu kỳ của nhóm khách cũ + Expansion - Contraction - Churn) / MRR đầu kỳ của nhóm khách cũ.
- GRR (%) = (MRR đầu kỳ của nhóm khách cũ - Contraction - Churn) / MRR đầu kỳ của nhóm khách cũ (luôn <= 100%).
- Rule of 40 = Tốc độ tăng trưởng doanh thu YoY (%) + Biên lợi nhuận EBITDA hoặc FCF (%). Chuẩn tốt >= 40%.
- SaaS Magic Number = [(Doanh thu định kỳ quý N - Doanh thu định kỳ quý N-1) x 4] / Chi phí S&M quý N-1 (mục tiêu >= 0.75 - 1.0).

## 6. Lỗi thường gặp & Checklist nghiệm thu
### Lỗi thực tế cần tránh
- [!] Gộp tiền thu trước hợp đồng 12 tháng vào MRR tháng hiện tại làm chỉ số tăng trưởng nhảy vọt giả tạo rồi tụt dốc tháng sau.
- [!] Trộn khách hàng mới vào công thức tính NRR khiến tỷ lệ giữ chân doanh thu bị thổi phồng trên 100% dù khách cũ đang rời bỏ hàng loạt.
- [!] Không tách biệt doanh thu phần mềm định kỳ (Recurring) với doanh thu dịch vụ tùy chỉnh/triển khai một lần (Services) khi định giá.

### Checklist đầu ra bắt buộc
- [ ] Bảng MRR/ARR Waterfall hàng tháng (Beginning -> New -> Expansion -> Contraction -> Churn -> Ending).
- [ ] Ma trận Cohort Retention (theo cả Logo và Revenue) 12-24 tháng.
- [ ] Bảng tổng hợp các chỉ số cốt lõi: ARR, NRR, GRR, CAC Payback, Gross Margin, Magic Number, Rule of 40.
- [ ] Quy định chuẩn hóa dữ liệu hợp đồng thuê bao giữa Sales, Billing và Kế toán (IFRS 15 / TK 3387).

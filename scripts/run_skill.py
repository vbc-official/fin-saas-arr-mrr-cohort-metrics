#!/usr/bin/env python3
"""Python runner and input validator for fin-saas-arr-mrr-cohort-metrics."""

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

SKILL_SPEC: Dict[str, Any] = json.loads(r"""{
  "id": "243",
  "slug": "fin-saas-arr-mrr-cohort-metrics",
  "title": "Đo lường chỉ số tài chính SaaS (MRR, ARR, NRR, Churn Cohort)",
  "description": "Thiết lập hệ thống đo lường và báo cáo các chỉ số tài chính chuẩn SaaS và mô hình thuê bao (Subscription): MRR/ARR Waterfall, Gross & Net Revenue Retention (GRR/NRR), Churn theo Cohort, LTV/CAC và Rule of 40.",
  "category": "Tài chính Doanh nghiệp, Dòng tiền & Gọi vốn",
  "language": "vi",
  "nd30Compliant": false,
  "inputsRequired": [
    {
      "field": "Dữ liệu hợp đồng thuê bao (Subscriptions)",
      "detail": "Mã khách hàng, gói dịch vụ, ngày bắt đầu - kết thúc, giá trị hợp đồng hàng tháng/năm, ngày nâng cấp/hủy gói."
    },
    {
      "field": "Dữ liệu hóa đơn & Thu tiền",
      "detail": "Số tiền khách trả trước (12 tháng, 24 tháng) để phân tách Cash Billings và MRR."
    },
    {
      "field": "Chi phí Sales & Marketing",
      "detail": "Tổng chi phí thu hút khách hàng mới theo từng tháng để tính Magic Number và CAC Payback."
    },
    {
      "field": "Giá vốn vận hành dịch vụ (COGS)",
      "detail": "Chi phí server/cloud (AWS/GCP), phí API bên thứ 3, lương đội ngũ Customer Support/Onboarding."
    }
  ],
  "workflowSteps": [
    {
      "stepTitle": "Phân tách rạch ròi Bookings, Billings, Revenue và MRR/ARR",
      "actions": [
        "Chuẩn hóa quy tắc tính MRR: Hợp đồng trả trước 1 năm 120 triệu VND tương ứng MRR = 10 triệu/tháng (không tính dồn 120 triệu vào MRR tháng ký).",
        "Loại trừ các khoản phí cài đặt một lần (One-time Setup/Implementation Fee) ra khỏi MRR."
      ]
    },
    {
      "stepTitle": "Xây dựng Thác nước MRR (MRR Movement Waterfall) hàng tháng",
      "actions": [
        "Phân rã biến động MRR hàng tháng thành 5 thành phần: Beginning MRR + New MRR (khách mới) + Expansion MRR (nâng gói/mua thêm user) - Contraction MRR (hạ gói) - Churned MRR (rời bỏ) = Ending MRR.",
        "Tính Net New MRR = New + Expansion - Contraction - Churn."
      ]
    },
    {
      "stepTitle": "Tính tỷ lệ giữ chân doanh thu (GRR, NRR) và Logo Churn",
      "actions": [
        "Tính Gross Revenue Retention (GRR) để đo khả năng giữ doanh thu gốc (tối đa 100%) và Net Revenue Retention (NRR) bao gồm cả Expansion (>100% là xuất sắc).",
        "Tách riêng Logo Churn (tỷ lệ khách hàng rời bỏ) và Revenue Churn (tỷ lệ doanh thu mất đi) để thấy tác động theo phân khúc khách hàng lớn/nhỏ."
      ]
    },
    {
      "stepTitle": "Lập Bảng phân tích Cohort (Cohort Retention Table)",
      "actions": [
        "Nhóm khách hàng theo tháng ký hợp đồng đầu tiên (Tháng 0 = 100%) và theo dõi tỷ lệ % khách hàng hoặc % MRR còn lại sau 3, 6, 12, 24 tháng.",
        "Phát hiện điểm gãy giữ chân (ví dụ tháng thứ 3 hoặc tháng gia hạn năm 2) để cải thiện Onboarding và Customer Success."
      ]
    },
    {
      "stepTitle": "Đánh giá hiệu quả tăng trưởng tổng hợp (Rule of 40 & Magic Number)",
      "actions": [
        "Tính SaaS Gross Margin (mục tiêu >= 70-80%), SaaS Magic Number (hiệu quả chi tiêu S&M) và Rule of 40.",
        "Tổng hợp Dashboard điều hành SaaS hàng tháng cho Ban giám đốc và Nhà đầu tư."
      ]
    }
  ],
  "rules": [
    "ARR (Annual Recurring Revenue) = MRR cuối kỳ x 12.",
    "NRR (%) = (MRR đầu kỳ của nhóm khách cũ + Expansion - Contraction - Churn) / MRR đầu kỳ của nhóm khách cũ.",
    "GRR (%) = (MRR đầu kỳ của nhóm khách cũ - Contraction - Churn) / MRR đầu kỳ của nhóm khách cũ (luôn <= 100%).",
    "Rule of 40 = Tốc độ tăng trưởng doanh thu YoY (%) + Biên lợi nhuận EBITDA hoặc FCF (%). Chuẩn tốt >= 40%.",
    "SaaS Magic Number = [(Doanh thu định kỳ quý N - Doanh thu định kỳ quý N-1) x 4] / Chi phí S&M quý N-1 (mục tiêu >= 0.75 - 1.0)."
  ],
  "pitfalls": [
    "Gộp tiền thu trước hợp đồng 12 tháng vào MRR tháng hiện tại làm chỉ số tăng trưởng nhảy vọt giả tạo rồi tụt dốc tháng sau.",
    "Trộn khách hàng mới vào công thức tính NRR khiến tỷ lệ giữ chân doanh thu bị thổi phồng trên 100% dù khách cũ đang rời bỏ hàng loạt.",
    "Không tách biệt doanh thu phần mềm định kỳ (Recurring) với doanh thu dịch vụ tùy chỉnh/triển khai một lần (Services) khi định giá."
  ],
  "checklist": [
    "Bảng MRR/ARR Waterfall hàng tháng (Beginning -> New -> Expansion -> Contraction -> Churn -> Ending).",
    "Ma trận Cohort Retention (theo cả Logo và Revenue) 12-24 tháng.",
    "Bảng tổng hợp các chỉ số cốt lõi: ARR, NRR, GRR, CAC Payback, Gross Margin, Magic Number, Rule of 40.",
    "Quy định chuẩn hóa dữ liệu hợp đồng thuê bao giữa Sales, Billing và Kế toán (IFRS 15 / TK 3387)."
  ]
}""")


def build_template() -> Dict[str, str]:
    """Create starter JSON keyed by every required field."""
    return {item["field"]: "" for item in SKILL_SPEC["inputsRequired"]}


def validate_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Validate input JSON against required fields."""
    missing: List[str] = []
    present: List[str] = []
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        val = payload.get(field)
        if val is None or (isinstance(val, str) and not val.strip()):
            missing.append(field)
        else:
            present.append(field)
    total = len(SKILL_SPEC["inputsRequired"])
    score = round((len(present) / total) * 100, 1) if total else 100.0
    return {
        "skill": SKILL_SPEC["slug"],
        "ready": len(missing) == 0,
        "readinessPercent": score,
        "presentFields": present,
        "missingFields": missing,
    }


def render_runbook(payload: Dict[str, Any]) -> str:
    """Render structured Markdown runbook from supplied inputs."""
    lines = [
        f"# Runbook: [{SKILL_SPEC['id']}] {SKILL_SPEC['title']}",
        f"- Category: {SKILL_SPEC['category']}",
        "",
        "## Provided Inputs",
    ]
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        lines.append(f"- **{field}**: {payload.get(field, '<missing>')}")
    lines.append("")
    lines.append("## Workflow Steps")
    for idx, step in enumerate(SKILL_SPEC["workflowSteps"], start=1):
        lines.append(f"{idx}. **{step['stepTitle']}**")
        for act in step["actions"]:
            lines.append(f"   - {act}")
    lines.append("")
    lines.append("## Checklist")
    for chk in SKILL_SPEC["checklist"]:
        lines.append(f"- [ ] {chk}")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=f"Runner for {SKILL_SPEC['slug']}")
    parser.add_argument("--info", action="store_true")
    parser.add_argument("--checklist", action="store_true")
    parser.add_argument("--template", metavar="FILE")
    parser.add_argument("--validate", metavar="FILE")
    parser.add_argument("--runbook", metavar="FILE")
    args = parser.parse_args()

    if args.template:
        out_path = Path(args.template)
        out_path.write_text(json.dumps(build_template(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Wrote starter input template to {out_path}")
        return 0
    if args.validate:
        data = json.loads(Path(args.validate).read_text(encoding="utf-8"))
        report = validate_payload(data)
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0 if report["ready"] else 2
    if args.runbook:
        data = json.loads(Path(args.runbook).read_text(encoding="utf-8"))
        print(render_runbook(data))
        return 0
    if args.checklist:
        for idx, chk in enumerate(SKILL_SPEC["checklist"], start=1):
            print(f"{idx}. [ ] {chk}")
        return 0

    print(json.dumps({
        "id": SKILL_SPEC["id"],
        "slug": SKILL_SPEC["slug"],
        "title": SKILL_SPEC["title"],
        "category": SKILL_SPEC["category"],
        "requiredInputCount": len(SKILL_SPEC["inputsRequired"]),
        "workflowStepCount": len(SKILL_SPEC["workflowSteps"]),
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())

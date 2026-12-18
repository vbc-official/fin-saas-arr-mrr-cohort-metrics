import fs from "node:fs";
import path from "node:path";

export interface SkillInputSpec {
  field: string;
  detail: string;
}

export interface WorkflowStepSpec {
  stepTitle: string;
  actions: string[];
}

export interface SkillSpecification {
  id: string;
  slug: string;
  title: string;
  description: string;
  category: string;
  language: string;
  inputsRequired: SkillInputSpec[];
  workflowSteps: WorkflowStepSpec[];
  rules: string[];
  pitfalls: string[];
  checklist: string[];
}

export interface ValidationSummary {
  slug: string;
  ready: boolean;
  readinessPercent: number;
  presentFields: string[];
  missingFields: string[];
}

export const SKILL_SPEC: SkillSpecification = {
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
};

export function createInputTemplate(): Record<string, string> {
  const template: Record<string, string> = {};
  for (const item of SKILL_SPEC.inputsRequired) {
    template[item.field] = "";
  }
  return template;
}

export function validateSkillInput(payload: Record<string, unknown>): ValidationSummary {
  const presentFields: string[] = [];
  const missingFields: string[] = [];
  for (const item of SKILL_SPEC.inputsRequired) {
    const raw = payload[item.field];
    const hasValue = raw !== undefined && raw !== null && String(raw).trim().length > 0;
    if (hasValue) presentFields.push(item.field);
    else missingFields.push(item.field);
  }
  const total = SKILL_SPEC.inputsRequired.length;
  const readinessPercent = total > 0 ? Math.round((presentFields.length / total) * 1000) / 10 : 100;
  return { slug: SKILL_SPEC.slug, ready: missingFields.length === 0, readinessPercent, presentFields, missingFields };
}

function runCli(): void {
  const args = process.argv.slice(2);
  if (args.includes("--checklist")) {
    console.log(SKILL_SPEC.checklist.map((item, idx) => `${idx + 1}. [ ] ${item}`).join("\n"));
    return;
  }
  const tplIdx = args.indexOf("--template");
  if (tplIdx !== -1 && args[tplIdx + 1]) {
    const outPath = path.resolve(args[tplIdx + 1]);
    fs.writeFileSync(outPath, JSON.stringify(createInputTemplate(), null, 2) + "\n", "utf8");
    console.log("Wrote template:", outPath);
    return;
  }
  const valIdx = args.indexOf("--validate");
  if (valIdx !== -1 && args[valIdx + 1]) {
    const parsed = JSON.parse(fs.readFileSync(path.resolve(args[valIdx + 1]), "utf8")) as Record<string, unknown>;
    const result = validateSkillInput(parsed);
    console.log(JSON.stringify(result, null, 2));
    if (!result.ready) process.exitCode = 2;
    return;
  }
  console.log(JSON.stringify({
    id: SKILL_SPEC.id,
    slug: SKILL_SPEC.slug,
    title: SKILL_SPEC.title,
    category: SKILL_SPEC.category,
    inputs: SKILL_SPEC.inputsRequired.map((x) => x.field),
  }, null, 2));
}

if (process.argv[1] && process.argv[1].endsWith("skill_runner.ts")) {
  runCli();
}

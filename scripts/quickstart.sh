#!/usr/bin/env bash
set -euo pipefail

SKILL_ID="243"
SKILL_SLUG="fin-saas-arr-mrr-cohort-metrics"
REPO_URL="https://github.com/vbc-official/fin-saas-arr-mrr-cohort-metrics.git"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

show_help() {
  cat <<EOF
Usage: bash scripts/quickstart.sh [--info | --inputs | --checklist | --template FILE | --validate FILE | --install DIR]
Skill: [${SKILL_ID}] ${SKILL_SLUG}
EOF
}

show_info() {
  printf 'Skill ID: %s\n' "${SKILL_ID}"
  printf 'Slug:     %s\n' "${SKILL_SLUG}"
  printf 'Repo:     %s\n' "${REPO_URL}"
}

show_inputs() {
  printf 'Required inputs for %s:\n' "${SKILL_SLUG}"
  printf '  - %s: %s\n' "Dữ liệu hợp đồng thuê bao (Subscriptions)" "Mã khách hàng, gói dịch vụ, ngày bắt đầu - kết thúc, giá trị hợp đồng hàng tháng/năm, ngày nâng cấp/hủy gói."
  printf '  - %s: %s\n' "Dữ liệu hóa đơn & Thu tiền" "Số tiền khách trả trước (12 tháng, 24 tháng) để phân tách Cash Billings và MRR."
  printf '  - %s: %s\n' "Chi phí Sales & Marketing" "Tổng chi phí thu hút khách hàng mới theo từng tháng để tính Magic Number và CAC Payback."
  printf '  - %s: %s\n' "Giá vốn vận hành dịch vụ (COGS)" "Chi phí server/cloud (AWS/GCP), phí API bên thứ 3, lương đội ngũ Customer Support/Onboarding."
}

show_checklist() {
  printf 'Verification checklist for %s:\n' "${SKILL_SLUG}"
  printf '%s\n' "1. [ ] Bảng MRR/ARR Waterfall hàng tháng (Beginning -> New -> Expansion -> Contraction -> Churn -> Ending)."
  printf '%s\n' "2. [ ] Ma trận Cohort Retention (theo cả Logo và Revenue) 12-24 tháng."
  printf '%s\n' "3. [ ] Bảng tổng hợp các chỉ số cốt lõi: ARR, NRR, GRR, CAC Payback, Gross Margin, Magic Number, Rule of 40."
  printf '%s\n' "4. [ ] Quy định chuẩn hóa dữ liệu hợp đồng thuê bao giữa Sales, Billing và Kế toán (IFRS 15 / TK 3387)."
}

MODE="${1:---info}"
case "${MODE}" in
  --help|-h) show_help ;;
  --info) show_info ;;
  --inputs) show_inputs ;;
  --checklist) show_checklist ;;
  --template)
    OUT_FILE="${2:-input-template.json}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --template "${OUT_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --template "${OUT_FILE}"; fi
    ;;
  --validate)
    IN_FILE="${2:?Missing input JSON file path}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --validate "${IN_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --validate "${IN_FILE}"; fi
    ;;
  --install)
    TARGET_DIR="${2:-.agents/skills/${SKILL_SLUG}}"
    git clone "${REPO_URL}" "${TARGET_DIR}"
    ;;
  *)
    show_help
    exit 1
    ;;
esac

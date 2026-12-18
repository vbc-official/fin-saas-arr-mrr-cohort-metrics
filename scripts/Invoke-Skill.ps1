<#
.SYNOPSIS
PowerShell runner for standalone skill repository fin-saas-arr-mrr-cohort-metrics.
#>
[CmdletBinding()]
param(
    [ValidateSet('Info', 'Checklist', 'Template', 'Validate', 'InstallLocal')]
    [string]$Mode = 'Info',
    [string]$Path = '',
    [string]$TargetDir = '.agents/skills/fin-saas-arr-mrr-cohort-metrics'
)

$ErrorActionPreference = 'Stop'
$SkillId = '243'
$SkillSlug = 'fin-saas-arr-mrr-cohort-metrics'
$RepoUrl = 'https://github.com/vbc-official/fin-saas-arr-mrr-cohort-metrics.git'

$RequiredInputs = @(
    @{ Field = 'Dữ liệu hợp đồng thuê bao (Subscriptions)'; Detail = 'Mã khách hàng, gói dịch vụ, ngày bắt đầu - kết thúc, giá trị hợp đồng hàng tháng/năm, ngày nâng cấp/hủy gói.' },
    @{ Field = 'Dữ liệu hóa đơn & Thu tiền'; Detail = 'Số tiền khách trả trước (12 tháng, 24 tháng) để phân tách Cash Billings và MRR.' },
    @{ Field = 'Chi phí Sales & Marketing'; Detail = 'Tổng chi phí thu hút khách hàng mới theo từng tháng để tính Magic Number và CAC Payback.' },
    @{ Field = 'Giá vốn vận hành dịch vụ (COGS)'; Detail = 'Chi phí server/cloud (AWS/GCP), phí API bên thứ 3, lương đội ngũ Customer Support/Onboarding.' }
)
$Checklist = @(
    'Bảng MRR/ARR Waterfall hàng tháng (Beginning -> New -> Expansion -> Contraction -> Churn -> Ending).',
    'Ma trận Cohort Retention (theo cả Logo và Revenue) 12-24 tháng.',
    'Bảng tổng hợp các chỉ số cốt lõi: ARR, NRR, GRR, CAC Payback, Gross Margin, Magic Number, Rule of 40.',
    'Quy định chuẩn hóa dữ liệu hợp đồng thuê bao giữa Sales, Billing và Kế toán (IFRS 15 / TK 3387).'
)

switch ($Mode) {
    'Info' {
        [PSCustomObject]@{
            Id = $SkillId
            Slug = $SkillSlug
            Title = 'Đo lường chỉ số tài chính SaaS (MRR, ARR, NRR, Churn Cohort)'
            Category = 'Tài chính Doanh nghiệp, Dòng tiền & Gọi vốn'
            RequiredInputs = $RequiredInputs.Count
            ChecklistItems = $Checklist.Count
            CloneCommand = "git clone $RepoUrl $TargetDir"
        } | Format-List
    }
    'Checklist' {
        for ($i = 0; $i -lt $Checklist.Count; $i++) {
            Write-Output ("{0}. [ ] {1}" -f ($i + 1), $Checklist[$i])
        }
    }
    'Template' {
        $outPath = if ($Path) { $Path } else { "$SkillSlug-input.json" }
        $tpl = [ordered]@{}
        foreach ($item in $RequiredInputs) { $tpl[$item.Field] = '' }
        $tpl | ConvertTo-Json -Depth 4 | Set-Content -Path $outPath -Encoding UTF8
        Write-Output "Created template at $outPath"
    }
    'Validate' {
        if (-not $Path -or -not (Test-Path $Path)) { throw "Provide an existing JSON file via -Path." }
        $payload = Get-Content -Path $Path -Raw -Encoding UTF8 | ConvertFrom-Json
        $missing = @()
        $present = @()
        foreach ($item in $RequiredInputs) {
            $f = $item.Field
            $val = $payload.$f
            if ($null -eq $val -or [string]::IsNullOrWhiteSpace([string]$val)) { $missing += $f } else { $present += $f }
        }
        [PSCustomObject]@{ Skill = $SkillSlug; Ready = ($missing.Count -eq 0); Present = $present; Missing = $missing } | ConvertTo-Json -Depth 4
        if ($missing.Count -gt 0) { exit 2 }
    }
    'InstallLocal' {
        git clone $RepoUrl $TargetDir
    }
}

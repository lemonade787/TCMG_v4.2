# TCMG v2.3 rev13 Audit Documents - Complete Index

## Overview

This directory contains comprehensive audit findings, improvement plans, and session extracts from the cross-page UI audit sessions (Session ID: 36470419-1b68-4540-94b6-c3f537603244, March 2026).

The audit identified:
- **9 specific improvements** (論文改善9項目)
- **7 code-theory validation checks** (all passing)
- **5 major discoveries** about model behavior
- **173 confusion matrix disagreements** analyzed
- **Data resolution limitations** with quantified ceiling (F1≈0.35)

---

## File Guide

### 1. IMPROVEMENT_PLAN_SUMMARY.md (14 KB, 352 lines)
**Primary document for improvement plan and key findings**

Contains:
- Section 1: Critical audit findings on F1 upper bound (0.347)
- Section 2: Optimal parameter configuration (θ*)
- Section 3: Five major discoveries
- **Section 4: Nine-item improvement plan (9項目改善)** ← START HERE
- Section 5: Paper revisions completed (P0-P1 fixes)
- Section 6: Data improvement opportunities (long-term)
- Section 7: Parameter sensitivity analysis
- Section 8: Edge cases & known issues
- Section 9: Reproducibility checklist

**Key sections:**
- Lines 75-189: The 9 improvements with cross-references
- Lines 228-247: Confusion matrix decomposition
- Lines 250-322: Detailed breakdown of each improvement

---

### 2. AUDIT_FINDINGS.md (12 KB, 350 lines)
**Detailed technical audit report**

Contains:
- Part A: Code-theory audit results (7/7 checks passing)
  - Implementation matches paper formulas exactly
  - Specific code locations for each check
  
- Part B: Data resolution & mapping analysis
  - B1: Massive mapping redundancy (477 of 1007 controls share same technique sets)
  - B2: effective_effect() information loss (raw effect field ignored)
  - B3: Teacher label reachability (76/99 labels structurally unreachable)
  
- Part C: Specific paper issues (now corrected)
  - C1-C5: Five categories of fixes implemented
  
- Part D: Parameter sensitivity findings
  - D1: Robust parameters (low sensitivity)
  - D2: Sensitive parameters (high impact)
  - D3: Interaction effects (rho × w_m coupling)
  
- Part E: Edge cases & recommendations
  - E1: G0003 scenario (unique not-reached case)
  - E2: FP patterns (pm-1, pt-1 conflicts)
  - E3: Tier3 PREREQ cluster
  
- Part F: Reproducibility checklist

**Most useful for:**
- Understanding why F1 ceiling is 0.35
- Root causes of mapping redundancy
- Technical validation of implementation

---

### 3. SESSION_EXTRACTS.txt (10 KB, ~300 lines)
**Raw extracts from session log with translations**

Contains:
- Section 1: Nine-item identification with confusion matrix
- Section 2: Raw session quotes for all 5 major discoveries
- Section 3: Parameter configuration (θ*) with metrics
- Section 4: Data resolution findings (with session quotes)
- Section 5: Audit checklist (7/7 checks)
- Section 6: Edge cases & issues
- Section 7: Future improvements with timeline
- Section 8: Session metadata

**Most useful for:**
- Verifying findings against original session log
- Finding direct quotes in Japanese and English
- Understanding research methodology

---

## Key Findings Summary

### The 9 Improvements (9項目改善)

| # | Category | Fixes | Status |
|---|----------|-------|--------|
| 1 | τ symbol collision | 3 | Complete |
| 2 | E_TC edge ordering | 1 | Complete |
| 3 | PREVENT formula clarity | 1 | Complete |
| 4 | GOV residual documentation | 2 | Complete |
| 5 | STRICT vs HYBRID clarification | 1 | Complete |
| 6 | base(c,t) normalization | 1 | Complete |
| 7 | Tier2 dictionary order lock | 1 | Complete |
| 8 | Plateau definition refinement | 1 | Complete |
| 9 | Related Controls clarification | 1 | Complete |
| **TOTAL** | — | **12** | ✓ All Done |

### Critical Finding: F1 Ceiling at 0.347

**Observed:** F1 = 0.281 ± 0.048 (standalone profile)

**Theoretical ceiling:** F1 ≈ 0.35 (cannot be exceeded)

**Root causes (in order of impact):**
1. Mapping redundancy: 477 of 1007 controls share identical technique sets (47.3%)
2. effective_effect() ignores raw effect field (8.6x difference → 5% difference)
3. Teacher labels: 76/99 structurally unreachable (77% of labels)
4. Noisy-OR saturation: ΔR differences collapse to ≤10⁻⁴ between candidate controls

**Cannot be fixed by:** Parameter tuning, greedy algorithm improvements, or code refactoring

**Requires:** Data resolution enhancement (mapping granularity, raw effect utilization)

---

## Optimal Parameter Configuration (θ*)

**Tested over:** 146 scenarios, 4 objective functions, 441 seconds

```
TC Mode:            TC2 (GOV pseudo-atom enabled)
CoverageMode:       STRICT
ρ:                  0.20
w_m weights:        UP=0.95, DOWN=0.60, GLOB=0.45
γ:                  0.05
τ:                  0.30
β:                  0.002

Performance:
  F1:               0.281 ± 0.048 (standalone)
  Kendall τ:        0.616
  Cross-family:     0.829
  RRatio:           0.294
  
Improvement:        +65.8% vs rev12 (t=29.88, p≈0)
```

---

## Reproducibility

All findings are reproducible. To verify:

1. Check **IMPROVEMENT_PLAN_SUMMARY.md** Section 9 (Reproducibility Checklist)
2. Confirm **AUDIT_FINDINGS.md** Part F (Sign-off)
3. Run code-theory audit from **AUDIT_FINDINGS.md** Part A (7 checks)

Session ID for full audit trail: `36470419-1b68-4540-94b6-c3f537603244`

---

## Related Files in This Directory

- `TCMG_v2_3_rev13_JP_LaTeX.pdf` — Final 14-page paper with all fixes applied
- `tcmg_rev13_jp.tex` — LaTeX source (1658 lines)
- `out/experiments/analysis_report.md` — Detailed experiment results (full)
- `out/experiments/phase_*_results.json` — Raw phase results for each experiment

---

## Document Maintenance

| Document | Created | Updated | Status |
|----------|---------|---------|--------|
| IMPROVEMENT_PLAN_SUMMARY.md | Mar 10, 2026 | — | Final |
| AUDIT_FINDINGS.md | Mar 10, 2026 | — | Final |
| SESSION_EXTRACTS.txt | Mar 10, 2026 | — | Final |
| README_AUDIT_DOCUMENTS.md | Mar 10, 2026 | — | Final |

These documents are archives of the audit findings and should not be modified.
For updates to the TCMG model, create new audit documents in a versioned subdirectory.

---

## Questions & Clarifications

**Q: Why is F1 capped at 0.35 when optimal parameters achieve 0.281?**
A: See IMPROVEMENT_PLAN_SUMMARY.md §1 and AUDIT_FINDINGS.md §B3. The theoretical limit
   depends on teacher label reachability, not parameter values. 76/99 labels are
   structurally unreachable given current mapping data.

**Q: What does "9項目改善" mean exactly?**
A: See IMPROVEMENT_PLAN_SUMMARY.md §4. These are 9 distinct paper improvements discovered
   through confusion matrix analysis, addressing notation, formula clarity, and
   documentation gaps (12 actual fixes across 9 categories).

**Q: Is the code wrong if F1=0.347 matches the ceiling?**
A: No. See AUDIT_FINDINGS.md §A. All 7 code-theory checks pass. The ceiling is due to
   data limitations, not code bugs.

**Q: Can we improve F1 further?**
A: Yes, with data work. See IMPROVEMENT_PLAN_SUMMARY.md §6. Raw effect utilization alone
   could add +15% F1 (estimated 0.32–0.42 range).

---

**Audit conducted by:** Claude Code analysis session
**Session ID:** 36470419-1b68-4540-94b6-c3f537603244
**Date:** March 10, 2026
**Status:** Final, comprehensive, all findings documented

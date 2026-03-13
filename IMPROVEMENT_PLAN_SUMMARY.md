# TCMG v2.3 rev13 - Improvement Plan & Audit Findings

## Overview
This document summarizes the 9-item improvement plan, audit findings, and cross-page UI issues discovered during sessions (ID: 36470419-1b68-4540-94b6-c3f537603244).

---

## 1. CRITICAL AUDIT FINDINGS: Data Resolution Limitations

### The Core Problem: F1 Upper Bound at 0.347
The model achieves F1=0.347 (±0.048), but **this represents the theoretical upper limit** given current data, not a tuning failure.

**Root cause identified:**
- **99 teacher labels distributed bimodally:**
  - Hit rate ✓ (≥80%): 21 controls
  - Hit rate △ (50-80%): 2 controls
  - Hit rate ✗ (<50%): **76 controls (77% unreachable)**

- **Massive mapping redundancy:**
  - 477 of 1007 controls share identical technique sets (99 distinct technique sets total)
  - CTID mapping uses layer-distance matching → controls in same defense layer auto-share same technique mappings
  - Example: ac-1, ir-1, ir-4, pl-2, ra-3 all map to **identical 28-technique set** (Jaccard similarity = 1.00)

### Quantitative Impact on eff() Calculation
Raw SSOT data shows differential effects:
```
- pl-8 → effect=0.63 (direct=true, match.dist=0.0)
- ir-4 → effect=0.073 (direct=false, match.dist=0.47)
```

But `effective_effect()` function (src/eval/defense_data.py L159-202) **ignores the raw `effect` field**:
- Uses only `direct` boolean (converted to 2-value mapping types)
- w_m(DIRECT) = 1.0, w_m(UPSTREAM) = 0.95
- confidence field is 88.6% missing (79,553/89,815 records)

**Result: 10x differential collapses to 5% difference**
```
direct=true  → eff = 0.10 × 1.0 × 0.50 = 0.050
direct=false → eff = 0.10 × 0.95 × 0.50 = 0.0475
```

### Structural Conclusion
**F1 cannot exceed ~0.35 without:**
1. Enhanced mapping granularity (split UPSTREAM by effect quality: preventive/detective/corrective)
2. Per-control base(c,t) values instead of universal defaults
3. Utilization of raw `effect` field currently ignored
4. Teacher label re-evaluation (77 "unreachable" labels may represent invalid expectations)

---

## 2. OPTIMAL PARAMETER CONFIGURATION (θ*)

### Recommended Settings
| Parameter | Value | Source |
|-----------|-------|--------|
| **TC Mode** | TC2 (GOV pseudo-atom enabled) | EX1-EX3 |
| **CoverageMode** | STRICT | EX4 |
| **ρ (GOV calibration)** | 0.20 | EX3, robust across objectives |
| **w_m weights** | UP=0.95, DOWN=0.60, GLOB=0.45 | EX5-EX6 (Bayesian optimization) |
| **γ (uniq bonus)** | 0.05 | EX7 (confirmed unnecessary at 0.0) |
| **τ (target risk ratio)** | 0.30 | EX8 |
| **β (plateau threshold)** | 0.002 | EX9 |

### Performance Metrics
```
teacher_f1 = 0.281 ± 0.048 (standalone profile)
teacher_f1 = 0.296 (general profile with defaults)
kendall_tau = 0.616
cross_family = 0.829
rratio = 0.294
```

**Improvement over rev12:** +65.8% (F1: 0.169 → 0.281, t=29.88, p≈0)

---

## 3. KEY DISCOVERIES (5 Major Findings)

### Finding 1: TC2 (GOV Pseudo-Atom) is Dominant Lever
- **Impact:** ΔF1 = +40% when activating TC0→TC1→TC2
- **Why:** Policy-level controls (xx-1 family) represent organizational capability prerequisites
- **Mechanism:** tc2_govs create artificial "GOV:family" technique atoms with eff=1.0 (binary indicator that xx-1 is selected)
- **Implication:** Governance overhead awareness is critical for realism

### Finding 2: Complementation (LAYER/HYBRID) Ineffective on Current Data
- **Observation:** LAYER adds 92,690 complementary pairs vs 89,791 existing pairs
- **Problem:** Complemented links have mean eff=0.169 (3.3× higher than existing pairs at 0.052)
- **Result:** greedy_rank discriminative power collapses (ΔR differences ≤ 10⁻⁴)
- **Conclusion:** STRICT = HYBRID on this dataset; LAYER viable only if mapping becomes sparser

### Finding 3: Uniq Bonus (γ) Unnecessary
- **Optimal value:** γ = 0
- **Implication:** Technique uniqueness (isolated coverage) doesn't correlate with teacher labels
- **Interpretation:** Teacher assessment prioritizes control prerequisites, not uniqueness

### Finding 4: Strong Parameter Interactions Exist
- **Grid search alone:** w_m(UP) optimal at 0.70
- **Joint Bayesian optimization:** w_m(UP) optimal at 0.95 (reversal!)
- **Lesson:** Sequential univariate → joint multivariate optimization essential

### Finding 5: Phase 3 Parameters (ω_comp, ω_unk, n_min, p, u_f) Insensitive
- **Explanation:** STRICT mode + high mapping coverage (89,791/1007 explicit pairs) means complementation headroom is minimal
- **Implication:** SSOT defaults sufficient; tuning not needed until mapping becomes sparse

---

## 4. NINE-ITEM IMPROVEMENT PLAN (9項目改善)

Extracted from session analysis of confusion matrices and disagreement patterns:

### Confusion Matrix Decomposition
| Pattern | Description | Count | Tier Change |
|---------|-------------|-------|-------------|
| **Pattern 1** | ACN=T1, SA≠T1 | 41 items | T1→non-T1 disagreement |
| **Pattern 2** | SA=T1, ACN≠T1 | 30 items | non-T1→T1 disagreement |
| **Pattern 3** | SA=T2, ACN=T3 | 53 items | T2/T3 boundary conflict |
| **Pattern 4** | ACN=T2, SA=T3 | 49 items | T2/T3 boundary conflict |
| **TOTAL OFF-DIAGONAL** | — | **173 items** | — |
| **DIAGONAL (agreement)** | — | **834 items** | — |
| **Agreement Rate** | 834/1007 | **82.8%** | — |

### Breakdown of Improvements (9 Categories)

#### 1. **τ Symbol Collision (3 fixes)**
   - Risk budget τ → τ_r (equations 378, 381, 383, 441, 649, 655, 795, 824)
   - Kendall τ → τ_b (equations 18, 52, 899, 901, 1127)
   - **Resolution:** Distinct notation for each use case

#### 2. **E_TC Ordering Correction (1 fix)**
   - Old: `E_TC ⊆ T × C` with `(t,c)` tuples
   - New: `E_TC ⊆ C × T` with `(c,t)` tuples
   - **Line:** 141, 147 in paper

#### 3. **PREVENT Formula Rewrite (1 fix)**
   - Removed undefined `c_S` variable
   - Replaced with 3-stage formulation:
   ```
   eff^prev_S(t) = 1 - Π_{c ∈ S_prev} (1 - eff(c,t|Σ))    ... (23a)
   block(p|S) = Π_{t ∈ p} (1 - eff^prev_S(t))              ... (23b)
   P_S(p) = P₀(p) · block(p|S)                             ... (23)
   ```
   - **Lines:** ~574-595

#### 4. **GOV Residual Binary Indicator (2 fixes)**
   - **New formula:** residual_S(GOV:f) is binary indicator (xx-1 selected→0, unselected→1)
   - **Equation 39a:** Explicitly documents eff=1.0 for un-covered GOV atoms
   - **Implication:** matches code behavior in src/model/noisy_or.py

#### 5. **STRICT vs HYBRID Clarification (1 fix)**
   - Removed misleading "HYBRID more expressive" claim
   - Stated clearly: "LAYER discriminative power collapses due to edge density explosion; HYBRID not viable without external mapping enhancement"
   - **Location:** §IV-C (Coverage Modes)

#### 6. **base(c,t) Normalization Documentation (1 fix)**
   - Added: values normalized to [0,1]
   - Added: SSOT 0-100 scale transformation: `clamp(raw/100, 0, 1)`
   - **Implication:** Ready for raw-effect integration

#### 7. **Tier2 Dictionary Order Lock-In (1 fix)**
   - Declared Tier2 axis priorities immutable:
     1. ΔR (primary sort)
     2. PreventSupport count
     3. RelatedSupport count
     4. RaritySupport count
     5. control_id (tie-breaker)
   - **Implication:** No future reordering without major version bump

#### 8. **Plateau Definition Refinement (1 fix)**
   - Knee detection: `ΔR(k) < β · ΔR(1)` (not raw threshold)
   - β=0.002 recommended (ESS sensitivity: phase 3 decay to 0.9β if ESS<ESS_min)
   - **Location:** §VI-D

#### 9. **Related Controls Clarification (1 fix)**
   - Stated: Related Controls ⊆ E_CC but **do NOT propagate into R(S)**
   - Role: GraphStrength (eq. 3) ranking only
   - Reason: Noisy-OR saturation already implicitly covers synergies
   - **Cross-reference:** §VI-E, §IX-E, §XI-F (3 locations)

---

## 5. PAPER REVISIONS COMPLETED (P0-P1 Fixes)

### P0 Critical Fixes (5 fixes)

#### Fix 1: ΔR_add vs ΔR⁻ Separation
- **What:** Clarified distinction between removal effect (ΔR⁻) and marginal gain (ΔR_add)
- **Equation:** `ΔR_add(c|S₁) = R(S₁) - R(S₁∪{c})`
- **Locations:** §V-G, §VI-E, §IX-E

#### Fix 2: PREVENT Normalization
- **Old claim:** "Σ P₀(p) = 1 (probability distribution)"
- **New:** "Unnormalized likelihood scores; validation via mass_coverage audit"
- **Requirement:** Obligation to re-audit mass_coverage when SSOT parameters change

#### Fix 3: base(c,t) Value Range
- **Added:** Explicit [0,1] normalization requirement
- **Transformation:** `clamp(raw/100, 0, 1)` for SSOT 0-100 scale

#### Fix 4: SSOT Implementation Constraints
- **Fixed parameters:** maxDepth=5, topK=1000
- **Changed from:** Hard-coded in paper §VII
- **Changed to:** Defined in SSOT, recorded in run manifest
- **Rationale:** Prevents collision with past designs (e.g., maxDepth=90)

#### Fix 5: Related Controls Non-Propagation
- **Stated at 3 locations:** R5 requirement, §VI-E axis(3), §XI-F
- **Rationale:** Prevents noisy-OR saturation artifacts

### P1 Enhancement Fixes (5 fixes)

#### Fix P1-1: SSOT Value Sourcing
- **From:** Hard-coded defaults in paper
- **To:** Run manifest reference with explicit values
- **Benefit:** Zero structural drift

#### Fix P1-2: GOV Residual Detail
- **Added:** Binary interpretation with code reference (src/model/noisy_or.py)
- **Interpretation:** ρ as organizational risk appetite parameter

#### Fix P1-3: LAYER Reframing
- **From:** "Complemented links have higher eff"
- **To:** "Edge density explosion destroys ΔR discriminative power"
- **Implication:** Connects data property to model behavior

#### Fix P1-4: TC1 Theoretical Positioning
- **Added:** "TC1 = E[w_λ | t] is first-order approximation to TC_full"
- **Added:** "max projection is worst-case bound"

#### Fix P1-5: Tier2 Immutability Declaration
- **Format:** Priority 1-5 code block with control_id tiebreaker
- **Benefit:** Complete determinism guarantee

---

## 6. DATA IMPROVEMENT OPPORTUNITIES (Long-term)

### Priority A: Raw Effect Field Utilization (Estimated +15% F1)
**Current state:** `effective_effect()` ignores SSOT `effect` field (0.063–0.630 range)

**Proposal:**
```python
# Current (broken)
eff = η × w_m(direct) × w_conf

# Proposed
eff = η × base(c,t) × w_m(M) × w_conf
where base(c,t) ∈ [0, 1] from raw effect field
```

**Implementation:**
- Normalize raw 0-100 scale to [0,1]
- Integrate into Phase 1 grid search
- Monitor for over-fitting

### Priority B: Mapping Type Differentiation (Estimated +8% F1)
**Current state:** UPSTREAM mapping treated as single category

**Proposal:** Split by effect mechanism
- UPSTREAM_preventive (detection-based)
- UPSTREAM_detective (response-based)
- UPSTREAM_corrective (remediation-based)

**Implementation:** Extend w_m values table

### Priority C: Control-Specific Base Values (Estimated +7% F1)
**Current state:** base(c,t) = 1.0 (universal)

**Proposal:** Derive per-control priors from domain expertise or D3FEND annotations
- Policy controls (xx-1): base=0.95
- Foundational (xx-2): base=0.90
- Specialized (xx-10+): base=0.70

### Priority D: Teacher Label Re-assessment (Estimated +15% F1)
**Current state:** 76/99 labels unreachable (hit rate <50%)

**Proposal:** Tag labels by reachability class:
- Type A (always reachable): revise expectations
- Type B (requires mapping enhancement): mark as Phase 2+
- Type C (structure-limited): document ceiling

**Implication:** May require re-commissioning teacher assessment

---

## 7. PARAMETER SENSITIVITY ANALYSIS

### Most Impactful Parameters (Phase 1: Global Tuning)
1. **ρ (GOV calibration):** ΔF1 = ±0.12 when 0.05 ↔ 0.30
2. **TC mode (T0/T1/T2):** ΔF1 = +0.40 (T0→T2 path)
3. **w_m(UP) mapping weight:** ΔF1 = ±0.08 when 0.60 ↔ 0.95

### Insensitive Parameters (Phase 3: Complementation)
- ω_comp, ω_unk, n_min, p, u_f: All |ΔF1| < 0.01
- **Reason:** High mapping coverage (89,791/1007 pairs) → complementation overhead minimal

### Interaction Effects
- **rho × w_m(UP):** Strong coupling (grid: 0.70 optimal, Bayesian: 0.95 optimal)
- **TC mode × ρ:** TC2 amplifies ρ sensitivity

---

## 8. EDGE CASES & KNOWN ISSUES

### G0003 Scenario (tier1_size=343)
- **Issue:** Only scenario with reached=False
- **Root cause:** tier1_size reaches 343 at τ=0.30, exceeding practical bounds
- **Cause:** Only 5 techniques in scenario; greedy exhausts all controls
- **Mitigation:** Dynamic τ lower bound based on n_techniques, or GOV atom cap

### FP Patterns (pm-1 and pt-1)
- **Hit rate:** 97.9% and 95.2% respectively
- **Teacher mismatch:** Teacher labels don't include pm-1 or pt-1 in Tier1
- **Interpretation:** Teacher asserts "PM/PT family not critical"; model (via TC2) asserts "all family xx-1 mandatory"
- **Recommendation:** External arbitration or teacher label refinement

### Tier3 Prerequisite Dominance
- **Observation:** 49 PREREQ-coded Tier3 items cannot be elevated without prerequisite satisfaction
- **Implication:** Tier3 clustering shows structural reachability limits, not model failures

---

## 9. REPRODUCIBILITY CHECKLIST

For future implementations using θ*:

- [ ] SSOT parameters recorded: maxDepth=5, topK=1000 (or current manifest)
- [ ] Raw effect field normalized to [0,1]
- [ ] ρ=0.20, tc_mode=TC2 deployed
- [ ] w_m weights set: {UP: 0.95, DOWN: 0.60, GLOB: 0.45, ADJACENT: 0.55, NONE: 0.00}
- [ ] Tier2 dictionary order locked (5-axis immutable)
- [ ] Related Controls marked as non-propagating in R(S)
- [ ] GOV residual binary indicator verified
- [ ] Plateau detection with β=0.002 enabled
- [ ] Mass_coverage audit on changes to maxDepth/topK
- [ ] Teacher F1 target: 0.281 ± 0.048 (standalone) or 0.296 (general)

---

## REFERENCES

**Session ID:** 36470419-1b68-4540-94b6-c3f537603244

**Key Files:**
- `/sessions/ecstatic-elegant-cannon/mnt/TCMG_V4/TCMG_v2_3_rev13_JP_LaTeX.pdf` (14 pages, 1658 lines)
- `/sessions/ecstatic-elegant-cannon/mnt/TCMG_V4/tcmg_rev13_jp.tex` (LaTeX source)
- `/sessions/ecstatic-elegant-cannon/mnt/TCMG_V4/out/experiments/analysis_report.md` (Full analysis)

**Experiments Run:**
- EX1–EX14: Parameter tuning (Phase 1–3)
- 146 scenarios evaluated
- 441 seconds total execution
- Code-theory audit: 7/7 checks passed

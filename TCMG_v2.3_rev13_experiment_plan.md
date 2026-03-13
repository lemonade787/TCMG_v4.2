# TCMG v2.3 rev13 — 実験計画 & 実行プロンプト

## 0. 前提

### 0.1 パラメータ分類（前回整理）

| 層 | パラメータ | 探索手法 |
|----|-----------|---------|
| **層1: 教師あり探索 θ** | w_m(6値), w_conf, τ, γ, β, λ, w_λ(λ) | L(θ) 最小化 (grid/Bayesian) |
| **層2: 実験最適化** | CoverageMode, TC mode, ω_comp, ω_unk, n_min, ρ, p, u_f, ESS_min, W_max | ablation / 感度分析 |
| **層3: 固定/動的** | base(c,t), ε, w_e(t), α_e(t), g^Σ, g, temp decay | SSOT or 運用入力 |

### 0.2 実験の依存グラフ

```
Phase 0: E0 (Sanity CI) ─── 全実験の前提
    │
Phase 1: 構造選択（層2の離散パラメータ）
    ├─ EX1: TC mode 比較 (TC0/TC1/TC2)
    ├─ EX2: CoverageMode 比較 (STRICT/LAYER/HYBRID)
    └─ EX3: GOV ρ 感度分析
    │
Phase 2: 教師あり探索（層1の連続パラメータ）
    ├─ EX4: w_m grid search
    ├─ EX5: γ, β 同時 grid search
    ├─ EX6: τ sweep
    ├─ EX7: w_λ(λ) 層別重み探索 (TC1/TC2 のとき)
    └─ EX8: w_conf 感度分析
    │
Phase 3: 補完・メタパラメータ（層2の連続パラメータ）
    ├─ EX9:  ω_comp × ω_unk grid
    ├─ EX10: n_min 閾値実験
    ├─ EX11: p (rarity %) 感度
    └─ EX12: u_f ファミリ上限
    │
Phase 4: AutoTune 安定性
    ├─ EX13: ESS_min × W_max 探索
    └─ EX14: 教師あり探索の end-to-end (L(θ) with Bayesian opt)
    │
Phase 5: 統合評価
    ├─ E1 (Main): 全73シナリオ最終評価
    ├─ E4 (Baseline): P1 vs B1 vs v2 比較
    └─ E5 (PREVENT): KillWeb 最終評価
```

---

## 1. Phase 0 — Sanity CI (E0)

**目的:** 全実験の前提条件を確認

```
入力: SSOT default パラメータ, 全73 scenario
検証:
  - 決定性: 同一入力 → 同一 Tier assignment (2回実行で diff = 0)
  - 単調性: S ⊇ S' ⇒ R(S) ≤ R(S')  (ランダム100ペアで検証)
  - スキーマ: required fields, type checks, [0,1] 範囲検証
  - ε-clamp: eff_raw ∈ [0, 1-ε] を全(c,t)ペアで確認
通過基準: 全チェック pass
```

---

## 2. Phase 1 — 構造選択（離散パラメータ）

### EX1: TC mode 比較

**目的:** TC0/TC1/TC2 のうちどれを normative にするか

```
固定: 層1パラメータ = SSOT default, CoverageMode = HYBRID
変数: TC_mode ∈ {TC0, TC1, TC2}

各 TC_mode × 73 scenario で以下を計測:
  - rratio_ref0: R(S_1)/R(∅)
  - teacher_f1: 教師ラベルとの F1
  - kendall_tau: greedy順序 vs ΔR⁻ 除去順序
  - defense_in_depth: 層カバレッジの多様性
  - minJ_ok_rate: Jaccard安定性 (パラメータ ±5% で top-20 が 70%以上一致する割合)

出力:
  - 3 × 73 の結果テーブル
  - TC mode ごとの mean ± std
  - 推奨 TC mode の選定理由
```

### EX2: CoverageMode 比較

**目的:** STRICT/LAYER/HYBRID の選定

```
固定: EX1 で選定した TC mode, 層1 = SSOT default
変数: CoverageMode ∈ {STRICT, LAYER, HYBRID}

計測:
  - rescue_rate: CoverageMode変更で Tier3→Tier1/2 に昇格した管理策の割合
  - explicit_share: 明示的写像のみで効果が出る管理策の割合
  - complemented_share: 補完リンクで効果が出た管理策の割合
  - teacher_f1
  - g(c,t)=0 の technique 数（mapping gap）

出力:
  - 3 × 73 結果テーブル
  - rescue_rate の分布ヒストグラム
  - 推奨 CoverageMode
```

### EX3: GOV ρ 感度分析

**目的:** TC2 の w_gov = ρ · R_T(∅)/|F| の ρ 適正値

```
前提: TC mode = TC2 のとき実施（TC0/TC1 選定時はスキップ）
固定: EX1, EX2 の結果
変数: ρ ∈ {0.01, 0.02, 0.05, 0.10, 0.20}

計測:
  - Tier assignment の変化量（ρ=0 からの Jaccard距離）
  - policy 管理策（AC-1 等）の Tier 分布
  - teacher_f1
  - rratio の変動幅

出力:
  - ρ vs teacher_f1 の折れ線グラフ
  - 推奨 ρ（teacher_f1 を最大化しつつ Tier安定性を維持する値）
```

---

## 3. Phase 2 — 教師あり探索（連続パラメータ）

### EX4: w_m grid search

**目的:** 写像タイプ重みの最適化

```
固定: Phase 1 の結果, γ=0.1, β=0.01, τ=0.5
変数:
  w_m(DIRECT) = 1.00 (固定、基準)
  w_m(UPSTREAM) ∈ {0.70, 0.80, 0.85, 0.90, 0.95}
  w_m(DOWNSTREAM) ∈ {0.50, 0.60, 0.70, 0.80}
  w_m(GLOBAL) ∈ {0.30, 0.45, 0.55, 0.65}
  w_m(ADJACENT) = w_m(GLOBAL)  (結合して探索)
  w_m(NONE) = 0.00 (固定)

制約: DIRECT > UPSTREAM > DOWNSTREAM ≥ GLOBAL > NONE

格子点数: 5 × 4 × 4 = 80 組合せ
各組合せ × 代表5シナリオ（計算量削減）

計測:
  - teacher_f1 (primary)
  - kendall_tau
  - minJ_wm_wconf

出力:
  - teacher_f1 の等高線図 (UPSTREAM × DOWNSTREAM, GLOBAL固定)
  - 最適 w_m 組、上位5組の一覧
```

### EX5: γ × β 同時 grid search

**目的:** uniq bonus と plateau 閾値の同時最適化

```
固定: Phase 1 結果, EX4 最適 w_m
変数:
  γ ∈ {0.00, 0.05, 0.10, 0.15, 0.20, 0.30}
  β ∈ {0.002, 0.005, 0.01, 0.02, 0.05}

格子点: 6 × 5 = 30

計測:
  - teacher_f1
  - plateau_start: k_plateau の平均値
  - knee_curvature
  - diversity_index

出力:
  - γ × β の teacher_f1 ヒートマップ
  - plateau_start の β 依存性グラフ
  - 最適 (γ, β) ペア
```

### EX6: τ sweep

**目的:** risk budget target ratio の適正範囲

```
固定: EX4, EX5 最適値
変数: τ ∈ {0.10, 0.20, 0.30, 0.40, 0.50, 0.60, 0.70, 0.80}

計測:
  - |S_1|: Tier1 選定数
  - rratio_ref0
  - teacher_f1
  - cross_family: ファミリ横断カバレッジ
  - overlay_fit: Low baseline overlay との一致率

出力:
  - τ vs |S_1| 折れ線
  - τ vs teacher_f1 折れ線
  - 推奨 τ（または τ の運用推奨範囲）
```

### EX7: w_λ(λ) 層別重み探索

**目的:** TC1/TC2 での layer 重みの最適化

```
前提: TC mode = TC1 or TC2 のとき
固定: EX4-EX6 最適値
変数（例: 3層構成 L0, L1, L2）:
  w_λ(L0) = 1.00 (基準)
  w_λ(L1) ∈ {0.5, 0.6, 0.7, 0.8, 0.9, 1.0}
  w_λ(L2) ∈ {0.3, 0.5, 0.7, 0.9}

制約: w_λ(L0) ≥ w_λ(L1) ≥ w_λ(L2)（任意だが推奨）

格子点: 6 × 4 = 24（制約適用後は減少）

計測:
  - defense_in_depth
  - teacher_f1
  - kendall_tau

出力:
  - w_λ の最適組
  - TC0 (w_λ=1 uniform) との比較差分
```

### EX8: w_conf 感度分析

**目的:** 信頼度重みの影響度の確認

```
固定: EX4-EX7 最適値
実験: w_conf に uniform noise ±20% を加えて安定性を確認

計測:
  - minJ_wm_wconf: Jaccard安定性
  - teacher_f1 の変動幅

出力:
  - w_conf 摂動に対する teacher_f1 のロバスト性評価
  - 「w_conf は教師あり探索対象にすべきか、SSOT固定で十分か」の判定
```

---

## 4. Phase 3 — 補完・メタパラメータ

### EX9: ω_comp × ω_unk grid

**目的:** 補完リンクのデフォルト重み最適化

```
前提: CoverageMode = LAYER or HYBRID のとき
固定: Phase 2 最適値
変数:
  ω_comp ∈ {0.50, 0.65, 0.75, 0.85, 0.95}
  ω_unk  ∈ {0.30, 0.40, 0.50, 0.60, 0.70}

格子点: 5 × 5 = 25

計測:
  - complemented_share
  - teacher_f1
  - rescue_rate
  - 補完リンクの precision（手動検証サンプル 50件）

出力:
  - ω_comp × ω_unk ヒートマップ (teacher_f1)
  - 最適ペア
```

### EX10: n_min 閾値

**目的:** 補完時の層別サンプル最小数

```
固定: EX9 最適値
変数: n_min ∈ {2, 3, 5, 8, 10, 15}

計測:
  - complemented_share の変化
  - 補完リンク precision
  - base_comp の分散

出力:
  - n_min vs precision の折れ線
  - 推奨 n_min
```

### EX11: p (rarity %) 感度

**目的:** RaritySupport の rare technique 定義

```
固定: Phase 2 最適値
変数: p ∈ {5, 10, 15, 20, 30}

計測:
  - rare 集合のサイズ
  - Tier2 順序の変化（Kendall τ_b between p values）
  - rare technique のうち Tier1/2 でカバーされる割合

出力:
  - p vs カバレッジ率グラフ
  - 推奨 p
```

### EX12: u_f ファミリ上限

**目的:** ファミリ多様性制約の適正値

```
固定: Phase 2 最適値
変数: u_f ∈ {⌈|C|/|F|⌉ × k : k ∈ {1.0, 1.25, 1.5, 2.0, ∞}}

計測:
  - cross_family
  - rratio_ref0
  - teacher_f1
  - |S_1| の変動

出力:
  - u_f vs cross_family 折れ線
  - u_f = ∞ (制約なし) との差分
```

---

## 5. Phase 4 — AutoTune 安定性

### EX13: ESS_min × W_max 探索

**目的:** w_e weight clipping の適正パラメータ

```
前提: w_e(t) ≠ 1 のシナリオが存在するとき
固定: Phase 2-3 最適値
変数:
  ESS_min ∈ {|T|/4, |T|/3, |T|/2, 2|T|/3}
  W_max  ∈ {3, 5, 10, 20, 50}

計測:
  - ESS (実測値)
  - teacher_f1 の安定性（5回独立実行の stddev）
  - Tier 変動（Jaccard across runs）

出力:
  - ESS_min × W_max の安定性ヒートマップ
  - 推奨ペア
```

### EX14: 教師あり end-to-end (Bayesian optimization)

**目的:** Phase 2 の結果を初期値として、Bayesian opt で最終 θ* を決定

```
固定: Phase 1 の離散選択, Phase 3 のメタパラメータ
変数: θ = (w_m[4自由度], γ, β, τ, w_λ[2自由度]) — 最大9次元

手法: Bayesian optimization (Optuna or GPyOpt)
  - 探索空間: Phase 2 の上位10%範囲に絞る
  - 目的関数: teacher_f1 (primary) + 0.1 × kendall_tau (secondary)
  - 試行数: 200 (grid warmup 50 + Bayesian 150)
  - ESS check: 各試行後に ESS ≥ ESS_min を確認

出力:
  - 最終 θ*
  - convergence plot
  - 上位10試行のパラメータ分布
```

---

## 6. Phase 5 — 統合評価

### E1-final (Main)

```
Phase 1-4 の最適パラメータで全73シナリオ実行。
全メトリクスを Table tab:metrics に記録。
rev12 結果との差分レポート。
```

### E4-final (Baseline)

```
同一データで:
  - P1 (rev13 最適): Phase 4 の θ*
  - B1 (rev12):  η固定, 旧パラメータ
  - B0 (v2 score): 旧スコアリング

3者の全メトリクスを比較。有意差検定（paired t-test, n=73）。
```

### E5-final (PREVENT)

```
KillWeb path extraction。
最適 CoverageMode × TC mode での:
  - 平均 path 遮断確率 Pr_S(comp)
  - rescue_rate by coverage mode
  - top-10 critical paths のリスト
```

---

## 7. 実行プロンプト

以下は、各実験を実装・実行するための構造化プロンプトです。

---

### プロンプト: TCMG v2.3 rev13 パラメータ最適化実験

```
あなたは TCMG v2.3 rev13 のパラメータ最適化実験を実行するエンジニアです。
以下の仕様に従い、Python で実験コードを実装・実行してください。

■ モデル仕様
- TCMG v2.3 rev13 (multiplex graph: MITRE ATT&CK × NIST SP 800-53)
- 効果関数: eff(c,t|Σ) = clamp[0,1-ε](base(c,t) · w_m(m) · w_conf(q) · (1+γ·uniq(t))) × gate(c,t)
- gate(c,t): g^Σ(c,t) · g(c,t)  （プロファイルゲート × 写像ゲート）
- 残留リスク: R(S) = Σ_t w(t) · w_atom(t) · w_e(t) · Π_{c∈S}(1 - eff(c,t|Σ))
- Tier1: greedy selection minimizing R(S) subject to R(S) ≤ τ·R(B_ref)
- plateau: k_plateau = min{k | ΔR(k) < β·ΔR(1)}

■ 実験フェーズと依存関係

Phase 0 → Phase 1 → Phase 2 → Phase 3 → Phase 4 → Phase 5
（各 Phase 内の実験は並列実行可能）

■ Phase 1: 構造選択 (離散パラメータ)

【EX1】TC mode 比較
- 変数: TC_mode ∈ {TC0, TC1, TC2}
- 固定: w_m = SSOT default, γ=0.1, β=0.01, τ=0.5, CoverageMode=HYBRID
- 計測: {rratio_ref0, teacher_f1, kendall_tau, defense_in_depth, minJ_ok_rate}
- 全73シナリオ × 3モード = 219 run
- 選定基準: teacher_f1 の mean が最大かつ minJ_ok_rate ≥ 0.7

【EX2】CoverageMode 比較
- 変数: CoverageMode ∈ {STRICT, LAYER, HYBRID}
- 固定: EX1 の最適 TC mode
- 計測: {rescue_rate, explicit_share, complemented_share, teacher_f1, gap_count}
- 選定基準: teacher_f1 と rescue_rate の調和平均が最大

【EX3】GOV ρ 感度 (TC2 選定時のみ)
- 変数: ρ ∈ {0.01, 0.02, 0.05, 0.10, 0.20}
- 計測: {teacher_f1, Tier変動Jaccard, policy管理策Tier分布}
- 選定基準: teacher_f1 最大 かつ Jaccard(ρ, ρ±0.01) ≥ 0.8

■ Phase 2: 教師あり探索 (連続パラメータ)

【EX4】w_m grid search
- 変数: w_m(UP) ∈ [0.70,0.95], w_m(DOWN) ∈ [0.50,0.80], w_m(GLOB) ∈ [0.30,0.65]
- 制約: DIRECT(1.0) > UP > DOWN ≥ GLOB > NONE(0.0)
- 格子: 5×4×4 = 80 点 × 代表5シナリオ = 400 run
- 目的: teacher_f1 最大

【EX5】γ × β grid search
- 変数: γ ∈ {0, 0.05, 0.1, 0.15, 0.2, 0.3}, β ∈ {0.002, 0.005, 0.01, 0.02, 0.05}
- 格子: 30 点 × 代表5シナリオ = 150 run
- 目的: teacher_f1 最大, secondary: plateau_start の安定性

【EX6】τ sweep
- 変数: τ ∈ {0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8}
- 計測: {|S_1|, rratio_ref0, teacher_f1, cross_family, overlay_fit}
- 目的: teacher_f1 × overlay_fit の積が最大の τ 範囲

【EX7】w_λ(λ) 探索 (TC1/TC2 のとき)
- 変数: w_λ(L1) ∈ [0.5,1.0], w_λ(L2) ∈ [0.3,0.9], w_λ(L0)=1.0 固定
- 制約: L0 ≥ L1 ≥ L2
- 目的: defense_in_depth × teacher_f1

【EX8】w_conf 摂動テスト
- w_conf に N(0, 0.2σ) の noise を5回加え、teacher_f1 の stddev ≤ 0.02 なら SSOT固定で十分

■ Phase 3: 補完・メタパラメータ

【EX9】ω_comp × ω_unk grid
- 格子: ω_comp ∈ {0.50,0.65,0.75,0.85,0.95} × ω_unk ∈ {0.3,0.4,0.5,0.6,0.7}
- 目的: teacher_f1 × complemented_precision

【EX10】n_min 閾値
- 変数: n_min ∈ {2, 3, 5, 8, 10, 15}
- 目的: complemented_precision ≥ 0.8 を満たす最小 n_min

【EX11】p (rarity %)
- 変数: p ∈ {5, 10, 15, 20, 30}
- 計測: rare technique カバレッジ率
- 目的: カバレッジ率 ≥ 0.6 を満たす最小 p

【EX12】u_f ファミリ上限
- 変数: u_f ∈ {⌈|C|/|F|⌉ × 1.0, 1.25, 1.5, 2.0, ∞}
- 目的: cross_family ≥ 0.7 を満たす最大 u_f（多様性確保）

■ Phase 4: AutoTune 安定性

【EX13】ESS_min × W_max
- 格子: ESS_min ∈ {|T|/4, |T|/3, |T|/2, 2|T|/3} × W_max ∈ {3, 5, 10, 20, 50}
- 計測: 5回実行の teacher_f1 stddev
- 目的: stddev ≤ 0.01 を満たすペア

【EX14】Bayesian optimization end-to-end
- 探索空間: Phase 2 の上位10%に絞った θ (最大9次元)
- 目的関数: teacher_f1 + 0.1 × kendall_tau
- 試行: 200回 (warmup 50 + Bayesian 150)
- ESS check: 各試行で ESS ≥ ESS_min を検証
- 出力: θ*, convergence plot, top-10 trials

■ Phase 5: 統合最終評価

Phase 1-4 の最適パラメータを固定し:
1. 全73シナリオで全メトリクスを計測（Table tab:metrics 全項目）
2. rev12 (η固定, 旧パラメータ) との paired t-test (n=73)
3. PREVENT: top-10 critical kill paths の遮断確率
4. 安定性: 全パラメータ ±5% 摂動で minJ_ok_rate ≥ 0.7 を確認

■ 出力要件

各実験で以下を保存:
1. params.json: 実験パラメータ
2. results.csv: シナリオ × メトリクスの結果テーブル
3. summary.json: 最適パラメータ、選定理由
4. plots/: 可視化（ヒートマップ、折れ線等）

最終出力:
- optimal_params.json: 全パラメータの最終値
- comparison_report.md: rev12 vs rev13 の改善サマリ
- experiment_log.csv: 全実験のトレーサビリティログ
```

---

## 8. 計算量の見積もり

| Phase | 実験数 | 1 run あたり | 合計 run | 備考 |
|-------|--------|-------------|---------|------|
| Phase 0 | 1 | 73 scenario | 73 | |
| Phase 1 | EX1-3 | 73 each | ~730 | |
| Phase 2 | EX4-8 | 代表5 scenario | ~700 | EX4 が最大 |
| Phase 3 | EX9-12 | 代表5 scenario | ~200 | |
| Phase 4 | EX13-14 | 代表5 + 全73 | ~1,300 | EX14 が最大 |
| Phase 5 | E1/E4/E5 | 73 each | ~220 | |
| **合計** | | | **~3,200 run** | |

1 run ≈ 1-5 秒とすると、全体で 1-4 時間程度。
Phase 2 の EX4 を代表5シナリオに絞ることで大幅に削減。
最終評価 (Phase 5) のみ全73シナリオ。

---

## 9. 代表5シナリオの選定基準

計算量削減のため Phase 2-4 では代表5シナリオを使用:

1. **Large**: technique数最大のシナリオ（scalability検証）
2. **Small**: technique数最小のシナリオ（edge case）
3. **High-teacher**: 教師ラベルとの一致率が最高のシナリオ（best case）
4. **Low-teacher**: 教師ラベルとの一致率が最低のシナリオ（worst case）
5. **Median**: teacher_f1 の中央値シナリオ（typical case）

E1 (Main) の初回実行で選定し、以後固定。

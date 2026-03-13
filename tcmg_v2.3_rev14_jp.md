# TCMG v2.3: 脅威–管理策多重グラフモデルによる反実仮想残余リスクに基づく管理策 Tiering、パス確率 PREVENT、event-scope weight ledger、運用チューニングの統合（rev14）

**Anonymous（expert-review draft, rev14）**

---

**Abstract** —
本稿は MITRE ATT&CK 技術と NIST SP 800-53 管理策を多重グラフとして統合する
Threat-Control Multiplex Graph (TCMG) v2.3 を整理し、反実仮想残余リスクに基づく
Risk Budget Tiering、KillWeb 経路遮断確率 PREVENT、event-scope weight ledger、
運用チューニングを一つの仕様へ統合する。
Rev14 では rev13 の全仕様を継承した上で、
(1) 668 件の phase4 マッピングを追加し、シナリオ条件フラグ standalone_only を導入、
(2) スタンドアロン（SA）シナリオモードを新設し、ネットワーク非依存 207 技法による独立 Tier 導出を定式化、
(3) 専門家レビュー（ACN v2.0、56 件オーバーライド）との 4 パターン差分分析と選択的受容プロセスを導入、
(4) ロックイン管理策（20 件）によるスタンドアロン境界の定義と、モデルベース＋ヒューリスティック 2 軸リスクアセスメントを実施、
(5) SA 最終 Tier（T1=117, T2=100, T3=790; モデルスコープ |C|=1007）を確定する†。
全量シナリオ（146 シナリオ）の性能は standalone_only フィルタにより Kendall τ_b=0.5731, cross-family CF=0.7459 に回復（rev13: τ_b=0.5784）。
SA モード単独では F1_T1=0.4819（P=40/67, R=40/99）を達成し、全量モードの F1_T1=0.432 を上回る。T1+T2 の教師カバレッジは TP12=78/99（F1_T12=0.444）。

**Index Terms** — Threat-informed defense, Control prioritization, Multiplex graph, Counterfactual residual risk, Submodular optimization, Kill-chain interruption, Standalone scenario, Lock-in controls.

**Rev14 正本差し替え注記:**
rev13 の全仕様を正本として保持。Rev14 では §X-E（SA シナリオモード）、§X-F（ACN レビュー統合）、§X-G（ロックイン管理策分析）を新設。§X-A のデータセット記述を v11.2.1（+668 edges）に更新。§XI に SA 固有の限界（§XI-H, I）を追加。§XII 結論を rev14 成果で更新。standalone_only フラグの仕様は §V-C' に追加。

---

## I. 序論

### A. 背景と動機

組織の脅威対抗能力向上において、ガイドラインが提供する多数の管理策（NIST SP 800-53 では約800個以上）から意味のある優先順位を導き出すことは本質的な課題である。一方、脅威インテリジェンスコミュニティは MITRE ATT&CK framework を通じて、実運用での攻撃手法（Technique）を体系化している。これら二つのドメイン——脅威側と対抗側——の間には、サイロ化と情報非対称が存在する。

既存のアプローチの問題点は以下の通りである。

- **非連携型:** MITRE ATT&CK での脅威評価と NIST による管理策選定が別々に行われ、結果の整合性が失われる。
- **静的重み付け:** リスク削減（counterfactual residual risk）を明示的に計算せず、heuristic な proximity や coverage メトリクスに依存。
- **説明性の欠如:** 個々の管理策の"除去効果"（removal effect）を定量化できず、優先順位の根拠を stakeholder に伝えられない。
- **層別・段階別の無視:** 攻撃の多次元性（layer, lifecycle, domain）を single objective に押し潰す。risk dilution が発生。
- **パス確率と非統合:** KillWeb（kill-chain network）のパス遮断確率を risk budget tier と分離。

### B. TCMG v2.3 による統合的アプローチ

TCMG（Threat-Control Multiplex Graph）は、脅威技術 T と管理策 C をノードとし、両者を意味論写像 E_TC で結ぶ多重グラフ G=(V,E,L) として脅威と対抗を単一の数学的構造に統合する。各層に異なる意味論を付与（DIRECT, UPSTREAM, DOWNSTREAM 等）することで、攻撃段階と防御段階の関係を明示的にモデル化する。

反実仮想残余リスク（counterfactual residual risk）とは、"特定の管理策群 S が無い場合、技術 t による残余リスクがどの程度増大するか"を定量化する手法である。これは greedy 集合選択による Tier1（必須管理策）を導き、その過程で各管理策の除去効果 ΔR⁻ も計算できる。

Rev13 の主要改訂は、rev12 で Addendum に遺留された定義を本文に統合し、参照実装との乖離をゼロにすることにある。

### C. Rev14 の主要な改訂

**(a) マッピング拡張と standalone_only フラグ:** 668 件の phase4 マッピングを defense_data v11.2.1 に追加。これらは SA 環境固有の管理策–技法関係を表すため、standalone_only: true フラグを付与し、全量シナリオ（include_standalone_only=False）では自動除外。全量モードの Kendall τ_b は 0.5318（無フィルタ）→ 0.5731（フィルタ後）に回復（原値 0.5784 との差 Δ=-0.005）。

**(b) SA シナリオモード:** ネットワーク依存技法 48 件を除外した 207 技法シナリオでの独立 Tier 導出。T1=67, T2=185（モデル）→ 調整後 T1=80, T2=179（ロックイン昇格+不適切管理策降格）→ 最終 T1=117, T2=100（ACN レビュー統合後）。

**(c) ACN レビュー統合:** 専門家 56 件のオーバーライド（T1→T2: 21 件, T2→T1: 18 件, T3→T1: 17 件）を SA 調整 Tier と差分分析。4 パターン（ACN T1 非達、SA T1 独自、SA T2 vs ACN T3、ACN T2 vs SA T3）に分類し、ネットワーク依存管理策（sc-7.4/7.9/7.10, si-4.14）の除外判定を含む選択的受容プロセスを定式化。

**(d) ロックイン管理策と 2 軸リスクアセスメント:** SA 隔離境界を定義する 20 件のロックイン管理策について、14 件の高懸念（オーバースペック候補）を同定。モデルベース（カバレッジ Δ=-9.7%, 全喪失技法 0 件）とヒューリスティック（SA 隔離特化 5 軸：隔離境界直接性・代替不可能性・運用フェーズ・違反即時性・DIRECT マッピング数）の 2 軸で評価し、高 6/中 3/低 5 にリスク分類。

### C'. Rev13 の主要な改訂（継承）

**(a) 効果モデルの完全化:** rev12 の一元的スカラー η を、η（全体スケーリング）と base(c,t)^{α_effect}（ペア別効果分解能）に分離。明示的なゲート関数 g(c,t)（写像ゲート）、g^Σ(c,t)（プロファイルゲート）を追加。

**(b) atom-weight 射影の改善:** max 射影（リスク回避）から期待値射影（情報損失最小化）への変更。RC1（リスク認識）要件を満たしながら、層別リスク貢献を保存。

**(c) GOV 擬似 atom のモード分離:** ガバナンス系管理策（例：AC-1）を technique 抑止モデルに無理に押し込まず、TC2 として追加 atom で扱う。multi-objective と single-objective でモードを切り替え。

**(d) Tier2/Tier3 の再定義:** 従来の"knee point 以降"から、plateau 領域（marginal gain < β ΔR(1)）の明示的定義へ。Tier2/Tier3 は「運用優先度の意思決定支援層」として、Tier1 の目的関数 R(S) を変更することなく、4軸の辞書式順序付けで再順序付け。

**(e) normative 実験プロトコル:** E0(CI), E1(Main), E2(Pareto), E3(Tier1 sweep), E4(Baseline), E5(PREVENT) を固定。I/O スキーマも統一。

### D. 設計指導原則

**飛躍ゼロ原則（Zero-Gap Principle）:**
本稿の全数式は参照実装の唯一の定義に対応し、逆も成り立つ。写像ゲート g(c,t) が Tiering 側で補完を行えば、PREVENT 側でも同一仕様で補完。CoverageMode（STRICT/LAYER/HYBRID）は両側で統一。silent failure を排除し、監査可能性を確保。

**透明性と説明責任（Transparency）:**
Tier1 の各管理策について除去効果 ΔR⁻ を報告可能。Tier3 に理由コード（ACCEPT, SCOPE, PREREQ, 等）を付与。AutoTune でもパラメータ更新トレースを保存。

**段階的意思決定（Staged Decision Making）:**
Tier1 は最適化対象（greedy 近似比 ≥ 0.63 guaranteed）。Tier2/Tier3 は最適化ではなく、運用制約下での補助情報。

### E. 本稿の構成

§II では TCMG v2.3 の要件 R1–R9 を説明。§III で多重グラフ定義と意味論写像。§IV で保守的ランキング。§V で TechCell と反実仮想リスク定式化。§VI で Risk Budget Tiering と plateau 定義。§VII で PREVENT と path-based 遮断確率。§VIII で weight ledger と Bayes 的解釈。§IX で運用チューニングと AutoTune。§X で評価と normative プロトコル。§XI で限界と設計トレードオフ。§XII で結論。Appendix では w_e(t) の理論的背景、max 射影、補完リンク推定、不変条件テストを掲載。

---

## II. 要件と設計原則

TCMG v2.3 は、脅威と管理策の統合モデルとして、以下の9つの要件に従う。

**R1 保守性 (Stability)**
小摂動（パラメータの ±5% 変化、SSOT weight の編集 1件）に対して Tier ランキングが安定する。min-Jaccard 監査により、top-20 管理策の Kendall τ_b ≥ 0.7 を目指す。rank inversion による不測の再序が起きないこと。

**R2 透明性 (Transparency)**
Tier1 の各管理策 c に対して、当該の eff 値と除去効果 ΔR⁻(c; S₁) を明示的に報告可能。stakeholder が"なぜこの管理策が top-X に入るのか"を理解できる。

**R3 スコープ適応性 (Scope Adaptability)**
同一の threat-control マッピングと parameter から、change-of-measure で複数 scenario を処理。event-scope weight ledger w_e(t) でスコープ重み付けを modular に実装。

**R4 教師あり調整 (Supervised Tuning)**
専門家が管理策に Tier ラベル y_c ∈ {1,2,3} を与えた場合、モデル出力 ŷ_c(θ) との乖離を損失関数で定義し、parameter exploration（grid search, Bayesian optimization）で自動 calibration。

**R5 依存関係 (Dependencies)**
ファミリ前提条件（xx-1 → xx-*, parent → enhancement）、強化関係（enhancement → base），実装順序（sequencing）を扱える。Related Controls は Tier2 の re-ranking スコアに組み込む（**Tier1 の R(S) には伝播しない**——§XI-F 参照）。

**R6 説明可能性 (Explainability)**
Tier3 の各管理策に理由コード付与：ACCEPT（組織方針で除外）、SCOPE（スコープ外技術のみが対象）、PREREQ（前提条件未達）、COST（実装コスト過高）、FRICTION（operational friction）、DUPLICATE（別管理策が既にカバー）、SHARED（shared service の未定義）、LEGACY（レガシー環境での未サポート）、EVIDENCE（根拠データ不足）。

**R7 写像網羅性 (rev13)**
明示的な写像レコード（g= STRICT）が無い場合、層重複に基づく補完リンク（g= LAYER）でも効果を判定。写像欠損が管理策効果をゼロに固定しない仕組み（CoverageMode）。

**R8 射影忠実度 (rev13)**
多次元リスク曲面（TechCell a=(t,λ,k,d)）を単一目的 R(S) に射影する際、情報損失を最小化。期待値射影（TC1: 式 w_atom）を推奨。max 射影（TC0 上界）は Appendix B に限定。

**R9 段階的意思決定 (rev13)**
Tier1 は目的関数 R(S) の greedy 最適化。submodularity 監査の対象。Tier2/Tier3 は「同等リスク削減候補の中での運用優先度」による意思決定支援。目的関数の変更は許さない（plateau 領域での parallel re-ranking）。

これら要件の満足を確認するためのテストとメトリクスは §X で詳述。

---

## III. 脅威–管理策多重グラフ (TCMG)

### A. 多重グラフ定義

TCMG は層集合 L = {l_T, l_C} を持つ多重グラフ G=(V,E,L) として定義される。

```
V = T ∪ C                          … (1)
E = E_TT ∪ E_CC ∪ E_TC             … (2)
```

ここで、

- **T** = {MITRE ATT&CK technique ID} は攻撃技術の集合。各要素 t ∈ T は ID 体系 x.y.z（例：T1078.001）で一意識別される。
- **C** = {NIST SP 800-53 control ID} は統治・保護管理策の集合。各要素 c ∈ C は例 AC-1, SC-7 で識別。
- **E_TT** ⊆ T × T は technique 間の遷移を表現。エッジタイプは cooccurrence（同一侵害に共起）、causal（因果的遷移）、flow（情報フロー）等。これは KillWeb（kill-chain network）の基礎となる。
- **E_CC** ⊆ C × C は control 間の依存・関連を表現。例：AC-6（最小権限）→ AC-3（アクセス制御）のような prerequisite edge。また NIST の related-controls メタデータも含む。
- **E_TC** ⊆ C × T は管理策と技術の意味論写像。各 (c,t) ∈ E_TC は写像タイプ M(c,t)、信頼度 w_conf(c,t)、生効果 base(c,t) の 3-tuple を付帯。

層 l_T と l_C は特に attack layer（Initial Access, Execution, Persistence 等）と control lifecycle（governance, hardening, detection, response 等）を区別し、層別の marginal contribution を追跡可能にする。

### B. 意味論写像タイプ

各 (c,t) ∈ E_TC はタイプ M(c,t) ∈ M を持つ。写像タイプの集合は

```
M = {DIRECT, UPSTREAM, DOWNSTREAM, GLOBAL, ADJACENT, NONE}  … (3)
```

各タイプの意味と実装例：

**DIRECT (直接抑止):** 管理策 c が技術 t の実行を直接的に阻止・困難化する。例：T1021（Remote Services）に対して SC-7（Boundary Protection; firewall/IDS）。w_m(DIRECT) = 1.00（最大重み）。

**UPSTREAM (上流強化):** 管理策 c が技術 t へ至る前段階を強化し、前提条件を満たしにくくする。例：T1078（Valid Accounts）に対して IA-2（Authentication）。w_m(UPSTREAM) = 0.85。

**DOWNSTREAM (検知・対応・復旧):** 管理策 c が技術 t の実行後の検知・検出・対応・復旧を支援。例：T1082（System Information Discovery）に対して SI-4（Information System Monitoring）。w_m(DOWNSTREAM) = 0.70。

**GLOBAL (統治・横断):** 管理策 c が組織全体の security posture、governance, awareness を改善し、複数技術への間接的効果を持つ。例：AT-1（Security Awareness）。w_m(GLOBAL) = 0.55。

**ADJACENT (隣接層の間接効果):** 管理策 c が技術 t と異なるレイヤーにあり、隣接 layer での効果を通じて t に間接的に影響。w_m(ADJACENT) = 0.55。

**NONE (無関連):** 技術と管理策に本質的な関連がない。w_m(NONE) = 0.00。

**Table I: 写像タイプ重みの参考値（θ* 最適値 / SSOT baseline）**

| 写像タイプ | θ* 最適値 | SSOT baseline |
|-----------|----------|---------------|
| DIRECT     | 1.00 | 1.00 |
| UPSTREAM   | **0.95** | 0.85 |
| DOWNSTREAM | **0.60** | 0.70 |
| GLOBAL     | **0.45** | 0.55 |
| ADJACENT   | **0.45** | 0.55 |
| NONE       | 0.00 | 0.00 |

> **注記:** θ* 最適値は 146 シナリオでの Bayesian optimization（EX14, 50 trials）による。データ依存のため、SSOT baseline を併記し環境変化時の再チューニングを推奨。EX4（grid 単独）では UP=0.70 が最適だったが、EX14（joint optimization）で UP=0.95 に反転しており、パラメータ間の相互作用が大きいことを示す。

実装上、写像レコードは (technique_id, control_id, mapping_type, confidence, base, source) の 6-tuple で SSOT（Single Source of Truth）データベースに保存。source は例えば Center for Threat-Informed Defense の Mappings Explorer、D3FEND, NIST Cybersecurity Framework Reference との紐付け ID。

### C. 写像信頼度と一意性ボーナス

各写像 (c,t) は信頼度重み w_conf(c,t) ∈ [0,1] を付帯。SSOT では信頼度レベルを HIGH/MEDIUM/LOW/UNKNOWN で定義し、以下に写像:

- HIGH: 1.0（複数独立ソースで確認、強い文献根拠）
- MEDIUM: 0.8（単一ソース、仮説的だが妥当）
- LOW: 0.6（推測的、弱い根拠）
- UNKNOWN: 0.5（データ不足）

また、uniq(t) ∈ [0,1] は技術 t の"代替しにくさ"を表現する指標。uniq ボーナス係数 γ ≥ 0 で寄与を調整：

```
uniq_bonus = 1 + γ · uniq(t)
```

> **実験結果:** γ = 0（uniq bonus 無効）が grid 単独では最適（EX5）。ただし Bayesian optimization（EX14）の joint 最適化では γ = 0.05 が選択された。現データでは technique uniqueness の寄与は限定的であり、データベース拡張時に再評価を推奨。

---

## IV. 保守的ランキング (v2 ベースライン)

脅威と管理策の統合なしに、最小限の情報でクロスチェックするための保守的スコアを定義する。

```
Score_v2(c) = ThreatCoverage(c) · GraphStrength(c)    … (4)
```

**ThreatCoverage(c):**

```
ThreatCoverage(c) = |{t ∈ T : (c,t) ∈ E_TC}| / |T|_active    … (5)
```

管理策 c が写像される technique の数を、アクティブな技術総数で正規化。

**GraphStrength(c):**

```
GraphStrength(c) = (|{c' ∈ C : (c,c') ∈ E_CC}| + 1) / |C|_active    … (6)
```

control の related controls や前提条件の多さ。+1 は isolated controls も penalize しすぎないための修正。

v2.3 では Score_v2 を別チャネルの sanity check、baseline 比較の材料として報告。

---

## V. TechCell 反実仮想残余リスク

### A. リスクアトム (TechCell) の定義

TechCell はリスクを多次元で分解するための基本単位。Technique t ∈ T、Attack Layer λ ∈ Λ、Lifecycle k ∈ K、Domain d ∈ D の直積で定義される atomic risk unit:

```
a = (t, λ, k, d) ∈ A = T × Λ × K × D    … (7)
```

TechCell の役割は、単一スカラー risk 値では失われる多次元情報を保存すること。ただし完全直積に対して個別に risk を定義すると、risk dilution（§XI-A）が起こる。そのため、rev13 では3つの運用モードを定義：

- **TC0 (最小構成):** w_atom(t) = 1（層別重みなし）。rev12 形式との互換性確保。
- **TC1 (期待値射影、推奨):** attack-layer 分布から基準 layer への混合比で加重。
  ```
  w_atom(t) = Σ_λ π_{t,λ} · w_λ(λ)    … (8)
  ```
  **理論的位置づけ:** TC1 は完全直積 TC_full における marginal contribution の first-order approximation として解釈できる。TC_full 空間 A = T × Λ × K × D で定義される risk R_full(S) = Σ_a w(a) · factor_S(a) に対し、technique t への marginal contribution は Σ_λ π_{t,λ} · w_λ(λ) · [per-layer marginal] となる。TC1 はこの層別 marginal を E_π[w_λ] = Σ_λ π_{t,λ} · w_λ(λ) で近似する。すなわち TC1 = E[w_λ | t] は TC_full の marginal risk contribution の first-order（線形混合）近似であり、層間の交互作用（higher-order terms）を無視する代わりに、O(|T|) の計算量で TC_full の主要な変動を捕捉する。max 射影（TC0 上界）は TC_full の worst-case bound に相当する。
- **TC2 (GOV 擬似 atom 加算):** R(S) = R_T(S) + Σ_f w_gov · residual_S(GOV:f)。ガバナンス系管理策を technique model に無理に押し込まず、追加リスク atom として加算。詳細は §XI-C。
- **TC_full (概念モデル):** 完全直積。multi-objective formulation で活用。

> **実験結果（EX1）:** TC2 が teacher_f1 = 0.197 で最高（TC0 = 0.141, TC1 = 0.143）。GOV 擬似 atom が policy 管理策の Tier 分類を大幅に改善し、TC0/TC1 → TC2 で F1 が **+40%** 改善。TC2 選定は統計的に有意（73 シナリオ横断）。

### B. アトムリスク と atom-weight 射影 (rev13)

TechCell を定義した後、technique t の事前リスク（prior）は:

```
risk(t) = w(t) · w_atom(t) · w_e(t)    … (9)
```

ここで w(t) は threat likelihood、w_atom(t) は層別重み射影（TC0/TC1/TC2 で異なる）、w_e(t) は event-scope weight。

### C. 効果モデル (rev13: rev12 式(6) を置換)

プロファイル Σ 下での管理策 c の技術 t に対する効果を3段階で定義。

#### 段階 1: レコード由来の生効果値

base(c,t) ∈ [0, 1] は写像レコードの SSOT 効果値。例えば、「SC-7 (Boundary Protection) が T1021 (Remote Services) を何%削減するか」を domain 知見から直接推定。**単位は effect ratio（0～100%）であり、正規化により [0, 1] に収まることが保証される。** レコード固有の base が無い場合はデフォルト base(c,t) = 1（rev12 の η= 定数の特殊ケース）。

> **P0 Fix 3 明示:** base(c,t) の値域は [0, 1] である。SSOT データベースにおいて raw 値が 0–100 スケールで格納されている場合、ロード時に 1/100 正規化を適用する。参照実装では `clamp(raw_base / 100, 0, 1)` で保証。

```
x_{c,t} := η · base(c,t)^{α_effect} · w_m(m_{c,t}) · w_conf(q_{c,t}) · (1 + γ · uniq(t))    … (10a)

eff_raw(c,t) := min(1-ε, max(0, x_{c,t}))    … (10b)
```

ここで ε = 10⁻⁹ は除去効果計算（式 18）での 0 除算を防ぐために必須。(10a) で中間変数 x_{c,t} を計算し、(10b) で [0, 1-ε] にクランプする。

**η ∈ (0, 1)** は全体スケーリング係数であり、「単一管理策が一技術を完全緩和する」退化を防止する飽和制約である。rev12 では η が base(c,t)=1 と結合した定数として機能したが、rev13 では η と base(c,t)^{α_effect} を独立パラメータとして分離: η は全効果の上限スケールを制御し、base^{α_effect} は管理策–技術ペアの相対的効果分布の分解能を制御する。

**α_effect ∈ [0, ∞)** は raw effect の感度パラメータ: α_effect=0 で base^0=1（全レコード均一、rev12 互換）、α_effect=1 で base(c,t) をそのまま使用。

> **実験結果:** η=0.30, α_effect=1.0 で eff spread が 8 distinct values / 1.8x range（α_effect=0）から 33 distinct values / 26x range に拡大。greedy の ΔR 判別力が向上し、F1 が 0.376 → 0.389（technique model 単体）に改善。Precision は 0.41 → 0.58 と大幅に向上。

#### 段階 2: プロファイル・写像ゲート

プロファイルゲート g^Σ(c,t) と写像ゲート g(c,t) が効果の適用可否を決定：

```
              ⎧ 0              if g^Σ(c,t) = 0   (プロファイル不適合)
eff(c,t|Σ) = ⎨ 0              if g^Σ(c,t) = 1 ∧ g(c,t) = 0  (写像欠損)
              ⎩ eff_raw(c,t)   otherwise
              … (11)
```

> 実装上は g^Σ を先に評価し、0 なら eff_raw の計算をスキップする（短絡評価）。

#### 段階 3: CoverageMode

写像ゲート g(c,t) は3つの CoverageMode で実装：

- **STRICT:** g(c,t) = 1[(c,t) ∈ E_TC]。明示的な写像レコードが存在する場合のみ効果あり。
- **LAYER:** g(c,t) = 1[L(c) ∩ Layers(t) ≠ ∅]。管理策 c が属する layer と技術 t が属する layer に重複がある場合、効果を認める。
- **HYBRID:** g = max(g_STRICT, g_LAYER)。g_LAYER=1 だが g_STRICT=0 の場合（補完リンク）、base と信頼度を保守的デフォルトで置換。

> **実験結果（EX2）:** STRICT と HYBRID が同等（F1 = 0.274）。LAYER 単独は F1 = 0.070 と極端に低い。現データでは gap_count = 0（全写像が明示的に存在）のため LAYER 補完が実質不要。LAYER の低性能の本質は、**エッジ密度の爆発による ΔR の判別力喪失**にある。LAYER モードは補完リンク 92,690 ペアを追加し（明示リンク 89,791 の約 1.03 倍）、エッジ密度を実質 2 倍に膨張させる。補完リンクの平均 eff = 0.169 は明示リンクの 0.052 の 3.3 倍であり、これにより全管理策が多数の technique に均等に効くように見える"一様化"が起こり、greedy の各ステップでの ΔR 差分が縮小して、管理策間の優先順位が付かなくなる。すなわち LAYER 単独は edge density の増大により discriminative power of ΔR を破壊する。

**補完リンクのデフォルト値:**
LAYER のみで発火した場合、base_comp(c,t) と信頼度デフォルトを使用。同一 layer の条件付き平均 b̄_{c,λ*} を用い、層別サンプルが n_min（SSOT default: 5）未満なら、すべての明示 base の全体平均にフォールバック。w_m := ω_comp（推奨値 0.85）、w_conf := ω_unk（推奨値 0.50）。

> **飛躍ゼロ原則:** g(c,t) は Tiering 側の eff と PREVENT 側の eff_prev の双方に同一仕様で適用。片側のみ補完、データ不足時の個別判断は禁止。CoverageMode も統一。

### D. 飽和と残余リスク

管理策集合 S ⊆ C を実装した場合、technique t の残余リスク係数を noisy-OR（multiplicative model）で計算：

```
factor_S(t) = Π_{c ∈ S} (1 - eff(c,t|Σ))    … (12)
```

選択集合 S に対する総残余リスクは:

```
R(S) = Σ_{t ∈ T_scope} w(t) · w_atom(t) · w_e(t) · factor_S(t)    … (13)
```

### E. 単調性・劣モジュラ性（条件付き）

リスク削減関数を F(S) = R(S₀) - R(S) ≥ 0 で定義。eff(c,t|Σ) が S に依存しない静的パラメータで、全て [0,1] に収まり、base(c,t), w_m, w_conf が正定数なら、F(S) は単調増加かつ劣モジュラである。

ただし、集合依存を導入すると保証が崩れる。故に監査が必須：E0(Sanity CI) で単調性テスト T1, T4 等を毎リリースで走査。

### F. プロファイルゲート g^Σ

プロファイル Σ は許可層 L_allow(Σ) を指定する仕組み。GOVERNANCE 系管理策（AC-1, AT-1 等）は profile 制約に引っかからない（組織全体に適用可能）。

```
sysOK_Σ(t) = 1[Layers(t) ∩ L_allow ≠ ∅]           … (14)
sysOK_Σ(c) = 1[L(c) ∩ L_allow ≠ ∅]  (exception: GOVERNANCE ∈ L(c) ⇒ 1)  … (15)
g^Σ(c,t) = sysOK_Σ(c) · sysOK_Σ(t)               … (16)
```

### G. 反実仮想除去効果 ΔR⁻ (rev13)

説明責任のため、管理策 c が選択集合 S に貢献する**除去効果**を計算：

```
ΔR⁻(c; S) = R(S \ {c}) - R(S) ≥ 0    … (17)
```

noisy-OR 乗算モデルにより、逆算は O(|T|) で可能：

```
residual_{S\{c}}(t) = factor_S(t) / (1 - eff(c,t|Σ))    … (18)
```

式 (10b) の ε-clamp により分母は最低 ε = 10⁻⁹ が保証される。

> **ΔR⁻ と ΔR_add の区別（P0 Fix 1）:** ΔR⁻(c; S) は「S から c を除去した場合のリスク増加」（removal effect）を測定する。一方、§VI-E の Tier2 軸(1) では ΔR_add(c|S₁) = R(S₁) - R(S₁ ∪ {c})（**追加** marginal gain）を使用する。前者は S に含まれる c の寄与の事後評価、後者は S₁ に含まれない c の追加価値の事前評価であり、両者は一般に一致しない。

**監査と整合性チェック:**
Tier1 の greedy 選択順位と ΔR⁻ の除去順位を Kendall τ_b rank correlation で比較。τ_b ≥ 0.7 は健全、0.5 ≤ τ_b < 0.7 は要レビュー、τ_b < 0.5 は警告。

> **実験結果:** kendall_tau = 0.616 ± 0.267（146 シナリオ平均）。

### C'. standalone_only フラグ仕様（rev14 追加）

defense_data v11.2.1 の各マッピングエッジ (c,t,λ) に対し、オプショナル属性 `standalone_only: bool` (default=false) を定義。

**セマンティクス:** standalone_only=true のエッジは、SA（スタンドアロン）環境でのみ成立する管理策–技法関係を表す（例: USB 媒体経由攻撃に対する物理検査管理策）。ネットワーク接続を前提とする全量シナリオでは、これらのエッジは因果的に無効であるため除外する。

**フィルタロジック:** `build_control_effects_for_scenario(include_standalone_only: bool)` において、include_standalone_only=False（全量モード）の場合、standalone_only=true のエッジを E_TC から除外。include_standalone_only=True（SA モード、default）の場合は全エッジを包含。

**対象:** phase4 で追加した 668 エッジ（57% が非 Teacher 管理策 PE/AT/PS/MP/PM を対象）。これらは SA 隔離環境での物理的・人的・保守系管理策の防御効果を表現する。

---

## VI. Risk Budget Tiering と Tier 境界

### A. 基準の分離

**参照ベースライン B_ref:** 正規化用の baseline。例えば、NIST Low 調和管理策セットで R(B_ref) を計算。Risk Budget Tiering では R_target = τ_r · R(B_ref) で目標設定。

**実装済み仮定 S₀:** Tiering の出発点となる already-deployed controls セット。S₀ ⊂ S₁ が保証される。

### B. リスク予算と Tier1-A 構成（greedy リスク削減）

```
R_target = τ_r · R(B_ref)    … (19)
```

τ_r ∈ (0,1) は target risk ratio（Kendall τ_b との記号衝突を避けるため τ_r と表記）。

> **実験結果（EX6, EX14）:** τ_r = 0.30 が θ* で選択。|S₁_A| = 57 controls。rratio_ref0 = 0.277。

**Algorithm: Greedy Tier1-A Selection**

```
1. S ← S₀, S₁_A ← ∅
2. While R(S) > R_target and |S₁_A| < |C|_candidate:
3.   c* ← argmax_{c ∈ C\S} ΔR(c | S)
4.   Check feasibility of c* (dependencies, profile)
5.   If feasible:
6.     S ← S ∪ {c*}, S₁_A ← S₁_A ∪ {c*}
7. Output S₁_A, {ΔR⁻(c; S₁_A)} for explanation
```

submodularity により、greedy は optimal に対して近似比 (1 - 1/e) ≈ 0.632 を保証。

### B'. Tier1-B: 構造的重要度 Ψ（rev13 新設）

Tier1-A は ΔR（技術的リスク削減）のみで選択するため、ガバナンス・物理・計画系管理策で ATT&CK テクニックに直接写像されないが組織全体の防御基盤として不可欠な管理策を捕捉できない。Tier1-B は NIST SP 800-53 の階層構造（ファミリ → base control → enhancement）に基づく構造的重要度 Ψ(c) で補完する。

#### 直接カバレッジ δ(c)

δ(c) は管理策 c の**構造的カバレッジ幅**（脅威重みと独立な、層重み付き効果の総和）を測定する。Tier1-A の目的関数 R(S)（式 13）が w(t)·w_e(t) で脅威重要度を反映するのに対し、δ(c) は意図的に w(t)·w_e(t) を含めず、ガバナンス・物理系管理策のように脅威に直接紐付かない管理策の構造的寄与を捕捉する。

```
δ(c) = Σ_{t ∈ T} eff(c,t|Σ) · w_atom(t)    … (19a)
```

#### 伝播集約 Φ(c)

管理策 c の descendants（enhancement 群）のカバレッジを距離減衰で集約：

```
Φ(c) = δ(c) + α · Σ_{c' ∈ desc(c)} β_d^{d(c,c')} · δ(c')    … (19b)
```

ここで desc(c) は NIST 階層での c の子孫（base → enhancement, enhancement → sub-enhancement）、d(c,c') は階層距離、α は伝播強度、β_d は距離減衰パラメータ（推奨: α=0.8, β_d=0.5）。β_d は plateau 閾値 β（§VI-E）とは異なる記号である。

#### 媒介中心性 BC(c)

管理策 c の E_CC グラフ上でのサンプル媒介中心性。構造的にハブとなる管理策を捕捉。

#### 統合スコア Ψ(c)

```
Ψ(c) = (1-λ) · Φ̂(c) + λ · BC(c)    … (19c)
```

Φ̂ は min-max 正規化後の Φ、λ は混合パラメータ（推奨: λ=0.1）。

**Tier1-B 選択:** Ψ 上位 k_B 個を Tier1-B とする。

#### Tier1 統合

```
S₁ = S₁_A ∪ S₁_B    … (19d)
```

順序は S₁_A の greedy 順に続き、S₁_B \ S₁_A を Ψ 降順で追加。

> **実験結果:** τ_r=0.30, k_B=50 で |S₁|=77（A=57, B_only=20）。教師ラベルとの F1=0.432, P=0.494。Tier1-B のみの精度 P=0.657（23/35 が教師 Tier1）、governance.policy 層と physical.facility 層の管理策を効果的に捕捉。

### C. 退縮解と分散制約

単一ファミリへの過集中を避けるため、ファミリ上限 u_f を導入。

> **実験結果（EX12）:** u_f = ∞（制約不要）が最適。greedy Tier1 が 30–40 controls で u_f 上限に到達しないため感度なし。

### D. Tier2/Tier3 の従来定義

rev12 では Tier1 と Tier2/Tier3 の分界を knee point で定義し、Tier3 に理由コードを付与していたが、knee point の定義が曖昧だった。

### E. Tier2/Tier3 の再定義: ΔR 継続 ∪ Ψ 上位パーセンタイルによる多軸選定 (rev13)

#### 設計原則の切り分け

**Tier1 の目的:** R(S) と構造的重要度 Ψ の2軸で、組織防御の中核管理策セットを導出。

**Tier2/Tier3 の役割:** Tier1 で選定されなかった管理策の中で、追加リスク削減効果 ΔR_add または構造的重要度 Ψ が閾値以上のものを Tier2（推奨管理策）、残りを Tier3（任意管理策）とする。

#### Tier2 の選定基準（2軸合併）

Tier2 の集合選定は greedy 全順序の continuation（逐次 marginal gain）と構造的重要度 Ψ の2軸で行う。

**軸 ΔR: greedy continuation の逐次 marginal gain**

greedy algorithm（§VI-B の Algorithm と同一）を S₁_A 以降も τ_min = 0.01 まで走らせた全順序 (c₁, c₂, ..., c_N) を得る。各ステップ k での逐次 marginal gain は：

```
ΔR_cont(k) = R(S_{k-1}) - R(S_k)    where S_k = {c₁,...,c_k}    … (20')
```

S₁ に含まれない管理策のうち ΔR_cont ≥ ε を満たすものを S₂_ΔR とする。

> **ΔR_cont vs ΔR_add の区別:** ΔR_cont(k) は greedy 全順序の k 番目ステップでの逐次 marginal gain であり、submodularity による diminishing returns を反映する。一方 ΔR_add(c|S₁) = R(S₁) - R(S₁ ∪ {c})（式 21）は S₁ を固定して各 c を独立に評価するため、管理策間の overlap を考慮しない。Tier2 の集合選定には ΔR_cont（自然な elbow 構造を持つ）を用い、Tier2 内の re-ranking には ΔR_add（候補間の公正比較）を用いる。

```
S₂ = S₂_ΔR ∪ S₂_Ψ    … (20)
```

```
S₂_ΔR = {c ∉ S₁ | c ∈ greedy continuation, ΔR_cont(c) ≥ ε}    … (20a)
S₂_Ψ  = {c ∉ S₁ ∪ S₂_ΔR | Ψ(c) ≥ Ψ_{p%}}    … (20b)
```

ε は逐次 marginal gain の閾値、Ψ_{p%} は Ψ 分布の上位 p パーセンタイルの値。

```
S₃ = C \ (S₁ ∪ S₂)    … (20c)
```

> **実験結果:** ε=0.05, p=15% で |S₂|=166（ΔR_cont 由来 95, Ψ 由来 71）。|S₁|=77, |S₁∪S₂|=243, |S₃|=764。教師ラベル TP12=62/99（T1+T2 で教師 Tier1 の 62.6% を捕捉）。R(S₁∪S₂)/R(∅)=0.234（全リスクの 76.6% を削減）。

#### NIST baseline との独立的一致（rev13 検証結果）

TCMG の Tier 分類は NIST SP 800-53B baseline から独立に導出されるが、結果的に NIST Moderate baseline と高い一致を示す。これはモデルの妥当性を独立に裏付ける外的検証である。

| 指標 | 値 |
|------|-----|
| |S₁∪S₂| | 243 |
| |MODERATE| | 287 |
| Intersection | 129 |
| Jaccard(S₁∪S₂, MOD) | **0.322** |
| Precision (S₁∪S₂ → MOD) | 0.531 |
| Recall (MOD → S₁∪S₂) | 0.449 |
| HIGH baseline 内 rate | 61.7% |

TCMG が MODERATE より多く選定する層は network.perimeter（TCMG=23, MOD=12）、identity.authz（25 vs 21）、network.traffic（7 vs 1）であり、ATT&CK テクニック密度の高い領域で技術的リスク分析が追加管理策を要請していることを示す。一方、MODERATE が TCMG より多い層は physical.facility（9 vs 28）、governance.process（17 vs 34）、external.supply_chain（1 vs 10）であり、ATT&CK フレームワークのスコープ外の管理策群が乖離の主因である。

> **重要:** Jaccard 0.32 は「低い一致」ではなく、「異なる導出方法にもかかわらず1/3以上の管理策が共通」と解釈すべきである。NIST Moderate は compliance-driven な静的ベースライン、TCMG は threat-informed な動的リスク分析であり、両者の目的・手法が根本的に異なることを考慮すると、この水準の一致は構造的な妥当性を示す。

#### Tier2 内の再順序付けスコア（辞書式、固定宣言）

Tier2 集合 S₂ 内の順序は以下の **5 軸の辞書式（lexicographic）順序で決定性を持って再決定する**。軸の優先順位は以下の通り固定であり、変更は SSOT の版管理対象とする：

```
Priority 1: ΔR_add(c|S₁)        降順 (大きいほど優先)
Priority 2: PreventSupport(c|S₁) 降順
Priority 3: RelatedSupport(c,S₁) 降順
Priority 4: RaritySupport(c)     降順
Priority 5: control_id           昇順 (lexicographic tie-break)
```

**決定性保証:** 全 5 軸を適用した後、同一スコアの管理策は存在しない（Priority 5 の control_id が一意であるため）。

**(1) ΔR_add(c|S₁): Tier1 固定での追加 marginal gain**

```
ΔR_add(c|S₁) = R(S₁) - R(S₁ ∪ {c})    … (21)  [P0 Fix 1]
```

> **P0 Fix 1 注記:** 本軸は c ∈ S₁ ではない管理策の**追加**効果を測定する。式 (17) の ΔR⁻（除去効果）とは定義が異なる。

**(2) PreventSupport(c|S₁): PREVENT パス上での重要性**

KillWeb パス上の technique 重要度との alignment。後述 §VII。

**(3) RelatedSupport(c, S₁): 前提条件・周辺整備の充足度**

Tier1 管理策の前提条件をどの程度 c が充足するか。

> **P0 Fix 5 注記:** RelatedSupport は Tier2/Tier3 の re-ranking にのみ使用する。Related Controls のエッジ情報は R(S) の計算に伝播しない（§XI-F 参照）。

**(4) RaritySupport(c): 希少 technique への特化カバレッジ**

写像が少ない technique（bottom p%）への効果和。

**(5) tie-break: control_id 昇順**（決定性保証）

**重要な設計ポイント:** このスコアリングは R(S) の定義を変更しない。Tier1 の greedy selection は純粋に ΔR に基づく。Tier2/Tier3 は最適化対象外の「意思決定補助資料」である。

---

## VII. PREVENT: パス確率によるキルチェーン遮断

### A. パス抽出と基準尤度

脅威遷移グラフ G_T = (T, E_TT) 上で、開始集合 T_src から目的集合 T_tgt へのパス集合 P を抽出。

パス p = (t₁ → t₂ → ⋯ → t_m) ∈ P の基準尤度（prior probability）：

```
P₀(p) = Π_{i=1}^{m-1} w̃(t_i → t_{i+1}) · Π_{i=1}^{m} π(t_i)    … (22)
```

ここで w̃(t_i → t_{i+1}) は edge weight（遷移確率）、π(t_i) は technique の prevalence。

> **P0 Fix 2（正規化に関する注記）:** パス集合 P がグラフ全体の exhaustive enumeration である場合に限り Σ_{p∈P} P₀(p) = 1 が成立する。しかし実装では depth-limited search（maxDepth）と beam search（top-K paths）で上位パスのみを抽出するため、一般に Σ_{p∈P_K} P₀(p) < 1 となる。したがって P₀(p) は確率分布ではなく、unnormalized な尤度スコアとして扱う。top-K 近似の質を監査するため、**相対被覆率** mass_coverage(K; K_max) = Σ_{p∈P_K} P₀(p) / Σ_{p∈P_{K_max}} P₀(p) を報告する。ここで K_max は実行可能な最大パス数（K_max ≫ K）であり、分母は計算可能な近似上界を提供する。K を増加させたときの mass(K) = Σ_{p∈P_K} P₀(p) の増分が十分小さい（Δmass < 0.01）ことを収束条件とする。被覆率が閾値（推奨: 0.90）を下回る場合は top-K を増加させるか maxDepth を拡大する。

> **P0 Fix 4（SSOT 実装制約）:** 再現性を確保するため、パス抽出の実装パラメータ（maxDepth, topK 等）は SSOT に定義し、各実行の run manifest に記録する。本稿の実験結果（§X の E5）は当該 manifest に記載された値に対応する。値の変更時は mass_coverage の再監査が必須である。実装パラメータの具体値は本文中に固定せず、実験セクション（§X-D）の run manifest 参照とする。これにより、環境変化・データ更新時に本文の数式定義を変更する必要がなく、「飛躍ゼロ原則」が維持される。

パス集合の size は exponential（|T| に指数依存）のため、depth-limited search や beam search で上位パスのみ抽出。

### B. 管理策による遮断 (PREVENT lifecycle のみ)

遮断効果は成功確率側の操作。管理策の PREVENT lifecycle（hardening/protection）の効果のみを入力する。DETECT/RESPOND は遮断確率に寄与しない（検知・応答は攻撃成功確率を直接下げないため）。

管理策集合 S のうち PREVENT lifecycle に属するサブセットを S_prev ⊆ S とする。technique t に対する集合合成遮断率:

```
eff^prev_S(t) = 1 - Π_{c ∈ S_prev} (1 - eff(c,t|Σ))    … (23a)
```

パス p の残余通過率（全 technique を突破する確率）:

```
pass_residual(p|S) = Π_{t ∈ p} (1 - eff^prev_S(t))    … (23b)
```

```
P_S(p) = P₀(p) · pass_residual(p|S)    … (23)
```

### C. 侵害確率と noisy-OR

K 本の critical kill paths に対し、侵害発生確率：

```
Pr_S(comp) ≈ 1 - Π_{p ∈ P_K} (1 - P_S(p))    … (24)
```

noisy-OR はパス間の独立性を仮定。パス共有時には上界・下界を併記：

```
Pr_S(comp)^lower = max_p P_S(p)           … (25)
Pr_S(comp)^upper ≤ Σ_p P_S(p)            … (26)
```

> **実験結果（E5_final）:** Pr(comp) = 0.0328 (θ* 適用時)。

### D. PREVENT における写像ゲート

g(c,t) と CoverageMode は Tiering の eff と PREVENT の eff_prev に同一仕様で適用（飛躍ゼロ原則）。

---

## VIII. event-scope weight ledger

### A. prior と evidence の分離

w(t) は technique の平常時重要度の事前確率。w_e(t) は特定イベントにより生じるスコープ重み（evidence weight）：

```
w_e(t) := P(e|t) / P(e)    … (27)
```

### B. log-ledger 正規形

複数イベントの合成や逐次更新を安全に行うため、log 領域の加法合成：

```
log w_total(t) = log w_prior(t) + log w_event(t) + log w_dyn(t)    … (28)
```

log 領域の加法合成により、順序独立性、二重適用防止、unshift 可能性を確保。

### C. ledger 設計と SSOT

w_e(t) は eff(c,t) を破壊的に更新する係数ではなく、risk/atom の"測定単位"の変更として適用。Tiering は ledger から計算済みの risk(t) = w(t) · w_atom(t) · w_e(t) のみを入力。meta channel は禁止。

### D. 更新則

```
log w_e(t) ← log w_e(t) + Σ_{e ∈ E, t ∈ T_e} α_e(t)    … (29)
```

α_e(t) ∈ R（正負可）。例：α_e(t) = +log 1.5 なら「このイベント下で w_e を 1.5倍」。

---

## IX. 運用チューニングと AutoTune

### A. 教師ありパラメータ探索

専門家が管理策 c に Tier ラベル y_c ∈ {1,2,3} を付与したとする。損失関数：

```
L(θ) = Σ_c ℓ(y_c, ŷ_c(θ)) + λ Ω(θ)    … (30)
```

パラメータ θ は SSOT の重み：w_m, w_conf, τ_r, γ, β 等。

**パラメータの3層分類（rev13）:**

| 層 | パラメータ | 探索方法 | 備考 |
|----|-----------|---------|------|
| **層1: 教師あり探索 θ** | w_m(UP/DOWN/GLOB), γ, β, τ_r, w_λ | Grid → Bayesian opt | teacher_f1 最大化 |
| **層2: 実験最適化** | TC mode, CoverageMode, ρ, ω_comp, ω_unk, n_min, p, u_f, ESS_min, W_max, w_conf | Ablation / 感度分析 | Phase 1, 3 で確定 |
| **層3: SSOT 固定** | w_conf (σ=0.011 ≤ 0.02), Phase 3 不感パラメータ | 微調整不要 | SSOT default で十分 |

> **実験結果:** Phase 3 の補完メタパラメータ（ω_comp, ω_unk, n_min, u_f）は STRICT mode 選定により実質的影響ゼロ。w_conf は摂動 σ = 0.011 ≤ 閾値 0.02 のため SSOT 固定で十分。

### B. AutoTune: 安定性と情報退化

パラメータ探索により、evidence weight w_e(t) に対する effective sample size (ESS) が縮小する可能性：

```
ESS ≈ 1 / Σ_t ŵ_t²    … (31)
```

ESS が閾値 ESS_min を下回ると、temperature decay や w_e スカラー regularization を自動発動。

> **実験結果（EX13）:** 全 20 グリッド点で σ = 0.000（完全安定）。deterministic engine のため ESS_min, W_max は w_e(t) ≠ 1 のシナリオでのみ意味を持つ。ESS_min = 63 (|T|×0.25), W_max = 3 を選択。

> **実験結果（EX14: Bayesian optimization）:** 50 trials で θ*_EX14 = {UP=0.95, DOWN=0.60, GLOB=0.45, γ=0.05, τ_r=0.30, ρ=0.10}。best objective = 0.3827 (F1=0.316 + 0.1×τ_b)。全 146 シナリオ validation: teacher_f1 = 0.281 ± 0.048。ただし ρ(GOV) は EX3 の結果（ρ=0.20 で teacher_f1 最大）を採用し、D.1 最終パラメータでは ρ=0.20 とする（EX14 の探索空間では ρ が複合目的関数上 0.10 で局所最適となったが、EX3 の単変量解析を優先）。

### C. 依存関係の扱い

policy 管理策（例：AC-1）は technique を直接抑止しないため、常時実装扱い or feasibility 除外で処理。GOV 擬似 atom（§XI-C）がより原理的な代替を提供。

### D. Tier3 理由 taxonomy

Tier3 に分類された管理策に対し、理由コードを付与: ACCEPT, SCOPE, PREREQ, COST, FRICTION, DUPLICATE, SHARED, LEGACY, EVIDENCE。

### E. Tier2 再順序付けスコアの定義 (rev13)

#### 軸 (1): ΔR_add(c|S₁)

Tier1 集合 S₁ 固定での c の**追加** marginal gain：

```
ΔR_add(c|S₁) = R(S₁) - R(S₁ ∪ {c})    … (32)  [P0 Fix 1]
```

> **重要:** これは式 (17) の除去効果 ΔR⁻(c; S) = R(S\{c}) - R(S) とは異なる操作である。ΔR_add は c ∉ S₁ に対する追加による改善量、ΔR⁻ は c ∈ S に対する除去による悪化量を測定する。

#### 軸 (2): PreventSupport(c|S₁)

KillWeb パス上の technique 重要度との alignment。

```
imp(t) = Σ_{p ∈ P_K : t ∈ p} P₀(p)    … (33)
```

```
factor_{S₁}(t) = Π_{c ∈ S₁} (1 - eff(c,t|Σ))    … (34)
```

```
PreventSupport(c) = Σ_t imp(t) · factor_{S₁}(t) · eff_prev(c,t|Σ)    … (35)
```

ここで eff_prev(c,t|Σ) は個別管理策 c の PREVENT lifecycle 効果（§VII-B の eff^prev_S(t) は集合合成であり別記号）。

#### 軸 (3): RelatedSupport(c, S₁)

Tier1 管理策の前提条件満足度。

```
RelatedSupport(c, S₁) = |{(c',c) : c' ∈ S₁, (c',c) is prereq edge}| / |S₁|    … (36)
```

> **P0 Fix 5 注記:** Related Controls（NIST SP 800-53 の related-controls メタデータ）は、R(S) の eff(c,t) 計算に伝播しない。RelatedSupport は Tier2/Tier3 の re-ranking 軸としてのみ機能し、Tier1 の目的関数には混入しない。将来的に NIST の related-controls グラフを取り込む場合も、エッジ伝播（transitive closure）ではなく直接隣接数/充足率として使用する。理由は §XI-F に記載。

#### 軸 (4): RaritySupport(c)

```
RaritySupport(c) = Σ_{t ∈ rare} eff(c,t|Σ)    … (37)
```

rare = bottom p% of techniques by mapping degree。

> **実験結果（EX11）:** p = 5% が最適。感度は低い。

### F. Tier3 クラスタ属性と納品スキーマ (rev13)

Tier3 output は理由コードに加え、cluster_label, dominant_techniques, sysOK_feasibility, overlay_gap, rescue_gap を必須とする。決定性を保つため、機械学習クラスタリングは避け、明示的な層/ライフサイクル/ファミリ セル分けのみ採用。

---

## X. 評価と再現性

### A. データセット と 再現性制約

入力: MITRE ATT&CK Enterprise STIX JSON（最新版）、NIST SP 800-53 Rev.5 control catalog。

シナリオ抽出：STIX intrusion-set → attack-pattern → Technique ID。N_total = 146 scenarios（サイズフィルタ後、technique ≥ 5）。データ規模: 255 techniques, 1007 controls, 99 教師ラベル (AE99R07_ACN_20260130_v1_0)。

**Rev14 データ拡張:** defense_data v11.2.1 として 668 件の phase4 マッピングを追加（4 phase にわたる体系的補完）。追加マッピングの内訳: 57% が非 Teacher 管理策（PE/AT/PS/MP/PM ファミリ中心）を対象。各マッピングに standalone_only: true フラグを付与し、全量シナリオモード（include_standalone_only=False）では除外される。SA シナリオモードでは 48 技法（ネットワーク依存）を除外し、207 技法で独立評価。

**ACN 専門家レビュー:** AE99R07 v2.0（2026-03-03）として 56 件のオーバーライドを取得。21 件が T1→T2 降格、35 件が T2/T3→T1 昇格。

再現性保証: input sources の SHA256 チェックサム記録、git commit hash、pip freeze、main output の SHA256、全中間 log の archive。

### B. 実験プロトコル E0–E5 (normative)

**Table: Normative Experiment Protocols**

| ID | 名称 | 目的 |
|----|------|------|
| E0 | Sanity CI | 決定性、単調性、schema 検証（毎リリース）|
| E1 | Main | 全146 scenario, 全メトリクス |
| E2 | Multi-obj | Pareto frontier, parameter sweep |
| E3 | Tier1 sweep | greedy 全順序, top-k 切り, β 感度 |
| E4 | Baseline | 同一データで P1 vs v2 vs B1 比較 |
| E5 | PREVENT | KillWeb path, rescue rate, g mode 比較 |

### C. 主要メトリクス (normative)

**Table: Normative Metrics**

| 分類 | メトリクス |
|------|-----------|
| Risk | rratio_ref0, rratio_b1, R_target |
| Fit | teacher_f1, low_f1, overlay_fit |
| Stability | minJ_tau_eta, minJ_wm_wconf, minJ_ok_rate |
| Explain | deltaR_top, kendall_tau, inversion_count |
| Coverage | rescue_rate, explicit_share, complemented_share |
| Structure | defense_in_depth, cross_family, diversity_index |
| Knee | knee_curvature, knee_marginal, plateau_start |
| Tier2 (rev13) | prevent_support, related_support, rarity_support |

### D. 実験結果（rev13 確定版）

#### D.1 最終最適パラメータ θ*

| パラメータ | 値 | Phase | 実験 |
|-----------|-----|-------|------|
| TC mode | **TC2** (GOV 擬似 atom) | 1 | EX1 |
| CoverageMode | **STRICT** | 1 | EX2 |
| ρ (GOV) | **0.20** | 1 | EX3 |
| w_m(UPSTREAM) | **0.95** | 4 | EX14 |
| w_m(DOWNSTREAM) | **0.60** | 4 | EX14 |
| w_m(GLOBAL/ADJACENT) | **0.45** | 4 | EX14 |
| γ (uniq bonus) | **0.05** | 4 | EX14 |
| β (plateau) | **0.002** | 2 | EX5 |
| η (全体スケーリング) | **0.30** | 4 | EX14 |
| α_effect (raw effect 感度) | **1.0** | 4 | EX15 |
| τ_r (risk budget) | **0.30** | 4 | EX14 |
| k_B (Tier1-B size) | **50** | 4 | EX15 |
| ε (Tier2 ΔR threshold) | **0.05** | 4 | EX15 |
| Ψ% (Tier2 Ψ percentile) | **15** | 4 | EX15 |
| w_λ | PHYSICAL=3.0, EXTERNAL=2.25, ... | 2 | EX7 |
| w_conf | **SSOT固定で十分** (σ=0.011) | 2 | EX8 |
| ω_comp | 0.50 | 3 | EX9 |
| ω_unk | 0.30 | 3 | EX9 |
| n_min | 2 (感度なし) | 3 | EX10 |
| p (rarity) | 5% | 3 | EX11 |
| u_f | ∞ (制約不要) | 3 | EX12 |
| ESS_min | 63 (|T|×0.25) | 4 | EX13 |
| W_max | 3 | 4 | EX13 |

#### D.2 θ* vs rev12 baseline（全146シナリオ、Tier1-A 単体）

| メトリクス | θ* (rev13) | B1 (rev12) | Δ | t-stat | p |
|-----------|-----------|-----------|-----|--------|---|
| teacher_f1 | **0.281 ± 0.048** | 0.169 ± 0.046 | **+0.111** | 29.88 | < 0.001 |
| kendall_tau | **0.616 ± 0.267** | — | — | — | — |
| cross_family | **0.829** | — | — | — | — |
| defense_in_depth | 0.038 | — | — | — | — |
| rratio_ref0 | **0.294** | 0.399 | **-0.105** | — | — |
| |S₁| mean | 32.5 ± 48.2 | 39.0 | -6.5 | — | — |

**teacher_f1 が +65.8% 改善**（0.169 → 0.281）。paired t-test t=29.88, p≈0 で高度有意。リスク削減率も 0.399 → 0.294 に改善（より少ないコストでより多くリスクを削減）。

#### D.2' Tier1-A ∪ B 統合と Tier2 の全体性能（rev13 新設）

Tier1-A/B 統合パラメータ: τ_r=0.30, k_B=50, α_effect=1.0, ε=0.05, Ψ%=15。

| 指標 | 値 |
|------|-----|
| |S₁| (Tier1-A ∪ B) | **77** (A=57, B_only=20) |
| |S₂| (Tier2) | **166** (ΔR=95, Ψ=71) |
| |S₃| (Tier3) | 764 |
| Teacher TP1 (S₁ ∩ Teacher) | **38** / 99 |
| Teacher TP12 (S₁∪S₂ ∩ Teacher) | **62** / 99 |
| Teacher FN12 (Teacher \ S₁∪S₂) | 37 |
| Tier1 P / R / F1 | 0.494 / 0.384 / **0.432** |
| R(S₁)/R(∅) | 0.277 |
| R(S₁∪S₂)/R(∅) | **0.234** |
| Jaccard(S₁∪S₂, NIST Moderate) | **0.322** |
| NIST Moderate ∩ S₁∪S₂ | 129 / 243 |
| HIGH baseline 含有率 | 61.7% (150/243) |

**rev12 → rev13 の全体改善:** Tier1 F1 が 0.169 → 0.432（**+155%**）。Tier1 サイズを 39 → 77 に拡大しつつ精度を 0.494 に改善（B 軸の governance 管理策捕捉による）。Tier2 追加で 62/99 教師管理策をカバー。

> **F1 メトリクス定義（D.2 補足）:**
> 本稿では教師ラベル（99 管理策、バイナリ Tier1/not）に対する 2 種類の F1 を使用:
> - **F1_T1** = 2·P₁·R₁/(P₁+R₁)、ただし P₁=TP1/|S₁|, R₁=TP1/99。Tier1 のみの精度・再現率。
> - **F1_T12** = 2·P₁₂·R₁₂/(P₁₂+R₁₂)、ただし P₁₂=TP12/|S₁∪S₂|, R₁₂=TP12/99。T1+T2 の教師ラベル捕捉率。
> 上記の teacher_f1（EX14 等）は F1_T1 に相当。全量モード F1=0.432 も F1_T1 である。

#### D.3 3者比較（SSOT default ベース）

| 構成 | teacher_f1 | 備考 |
|------|-----------|------|
| P1 (rev13 SSOT default) | 0.237 | TC2 + HYBRID + SSOT default weights |
| B1 (rev12) | 0.091 | TC0 + η=const |
| B0 (v2 score) | 0.080 | 旧スコアリング |

P1 vs B1: t=45.03, p≈0。P1 vs B0: t=55.16, p≈0。SSOT default ですら rev12 の 2.6 倍の F1。θ* では 3.1 倍。

#### D.7 FN12 = 37 の構造的分析（rev13 新設）

教師ラベル 99 管理策のうち 37 が S₁∪S₂ に含まれない。27/37 は NIST HIGH baseline 内、10 は NIST baseline 外。全 37 管理策の共通特徴: ΔR ≈ 0.000（ATT&CK テクニックへの写像がない/極少）かつ Ψ < 0.04（構造的重要度も低い）。

主要カテゴリ:

- **IR 系（incident response）:** ir-5,6,7,8,9,9.4 — 6 管理策。governance.process 層で技術マッピングが存在しない。インシデント対応計画・報告の管理義務。
- **PL 系（planning）:** pl-2,4,7,8.1,9,10,11 — 7 管理策。同じくプロセス・ポリシー系で ATT&CK と非連携。
- **PE 系（physical）:** pe-16,18,22 — 3 管理策。物理セキュリティで MITRE ATT&CK のデジタル技術と直接関連しない。
- **CA 系（assessment）:** ca-5,6,7.4,7.5 — 4 管理策。セキュリティ評価・認定の管理プロセス。
- **PS 系（personnel）:** ps-4,5 — 人事管理。

これらは ATT&CK framework のスコープ外（物理・プロセス・人事）に起因する構造的限界であり、TCMG の threat-informed approach の正当な境界を示す。将来的には NIST CSF や ISO 27001 との cross-mapping 拡張で一部捕捉可能だが、ATT&CK 純粋の技術モデルでは原理的にカバーできない領域である。

#### D.4 主要発見

1. **TC2 (GOV 擬似 atom) が決定的に重要。** TC0/TC1 → TC2 で F1 が 40% 改善。policy 管理策のコスト表現が Tier 分類精度の最大のレバー。

2. **LAYER 補完は現データでは不要。** 全写像が明示的に存在し、gap_count=0。STRICT = HYBRID。将来データでは変わる可能性あり。

3. **γ（uniq bonus）は不要。** γ=0 が grid 単独最適。technique uniqueness は現データの教師ラベルとの一致に寄与しない。ただし Bayesian optimization の joint 最適化では γ=0.05 が選択された。

4. **パラメータ間の相互作用が大きい。** EX4 (w_m 単独) と EX14 (joint) で UP の最適値が 0.70 → 0.95 に反転。sequential grid → Bayesian opt が必須。

5. **rev13 の SSOT default ですら rev12 の 2.6 倍の F1。** 構造改善（TC2, gate 関数）の寄与が大きく、パラメータ微調整（θ*）の上乗せは +18% 程度。

#### D.5 teacher_f1 の絶対値について

F1=0.281 は決して高くないが、以下の理由で妥当: 教師ラベルは 99 controls のバイナリ（Tier1 or not）であり 1007 controls から 99 を当てる問題であること、シナリオごとに technique 集合が異なるため最適 Tier1 も変動すること、教師ラベルは単一プロファイル（AE99R07）に特化し 146 の多様なシナリオに汎化する難しさがあること。

#### D.6 defense_in_depth の低さ

DiD=0.038 は全体的に低い。NIST SP 800-53 の control-layer mapping が多様性スコアに十分反映されていない可能性。w_λ の最適化（EX7）でも改善限定的。DiD 改善には effect model ではなく objective function への組み込みが必要（Pareto front: E2 実験の scope）。

### E. スタンドアロン（SA）シナリオモード（rev14 新設）

#### E.1 SA シナリオの定義と動機

全量シナリオ（146 intrusion-set, 255 techniques）はネットワーク接続を前提とする。一方、防衛省・重要インフラ等のスタンドアロン環境では、ネットワーク依存技法（lateral movement, C2, exfiltration over network 等）が原理的に適用不可能である。SA モードはこれらを除外し、USB/媒体経由侵入・内部者脅威・保守経路悪用等に特化した Tier 導出を提供する。

**除外基準:** MITRE ATT&CK の Tactic 分類に基づき、ネットワーク接続を前提とする 48 技法を除外。残り 207 技法で SA 専用シナリオを構成。除外対象は主に Lateral Movement（TA0008）全般、Command and Control（TA0011）の大半、Exfiltration Over C2/Alternative Protocol（T1041, T1048 系）、Remote Services 系サブテクニック等。完全なリストは defense_data v11.2.1 の `sa_excluded_techniques` フィールド（SHA-256: 実装時に算出）で再現可能。

**standalone_only フラグ:** defense_data v11.2.1 に追加した 668 件の phase4 マッピングに standalone_only: true を付与。build_control_effects_for_scenario() に include_standalone_only パラメータを追加し、全量モード（False）では除外、SA モード（True, default）では包含。

#### E.2 全量モードへの影響と回復

668 件追加の内訳: 57% が非 Teacher 管理策（PE/AT/PS/MP/PM）を対象。無フィルタで全量シナリオを実行すると、非 Teacher 管理策が greedy 順序で Teacher 管理策を押し下げ、Kendall τ_b が 0.5784 → 0.5318 に劣化（Δ=-0.047）。特に中規模シナリオ（11–30 技法, Δτ_b=-0.089）で顕著。

standalone_only フィルタ適用後: τ_b=0.5731（Δ=-0.005）、cross-family CF=0.7459（原値 0.7457）に回復。F1=0.2369（θ* の F1=0.281 より低いのは GOV ρ の差異による）。

#### E.3 SA Tier 導出結果

SA モデル単独での Tier 導出（θ* パラメータ使用）:

| 指標 | 値 |
|------|-----|
| T1（モデル） | 67（T1a=44, T1b=23） |
| T2（モデル） | 185（DR=130, Ψ=55） |
| T3 | 755 |
| Teacher TP1 | 40 / 99 |
| Teacher TP12 | 78 / 99 |
| Teacher FN12 | 21 |
| F1_T1 | **0.4819**（P=40/67, R=40/99） |
| F1_T12 | **0.4444**（P=78/252, R=78/99） |
| R(S₁)/R(∅) | 0.2285 |

F1_T1=0.4819 は全量モード（F1_T1=0.432）を上回る。SA 環境に限定することで、ノイズとなるネットワーク系管理策が排除され、Teacher ラベルとの一致が向上。FN12=21（全量モードの FN12=37 から改善）は ATT&CK スコープ外管理策（物理・プロセス系）の残余。F1_T1 は Tier1 のみの精度・再現率、F1_T12 は T1∪T2 による教師ラベル捕捉の精度・再現率を示す（定義は §X-D.2 参照）。

### F. ACN 専門家レビュー統合（rev14 新設）

#### F.1 レビューデータと差分分析

ACN v2.0（2026-03-03）として 56 件のオーバーライドを取得。SA 調整後 Tier（モデル導出 + ロックイン昇格 + 不適切降格）との差分を混同行列で分析:

| | SA=T1 | SA=T2 | SA=T3 | 計 |
|------|-------|-------|-------|-----|
| ACN=T1 | **50** | 27 | 14 | 91 |
| ACN=T2 | 21 | **99** | 49 | 169 |
| ACN=T3 | 9 | 53 | **685** | 747 |
| 計 | 80 | 179 | 748 | 1007 |

一致率 82.8%（834/1007、対角和 50+99+685）。不一致 173 件を 4 パターンに分類:

**Pattern 1（41 件）:** ACN=T1, SA≠T1。ACN が T1 とした管理策をモデルが捕捉できていない。内訳: RMF/governance 系（13 件、「RMF にて実施」）、人的管理策（7 件、AT/PS/PL）、運用基本（21 件）。ネットワーク依存 3 件（SC-7(4), SC-7(9), SC-7(10)）は SA で不適切と判定し除外。SI-4(14)（無線侵入検知）は T2 維持。残り 37 件は ACN T1 を受容。

**Pattern 2（30 件）:** SA=T1, ACN≠T1。主にロックイン管理策（20 件中 13 件が該当）とモデル駆動の昇格。SA 固有の判断として T1 を維持。

**Pattern 3（53 件）:** SA=T2, ACN=T3。モデルが T2 としたが ACN が T3（不要）と判断。ACN T3 を受容し T3 に降格。

**Pattern 4（49 件）:** ACN=T2, SA=T3。ACN が T2（実施推奨）としたが SA モデルは T3（不要）と判定。モデルの greedy 選択で優先度が低かった管理策群であり、ACN T2 判定の妥当性を個別検討の上、現時点では SA=T3 を維持（ACN T2 の包括的受容は将来課題）。

> **選択的受容の決定規則（疑似コード）:**
> ```
> for each control c with ACN_tier ≠ SA_adjusted_tier:
>   if is_network_dependent(c):        → EXCLUDE (SA 不適格)
>   elif ACN=T1 and SA≠T1:             → ACCEPT ACN T1 (Pattern 1)
>     except: wireless-only (si-4.14)  → KEEP SA=T2
>   elif SA=T1 and ACN≠T1:             → KEEP SA T1 (Pattern 2, ロックイン優先)
>   elif SA=T2 and ACN=T3:             → ACCEPT ACN T3, DEMOTE to T3 (Pattern 3)
>   elif ACN=T2 and SA=T3:             → KEEP SA=T3 (Pattern 4, 将来課題)
> ```
> ネットワーク依存判定: SC-7(4), SC-7(9), SC-7(10) は SA 環境に不適格として ACN T1 を棄却。

#### F.2 SA 最終 Tier

全オーバーライド適用後:

| Tier | SA 調整後 | SA 最終 | Δ |
|------|----------|---------|---|
| T1 | 80 | **117** | +37 |
| T2 | 179 | **100** | -79 |
| T3 | 748 | **790** | +42 |

> † モデルスコープ |C|=1007（ATT&CK マッピングを持つ管理策）。NIST SP 800-53 全 1189 管理策のうち残り 182 件（マッピングなし）は自動的に T3 に分類されるため、納品物上の T3 合計は 790+182=972 となる。

#### F.3 ACN レビューに対する疑義

ACN レビュー内容の精査により 5 点の疑義を同定:

(1) **RMF=T1 の均一性（13 件）:** CA/PL/RA 系が「RMF にて実施」の同一フレーズで一括 T1 昇格。個別管理策特性の考慮が不十分。

(2) **T3→T1 の 2 段階昇格（RMF 外 7 件）:** EY T3 判定の根拠との整合未確認。at-2（リテラシー教育）、pl-4（行動規則）等は運用・人的管理策。

(3) **条件付き判断（11 件）:** 「システムによっては」等の留保付き降格。閾値未明示。

(4) **sa-4 の SA 矛盾:** ACN が「スタンドアロンでは調達困難」と記述して T2 としたが、SA 最終 Tier は T1（モデル駆動）。

(5) **自動化=T2（3 件）:** 一貫した論理だが重要度は低い。

### G. ロックイン管理策と 2 軸リスクアセスメント（rev14 新設）

#### G.1 ロックイン管理策の定義

SA 環境の隔離境界を定義・維持する 20 件の管理策を「ロックイン管理策」と定義。2 カテゴリ: 設計・設定（初期構築時、10 件）と保持（運用中の維持、10 件）。代表例: CM-2（ベースライン構成）、AC-18（無線禁止）、SC-7(5)（原則拒否）、MA-3(2)（記憶媒体検査）。

#### G.2 オーバースペック分析

20 件中 14 件が高懸念（スコア 4+）。評価基準: EY Tier・ACN 確定 Tier・全量モデル Tier・SA モデル Tier・Teacher ラベルの 5 ソースとの乖離度。問題なし 4 件（CM-2, CM-3, CM-6, CM-7）は全ソース T1 一致。

#### G.3 モデルベース リスクアセスメント

14 件（ac-20 を除く 13 件を SA T1 から除外した場合）:

| 指標 | 値 |
|------|-----|
| T1 カバレッジ減少 | **-9.7%**（540.7 → 488.5）† |
| 全喪失技法数 | **0** |
| 影響技法数 | 124 / 207 |
| 平均カバレッジ低下 | 10.7% |
| 最大カバレッジ低下 | 22.3% |
| >10% 低下技法数 | 86 |

† カバレッジ値の単位: Σ_{t ∈ T_SA} eff_total(t|S₁)、すなわち SA スコープ 207 技法に対する T1 管理策集合の効果合計。無次元スカラー（各 technique の eff は [0,1] にクランプ済み、理論上限 = |T_SA| = 207）。

HC 管理策の効果パーセンタイルは 28.9%（ma-3）〜 86.6%（cm-5.6）と幅広い。ただし独占的カバレッジ（他 T1 管理策が皆無の技法）は 0 件。

#### G.4 ヒューリスティック リスクアセスメント（SA 隔離特化 5 軸）

初版ヒューリスティック（7 脅威ベクトルマッピング）は全 14 件が全ベクトルにマッピングされ識別力ゼロ（冗長性平均 100+ の他 T1 管理策）。改訂版として SA 隔離特化 5 軸を導入:

- **軸 1: 隔離境界直接性** — 管理策名称・採用理由中の隔離キーワード加重合計
- **軸 2: 代替不可能性** — 同一管理策群内の他 T1 管理策有無
- **軸 3: 運用フェーズ** — 設計時のみ（2pt）vs 運用中継続（3pt）
- **軸 4: 違反時即時性** — 隔離崩壊が即座か段階的か
- **軸 5: DIRECT マッピング数** — 間接（UPSTREAM 等）を除いた直接防御技法数

結果:

| リスク | 件数 | 管理策 |
|--------|------|--------|
| **高** | 6 | ac-18, ac-18.3, ac-19, ac-20, ac-20.1, sc-7.7 |
| **中** | 3 | sc-7.5, si-2.2, sc-28.1 |
| **低** | 5 | cm-5.6, ma-2, ma-3, ma-3.2, ma-5 |

#### G.5 総合判定

モデルとヒューリスティックの掛け合わせ:

- **T1 維持推奨（6 件）:** ac-18, ac-18.3, ac-19, ac-20, ac-20.1, sc-7.7 — 隔離境界の直接制御。除外すると SA の定義自体が揺らぐ。
- **T2 降格可・実装推奨（3 件）:** sc-7.5, si-2.2, sc-28.1 — 同族 T1 がカバー or 隔離との関連が間接的。
- **T2 降格推奨（5 件）:** cm-5.6, ma-2, ma-3, ma-3.2, ma-5 — 両軸ともリスク低。保守系 4 件は DIRECT マッピング 0 件。

---

## XI. 議論と限界

### A. Risk dilution と TechCell 射影

アトム空間 A = T × Λ × K × D で各要素に独立した risk を付帯し、正規化の下で control coverage を評価すると、各管理策の ΔR が約 1/(|Λ|·|K|·|D|) に縮む。対応: TC1（期待値射影）は layer 別重みを保存しリスク歪みを最小化、TC0 は互換性、TC2 は governance overhead 補正、E2 で多目的定式化も提供。

### B. 依存関係と劣モジュラ性

rev12 の理論監査で単調性・劣モジュラ性は確認済み（Table V: greedy/optimal ≥ 0.99）。しかし集合依存を入れると保証が崩れる。対応: 可行性制約の分離、安定性ゲート、教師あり校正、E0/E3 で毎リリース監査。

### C. GOV 擬似 atom: モード分離 (rev13)

ガバナンス系管理策を technique 抑止モデルに無理に押し込まず、TC2 として追加 atom で扱う：

```
R(S) = R_T(S) + Σ_f w_gov · residual_S(GOV:f)    … (38)
w_gov = ρ · R_T(∅) / |F|                           … (39)
```

**GOV residual の定義（binary モデル）:**

```
residual_S(GOV:f) = { 0  if xx-1_f ∈ S   (family f の policy 管理策が選択済み)
                    { 1  otherwise        (未選択)
                    … (39a)
```

各 GOV:f atom は対応する family f の policy 管理策（xx-1）のみがカバーし、eff(xx-1, GOV:f) = 1.0 で固定。他の管理策は GOV atom に対して効果を持たない。すなわち GOV residual は **binary indicator**（0 or 1）であり、continuous な飽和モデルではない。この設計は以下の理由による：

(i) policy 管理策（例：AC-1）は「方針・手続きの存在」を保証する governance overhead であり、technique 抑止の効果量とは質的に異なる。binary が semantics に最も忠実。

(ii) binary であるため eff の集合依存が生じず、R(S) の劣モジュラ性が保存される。

**ρ の解釈:** ρ は organizational risk appetite parameter であり、technique-derived risk R_T(∅) に対する governance overhead の**相対的重要度**を指定する。w_gov = ρ · R_T(∅) / |F| により、GOV atom 全体の合計重み Σ_f w_gov = ρ · R_T(∅) となり、ρ = 0.20 は「governance risk が technique risk の 20% に相当する」という組織判断を表現する。ρ が大きいほど greedy は xx-1 policy 管理策を先に選択し、技術的管理策への配分が後回しになる。

> **実験結果（EX3）:** ρ が大きいほど teacher_f1 が単調増加（0.245@ρ=0.01 → 0.309@ρ=0.20）。policy 管理策のコスト（GOV atom weight）を大きくすることで、greedy が最初に xx-1 を選択 → policy 管理策が Tier1 に入り → 教師ラベルとの一致度向上。ρ=0.20 では GOV 全体が R_T(∅) の 20% を占め、約 20 family の xx-1 が greedy の最初の 20 ステップで選択される。

**モード分離規則:** multi-objective（E2 Pareto）: TC2=OFF（cross_family を直接目的関数に）。single-objective（greedy）: TC2=ON（cross_family は評価指標のみ）。

### D. noisy-OR 近似誤差

PREVENT の noisy-OR はパス共有時に過大評価しやすい。rev13 では noisy-OR 推定値と上界・下界を併記。

### E. 写像タイプの粒度

現在 SSOT で使用：DIRECT, UPSTREAM, DOWNSTREAM（+ NONE）。GLOBAL, ADJACENT はデータが不足。導入には D3FEND 等の根拠付き mapping が必要。

### F. Related Controls と E_CC の扱い (rev13)

NIST SP 800-53 は Related Controls（例：AC-6 ↔ AC-2, AC-3, MP-4, SC-4）を定義。これは E_CC エッジとして TCMG に存在。

**現行設計:** Related Controls は Score_v2 の GraphStrength（式 6）と Tier2 の RelatedSupport（§IX-E 軸(3)）にのみ使用。**R(S) の eff(c,t) 計算には伝播しない。**

**eff に伝播しない理由:**

(i) eff が S 依存になり、劣モジュラ性の保証が崩れる。greedy 監査（R_greedy/R_opt ≈ 0.9994）との整合が取れない。

(ii) noisy-OR の飽和モデルが同一 technique への複数管理策 synergy を暗黙的にカバーしている。例：AC-6 と AC-3 が T1078 に両方 DIRECT で効くなら、residual = (1-eff₁)(1-eff₂) で自動反映。

(iii) Related Controls の semantics が曖昧（strict prerequisite と loose association が混在）。

> **P0 Fix 5 明示:** Related Controls を R(S) に伝播させると、c₁ ∈ S が c₂ の eff を boost する形の集合依存が生じ、F(S) の劣モジュラ性が壊れる。このため Related Controls は Tier2/Tier3 の re-ranking（RelatedSupport 軸）にのみ限定する。「真に必要な依存」はファミリ前提条件（xx-1 → xx-*）で扱い、横断的支援は Tier2 の RelatedSupport で並べ替えに反映する。

### G. upstream_only_boost の廃止と TC2 への移行 (rev13)

rev12 実装の upstream_only_boost（×1.5 乗数）を deprecated。TC2 が同一の役割を理論的に果たす。移行メリット: 乗数 1.5 より透明性が高い、モード分離で二重取り防止、automated parameter tuning との整合性向上。

### H. SA モードの構造的限界（rev14 新設）

SA シナリオモードには以下の固有限界が存在する:

(1) **technique 除外基準の主観性:** 48 技法の除外はネットワーク依存 Tactic に基づくが、Air-gapped 環境でも一部の lateral movement（USB 経由等）は成立しうる。除外リストの妥当性は環境固有であり、universally applicable ではない。

(2) **ロックイン管理策と脅威ベース Tier の混合:** ロックイン管理策は「SA 環境を定義する」機能的必要性に基づく T1 昇格であり、脅威ベースの ΔR 最大化とは異なる軸の判断。現行設計では両者が同一の Tier1 に混在し、Tier1 の解釈が曖昧になる。Option C（Tier1-Lock 別カテゴリ化）で解決可能だが、Tier 構造の複雑化とのトレードオフ。

(3) **ACN レビューの RMF 前提:** 13 件の CA/PL/RA 系管理策が「RMF にて実施」の画一的根拠で T1 昇格されている。RMF プロセスを運用していない組織には適用不可。SA 環境での RMF 適用範囲の明確化が必要。

### I. モデルとヒューリスティックの乖離（rev14 新設）

ロックイン管理策のリスクアセスメントにおいて、初版ヒューリスティック（脅威ベクトルマッピング）は全 14 件が同一結果となり識別力ゼロであった。原因は間接マッピング（UPSTREAM/ADJACENT）を通じた広範な技法紐付けにより、管理策間の機能的類似度が検出不能であったこと。

改訂版（SA 隔離特化 5 軸）は DIRECT マッピングのみを使用し、隔離境界への直接関連を評価することで高 6/中 3/低 5 の有意な分離を達成。この経験は、ヒューリスティック分析においてもマッピングタイプのフィルタリングが不可欠であることを示唆する。

---

## XII. 結論

TCMG v2.3 rev14 は脅威と管理策を多重グラフで統合し、TechCell 反実仮想残余リスク、Risk Budget Tiering、KillWeb PREVENT（path 確率）、event-scope weight ledger、運用チューニング（教師あり探索、AutoTune、理由生成）を一本化する統合枠組みを提供。

**Rev13 の主要貢献（継承）:**

1. レコード由来の base 効果モデル（η · base(c,t)^{α_effect}）と明示的ゲート（g, g^Σ）の導入。飛躍ゼロ原則の確立。

2. 期待値射影（TC1）による layer 認識型リスク評価。

3. モード分離された GOV 擬似 atom（TC2）。TC2 選定により teacher_f1 が TC0/TC1 比で +40% 改善。

4. Tier1 を Tier1-A ∪ Tier1-B に拡張。F1 を 0.281 → 0.432（+54%）に向上。

5. Tier2/Tier3 の多軸再定義。NIST Moderate baseline と Jaccard=0.322 の独立的一致。

6. Normative 実験プロトコル E0–E5。

7. 146 シナリオでの F1=0.432（rev12 比 +155%）。

**Rev14 の主要貢献:**

8. **SA シナリオモード:** ネットワーク非依存 207 技法による独立 Tier 導出。SA 専用 F1_T1=0.4819（全量 F1_T1=0.432 を +11.5% 上回る）、F1_T12=0.444。FN12 を 37 → 21 に削減。standalone_only フラグにより全量モードへの影響を分離（τ_b 回復 Δ=-0.005）。

9. **専門家レビュー統合プロセス:** 56 件の ACN オーバーライドとの 4 パターン差分分析（不一致 173 件 = 41+30+53+49）。ネットワーク依存管理策の自動除外判定（sc-7.4/7.9/7.10）を含む選択的受容を定式化。一致率 82.8%。

10. **ロックイン管理策の 2 軸リスクアセスメント:** モデルベース（カバレッジ Δ=-9.7%, 全喪失 0 件）と SA 隔離特化 5 軸ヒューリスティック（高 6/中 3/低 5）の統合評価。隔離境界直接制御 6 件を T1 維持推奨、保守系 5 件を T2 降格推奨として分類。

11. **SA 最終 Tier の確定:** T1=117, T2=100, T3=790（モデルスコープ |C|=1007; 納品物ベースでは +182 unmapped で T3=972）。脅威ベースモデル導出 → ロックイン昇格 → 不適切降格 → ACN レビュー統合の 4 段階チューニングプロセスを確立。

今後の方向：D3FEND との alignment で mapping granularity を高度化、Kubernetes/container security 等 emerging domain の統合、Causal inference 手法での counterfactual estimation の精密化、機械学習 Pareto frontier との統合（E2 multi-obj の発展）、defense_in_depth 改善のための objective function への DiD 組み込み（Pareto front approach）、**Tier1-Lock カテゴリの正式導入**（脅威ベース T1 とロックイン T1 の分離）、**SA シナリオの多環境展開**（OT/ICS, SCADA, air-gapped classified 等への technique 除外リストのパラメタライズ）。

---

## Appendix A. w_e(t) の理論的位置づけ

w_e(t) は「イベント条件による外因」として、複数の学問領域で同等の役割を担う。信頼性工学（Hazard rate の条件変更）、統計物理（測度変更 change-of-measure）、重要度サンプリング（Likelihood ratio reweighting）、交通工学（Demand-capacity gap）。すべて同一の数学的構造：w_e = P(e|t) / P(e)。

## Appendix B. max 射影（リスク回避オプション）

期待値射影の代替として、max 射影は保守的上界を提供：

```
w_atom^max(t) = max_{λ ∈ Λ(t)} w_λ(λ)
```

各 technique に対して最重量 layer の重みを帰属。リスク回避的。欠点: 軽い層でのみ効く管理策が、重い層を含む technique に対して過大な ΔR を計算する歪みがある。TC1（期待値）がデフォルト推奨。

## Appendix C. 補完リンク base 推定

補完リンク（g_LAYER=1, g_STRICT=0）の場合、レコード固有の base がない。推定は2段階：

**段階 1: 層条件付き平均**

```
b̄_{c,λ*} = mean{base(c,t') : (c,t') ∈ E_TC, λ* ∈ L₁(t')}
```

**段階 2: フォールバック**

層別サンプル数 n_{λ*} < n_min（デフォルト 5）なら、全明示 base の全体平均にフォールバック。信頼度も同様に保守的デフォルト ω_unk=0.5。

## Appendix D. 不変条件テスト

回帰テスト（regression suite）で毎リリース実行する不変条件。

| ID | 不変条件説明 |
|----|------------|
| T1 | w_e 変更で Tier 順位が変わる |
| T2 | ledger 冪等性（同一イベント2回 apply ⇒ 不変）|
| T3 | path 反映（w_e ≠ 1 ⇒ P₀(p) shift）|
| T4 | 分離（DR/UP/GOV only boost ⇒ path 遮断指標不変）|
| T5 | 中立性（イベント無効時ベースライン結果と一致）|
| T6 | 0 weight 処理（w_e(t)=0 ⇒ atom risk → 0）|
| T7 | イベント可換性（合成順序入れ替え ⇒ 出力一致）|
| T8 | Tier2 決定性（S₁ 固定時 PreventSupport 再現）|

---

## References

[1] MITRE, "MITRE ATT&CK," https://attack.mitre.org/, 2024.

[2] MITRE, "ATT&CK Navigator," https://mitre-attack.github.io/attack-navigator/, 2024.

[3] MITRE, "D3FEND," https://d3fend.mitre.org/, 2024.

[4] NIST, "SP 800-53 Rev. 5: Security and Privacy Controls for Information Systems and Organizations," 2020.

[5] Center for Threat-Informed Defense, "Mappings Explorer," https://ctid.mitre-engenuity.org/, 2024.

[6] C. Phillips and L. P. Swiler, "A graph-based system for network-vulnerability analysis," Proc. NSPW, pp. 71–79, 1998.

[7] O. Sheyner et al., "Automated generation and analysis of attack graphs," Proc. IEEE S&P, pp. 273–284, 2002.

[8] X. Ou et al., "MulVAL: A logic-based network security analyzer," USENIX Security, 2005.

[9] G. L. Nemhauser et al., "An analysis of approximations for maximizing submodular set functions," Mathematical Programming, vol. 14, no. 1, pp. 265–294, 1978.

[10] A. Krause and D. Golovin, "Submodular function maximization," Tractability: Practical Approaches to Hard Problems, pp. 71–104, 2014.

[11] L. A. Gordon and M. P. Loeb, "The economics of information security investment," ACM Trans. Inf. Syst. Secur., vol. 5, no. 4, pp. 438–457, 2002.

[12] A. Jaquith, Security Metrics: Replacing Fear, Uncertainty, and Doubt, Addison-Wesley, 2007.

[13] M. Pendleton et al., "A survey on systems security metrics," ACM Comput. Surv., vol. 49, no. 4, pp. 62:1–62:35, 2016.

[14] D. R. Cox, "The analysis of binary data," J. R. Stat. Soc. Ser. B, vol. 34, no. 3, pp. 406–424, 1972.

[15] S. Kullback and R. A. Leibler, "On information and sufficiency," Ann. Math. Stat., vol. 22, no. 1, pp. 79–86, 1951.

[16] E. T. Jaynes, "Information theory and statistical mechanics," Phys. Rev., vol. 106, no. 4, pp. 620–630, 1957.

[17] A. M. Ferrenberg and R. H. Swendsen, "Optimized Monte Carlo data analysis," Phys. Rev. Lett., vol. 63, no. 12, pp. 1195–1198, 1988.

[18] V. Elvira et al., "Generalized multiple importance sampling," Signal Process., vol. 131, pp. 67–78, 2017.

[19] A. B. Owen, Monte Carlo Theory, Methods and Examples, 2013.

[20] J. G. Wardrop, "Some theoretical aspects of road traffic research," Proc. Inst. Civ. Eng., vol. 1, no. 3, pp. 325–378, 1952.

[21] NIST, "Cybersecurity Framework, Version 1.1," April 2018.

[22] ISO, "ISO/IEC 27001:2022 Information Security Management Systems," 2022.

[23] CIS, "CIS Controls v8," https://www.cisecurity.org/, 2021.

[24] L. Vega et al., "Empirical study of a graph-based system for intrusion detection and response," Proc. RAID, pp. 192–212, 2009.

[25] R. Lippmann et al., "Validating and extending a language for specifying security policies," Proc. NDSS, 2006.

[26] T. Sommestad et al., "Attributes, actors and layers: Modeling security attributes in enterprise architecture," J. Inf. Syst. E-Bus. Manage., vol. 8, no. 3, pp. 47–62, 2010.

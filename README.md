# Groups (intrusion-set) Tiering Evaluation — Clean / Reproducible Runner

目的: **ATT&CK STIX `enterprise-attack.json`** と **`defense_data_v11.2.1_clean.json`** の *2ファイルだけ* を入力に、**Groups（intrusion-set）由来の実シナリオ**で Tiering 評価を再現可能に実行します。

この実装は評価専用で、既存の巨大コードを持ち込まず **`src/eval/` の最小実装**のみで完結します。

## 使い方

```bash
python scripts/run_eval_groups.py \
  --attack-stix data/raw/mitre/enterprise-attack.json \
  --defense-data data/defense_data_v11.2.1_clean.json \
  --out-dir out/eval_groups_seed42 \
  --n-scenarios 10 \
  --seed 42
```

## 入力

- `--attack-stix` (必須): MITRE ATT&CK STIX bundle（例: `enterprise-attack.json`）
- `--defense-data` (必須): `defense_data_v11.2.1_clean.json`（**パスは必須**。v11.2.0等を暗黙に読まない）

## 抽出仕様（STIX → シナリオ）

- STIX抽出:
  - `intrusion-set` → `relationship (uses)` → `attack-pattern`
  - `attack-pattern.external_references[].external_id` から `Txxxx(.xxx)` を収集
- 落とし穴対策:
  - Group識別子は **STIXの`intrusion-set` id** と **MITRE external_id（`Gxxxx`）** が別物になり得るため、`scenario_manifest.json` に両方を出力
- サブテクニック:
  - `Txxxx.yyy` は評価側（defense_data）が top-level のみのため、評価では `Txxxx` に集約（manifestに raw/top/eval を併記）

## シナリオ選定

- `20 <= |T| <= 120`（top-level, defense_dataに存在する technique の個数）を候補にする
- technique数の分布に対して **分位点バケット**で均等サンプリング（各バケットで seed により1件選択）
- `--n-scenarios` を満たせない場合は **エラー終了**（fallback禁止）

## Tiering（P1 / B1）

- **P1**: greedy（残余リスク低減の最大化）
- **B1**: coverage baseline（カバー数の最大化）
- 停止条件は両者同一: `R(S) <= tau * R0`

### mapping_type の扱い（重要）

- `mapping_type` は **record metadata only**
  - レコードに `mapping_type` がある場合はそれを使用
  - 無い場合は `direct: true/false` を `DIRECT/INDIRECT` に正規化して使用
- **DOWNSTREAM/GLOBAL/ADJACENT 等は推定しない**

## 出力（out-dir 配下）

- `scenario_manifest.json`（STIX由来のシナリオ定義。STIX id と external_id を両方含む）
- `mapping_type_distribution.json`（`DIRECT/INDIRECT` 分布。入力SHA256・seed・主要パラメータを含む）
- `table_scenarios.csv`（各シナリオの |T|, P1/B1 の |Tier1|・到達・minJaccard など）
- `summary.md`（SHA256/seed/主要パラメータ/mapping_type分布/集計結果）
- `figures/`（簡易可視化）
- 監査用: `Sxx_tier1_P1.json`, `Sxx_tier1_B1.json`

## 再現性

出力には必ず以下を含めます（`summary.md` と `mapping_type_distribution.json`）:
- 入力ファイルSHA256
- seed
- 主要パラメータ（`tau/eta/wm/wconf`, サイズ制約など）
- mapping_type 分布

## テスト

```bash
python -m unittest discover -s tests
```

テスト内容:
- STIX抽出（intrusion-set→uses→attack-pattern→Txxxx）
- mapping_type 正規化（metadata only）
- 残余リスク `R(S)` の単調性（Sにcontrolを追加しても増えない）

## バックテスト用データセット（STIG / オーバーレイ / DAO）

```bash
python scripts/fetch_backtest_datasets.py
```

- 配置先: `data/raw/stig/` / `data/raw/overlays/` / `data/raw/dao/`
- STIG ZIP は自動展開して `data/raw/stig/_extracted/` に置きます
- 取得元URL・SHA256・サイズ・取得時刻は `data/raw/_manifest.json` に追記されます
- オーバーレイは現状:
  - `overlays/zero-trust-catalog/...`（ZTAマッピング: YAML/JSON）
  - `overlays/nist-control-overlays/...`（NIST Control Overlay Repository: 主に PDF / XLSX）
- DAO は現状「D3FEND ontology」として取得しています（別のDAOを指す場合はURL/形式を教えてください）

### NCP repository から STIG を自動収集（注意: サイズが大きくなりがち）

NCP repository を走査して **追加の STIG リソース**を自動取得できます（実運用では必ず上限を設定してください）。

```bash
# まずは dry-run（発見→URL/SHA256確認だけ。ダウンロードしない）
python scripts/fetch_backtest_datasets.py --include stig \
  --ncp-auto-stig --dry-run \
  --ncp-max-pages 1 --ncp-max-downloads 10

# 実ダウンロード（baseline は GPO/Intune/SCC 等の補助物を既定でスキップ）
python scripts/fetch_backtest_datasets.py --include stig \
  --ncp-auto-stig \
  --ncp-auto-profile baseline \
  --ncp-max-pages 1 --ncp-max-downloads 10
```

主なオプション:
- `--ncp-auto-stig`: 自動収集を有効化
- `--ncp-auto-profile baseline|all`: `baseline` は補助物を避ける（既定）
- `--ncp-max-pages`, `--ncp-max-downloads`: 走査/処理上限（**強く推奨**）
- `--ncp-auto-strict`: NCPのwarning/例外でスキップせず失敗させる
- `--dry-run`: ダウンロードせずに候補だけ確認

### STIG パーサー（XCCDF / SCAP）

```bash
python scripts/parse_stig_xccdf.py --fail-on-missing-extract
```

- 出力先: `data/normalized/stig/`
- スキーマ: `schemas/stig_xccdf_benchmark_v1.schema.json`
- 出力マニフェスト: `data/normalized/stig/_manifest.json`

### オーバーレイ PDF パーサー（テキスト抽出）

```bash
python scripts/parse_overlay_pdfs.py --fail-on-missing-pdf
```

- 対象: `data/raw/_manifest.json` 内の `overlays/**.pdf`（必要なら `--prefix overlays/nist-control-overlays/` で限定）
- 出力先: `data/normalized/overlays/pdf/`
- スキーマ: `schemas/overlay_pdf_extraction_v1.schema.json`
- 出力マニフェスト: `data/normalized/overlays/pdf/_manifest.json`
- 注意: PDF のテキスト抽出（PyPDF2）は万能ではありません（スキャンPDF等は `text=null` になり得る）

## 目録（DAO / STIG / オーバーレイ）

取得したバックテスト用データセットの一覧（raw/normalized と SHA256/サイズ/取得元など）を `datasets/backtest_catalog.json` に集約します。

```bash
# 生成 + catalog 自体のスキーマ検証
python scripts/build_backtest_catalog.py --validate

# catalog が参照するデータファイルのスキーマ検証（YAML/JSON）
python scripts/validate_backtest_catalog.py
```

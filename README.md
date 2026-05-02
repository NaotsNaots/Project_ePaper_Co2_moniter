# ePaper CO2 Monitor - Project Management

## Project Structure

```
Project_ePaper_Co2_moniter/
├── 1_requirements/        # 要件定義
│   ├── README.md          # プロジェクト要件・成功基準
│   ├── architecture.md    # システムアーキテクチャ
│   ├── hardware_spec.md   # ハードウェア仕様
│   ├── hardware_documentation/  # デバイス公式ドキュメント索引
│   └── features.md        # 機能一覧
│
├── 2_basic_design/        # 基本設計
│   ├── README.md          # 基本設計概要
│   └── block_diagram.md   # ハードウェア構成図
│
├── 3_detailed_design/     # 詳細設計
│   ├── class_diagram.md   # ソフトウェアクラス構造
│   ├── state_machine.md   # アプリケーション状態遷移図
│   └── sequence_diagram.md # シーケンス図
│
├── 4_implementation/      # 実装コード（GitHub と同期）
│   ├── src/               # ソースコード
│   ├── tests/             # テスト
│   └── config/            # 設定ファイル・アイコン
│
├── reviews/               # レビュー記録
│
├── SCOPE.md               # 成果物一覧・プロジェクトスコープ
├── git_sync.sh            # （参考）旧SSH同期スクリプト — GitHub運用では不要
├── GIT_SYNC.md            # GitHub / sparse checkout 手順
└── README.md              # このファイル
```

## クイックスタート

### 1. SSH接続確認
```bash
ssh <YOUR_RPI_HOSTNAME> "hostname"
# → "raspberrypi" と表示されれば接続OK
```

### 2. リポジトリの取得（初回）
```bash
git clone https://github.com/<YOUR_USERNAME>/<YOUR_REPO>.git
cd <YOUR_REPO>
```
設計書と実装がすべて揃う。ラズパイでは `4_implementation/` だけ取り込む手順は `GIT_SYNC.md` を参照。

### 3. 管理レビュー
```
左側：3_detailed_design/  →  中央：4_implementation/  →  右側：reviews/
```

詳細設計とコードを並べて確認し、レビュー結果を`reviews/`に記録

### 4. 以降の更新
```bash
git pull origin main
```

## 開発フロー

```
PC Side (Management)              RPi Side (Development)
─────────────────────────────────────────────────────

  1_requirements/
  2_basic_design/
  3_detailed_design/      ────────→  Design Reference

  4_implementation/ ←── GitHub (git pull / push)
                      設計書は PC のみ

  reviews/ ─────────────────────→ Feedback & Notes
```

## 主要ファイル

| ファイル | 目的 |
|---------|------|
| `SCOPE.md` | 成果物一覧・プロジェクトスコープ |
| `GIT_SYNC.md` | GitHub 運用・ラズパイ sparse checkout |
| `git_sync.sh` | （参考）旧 SSH 同期 — 不要なら無視可 |
| `3_detailed_design/class_diagram.md` | ソフトウェアアーキテクチャリファレンス |
| `3_detailed_design/state_machine.md` | アプリケーション状態遷移図 |
| `3_detailed_design/sequence_diagram.md` | シーケンス図 |
| `reviews/code_review_template.md` | レビューチェックリストテンプレート |

## 有用なコマンド

### 更新
```bash
git pull origin main
```

### ラズパイ側のコミット履歴確認（sparse clone 済みの場合）
```bash
ssh <YOUR_RPI_HOSTNAME> "cd ~/Project_ePaper_Co2_moniter && git log --oneline -5"
```

### 実装をPC側で確認
```bash
cd 4_implementation/
ls -la src/
cat config/settings.py
```

## 重要事項

- **4_implementation/**: GitHub と同期。変更はコミットして `git push`（PC または RPi から可。詳細は `GIT_SYNC.md`）

- **reviews/ フォルダ**: PC側で記録（ラズパイ側では参照）
  - レビュー指摘、設計との乖離、改善提案などを記録

## セットアップサポート

詳細は `GIT_SYNC.md` を参照。

## GitHub（ポートフォリオ）

このリポジトリは **ルートで 1 本の Git**（`4_implementation` のネストした `.git` はない）。初回コミット済みなら次だけでよい。

```bash
git remote add origin https://github.com/<YOUR_USERNAME>/<YOUR_REPO>.git
git push -u origin main
```

空リポジトリをまだ作っていない場合は GitHub 上で作成してから上記を実行。`gh repo create <REPO> --public --source=. --remote=origin --push` でも可。

- **除外**: `.gitignore` の `.claude/`、`.env` などに注意。
- **ラズパイ**: 設計書なしで実装だけ欲しい場合は `GIT_SYNC.md` の **sparse checkout**。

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
├── 4_implementation/      # 実装コード（ラズパイからGit同期）
│   ├── src/               # ソースコード
│   ├── tests/             # テスト
│   └── config/            # 設定ファイル・アイコン
│
├── reviews/               # レビュー記録
│
├── SCOPE.md               # 成果物一覧・プロジェクトスコープ
├── git_sync.sh            # ラズパイとのGit同期スクリプト
├── GIT_SYNC.md            # Git同期セットアップガイド
└── README.md              # このファイル
```

## クイックスタート

### 1. SSH接続確認
```bash
ssh <YOUR_RPI_HOSTNAME> "hostname"
# → "raspberrypi" と表示されれば接続OK
```

### 2. コード同期（初回：クローン）
```bash
./git_sync.sh <YOUR_RPI_HOSTNAME>
```
→ `4_implementation/` フォルダにラズパイのGitリポジトリがクローンされます

### 3. 管理レビュー
```
左側：3_detailed_design/  →  中央：4_implementation/  →  右側：reviews/
```

詳細設計とコードを並べて確認し、レビュー結果を`reviews/`に記録

### 4. 以降の同期（更新）
```bash
./git_sync.sh <YOUR_RPI_HOSTNAME>
```
→ ラズパイ側の最新コミットを取得

## 開発フロー

```
PC Side (Management)              RPi Side (Development)
─────────────────────────────────────────────────────

  1_requirements/
  2_basic_design/
  3_detailed_design/      ────────→  Design Reference

  4_implementation/ ←──git clone/pull── Source of Truth
  (読み取り専用)                     src/, config/, tests/
                                    (Git repository)

  reviews/ ─────────────────────→ Feedback & Notes
```

## 主要ファイル

| ファイル | 目的 |
|---------|------|
| `SCOPE.md` | 成果物一覧・プロジェクトスコープ |
| `git_sync.sh` | ラズパイのGitリポジトリをPC に同期 |
| `GIT_SYNC.md` | Git同期セットアップガイド |
| `3_detailed_design/class_diagram.md` | ソフトウェアアーキテクチャリファレンス |
| `3_detailed_design/state_machine.md` | アプリケーション状態遷移図 |
| `3_detailed_design/sequence_diagram.md` | シーケンス図 |
| `reviews/code_review_template.md` | レビューチェックリストテンプレート |

## 有用なコマンド

### 同期実行
```bash
./git_sync.sh <YOUR_RPI_HOSTNAME>
```

### ラズパイ側の状態確認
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

- **4_implementation/ フォルダ**: ラズパイからGit同期されたコード（PC側では読み取り専用）
  - 修正が必要な場合はラズパイ側で修正→`git commit`→ PC側で`./git_sync.sh <YOUR_RPI_HOSTNAME>`

- **reviews/ フォルダ**: PC側で記録（ラズパイ側では参照）
  - レビュー指摘、設計との乖離、改善提案などを記録

## セットアップサポート

詳細は `GIT_SYNC.md` を参照。

## GitHub へ公開する（ポートフォリオ用）

1. **単一リポジトリにする**: `4_implementation/.git` が残っている場合、GitHub に丸ごと載せる前に削除する（ネストしたリポジトリのままだと親リポジトリで扱いづらい）。

```bash
rm -rf 4_implementation/.git
```

   その後 RPi との同期用クローンは、`GIT_SYNC.md` の手順で再度 `git_sync.sh` から作り直せる。

2. **除外**: ルート `.gitignore` に `.claude/` などローカル用パスが含まれる。秘密情報用の `.env` もコミットしない。
3. **初回プッシュ**（GitHub 上で空リポジトリを作成済みとする）:

```bash
cd /path/to/Project_ePaper_Co2_moniter
git init
git add .
git status   # 含めたくないファイルがないか確認
git commit -m "Initial commit: ePaper CO2 monitor design and implementation"
git branch -M main
git remote add origin https://github.com/<YOUR_USERNAME>/<YOUR_REPO>.git
git push -u origin main
```

GitHub CLI (`gh`) を使う場合: `gh repo create <YOUR_REPO> --public --source=. --remote=origin --push`

4. **公開後の RPi 同期**: クローン先の `4_implementation` は RPi 上の Git とは別物。日常開発は RPi でコミットし、`git_sync.sh` で PC に取り込む運用は引き続き可能（ローカルで `4_implementation` を RPi リモートへ接続し直すこともできる）。

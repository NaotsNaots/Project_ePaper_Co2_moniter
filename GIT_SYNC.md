# Git-based Sync Setup Guide

## Overview
`git_sync.sh` スクリプトは、Raspberry Pi上のGitリポジトリを同期します。

## Prerequisites

### PC側
- Git がインストール済み
- SSH が設定済み（`~/.ssh/config` にRaspberry Pi のホスト定義）

### Raspberry Pi側
- Git リポジトリ初期化完了：`~/Project_ePaper_Co2_moniter/`
- 基本ファイル（README.md, requirements.txt等）が配置済み

## セットアップ手順

### 1. SSH Host Alias 設定
`~/.ssh/config` に以下を追加してください：
```
Host <YOUR_RPI_HOSTNAME>
    HostName <YOUR_RPI_IP>
    User <YOUR_RPI_USER>
    IdentityFile ~/.ssh/id_ed25519
```

接続確認：
```bash
ssh <YOUR_RPI_HOSTNAME> "echo OK"
```

### 2. Raspberry Pi 側での初期準備（既完了）
- Git リポジトリ初期化
- フォルダ構造作成（src/, config/, tests/）
- 基本ファイル配置（requirements.txt, README.md など）

## 使い方

### 初回同期（クローン）
```bash
./git_sync.sh <YOUR_RPI_HOSTNAME>
```
→ `4_implementation/` フォルダが作成され、ラズパイのGitリポジトリがクローンされます

### 以降の同期（プル）
```bash
./git_sync.sh <YOUR_RPI_HOSTNAME>
```
→ ラズパイでのコミットが自動的に取得されます

### 注意事項
- `4_implementation/` フォルダ内のコードは**読み取り専用**と考える
- 修正が必要な場合は、ラズパイ側で修正してコミット
- PC側で勝手に編集しないこと

## 出力例

### 初回実行時（クローン）
```
========================================
ePaper CO2 Monitor - Git Sync
========================================

ℹ Testing SSH connection to raspberrypi...
✓ SSH connection OK

ℹ Checking remote Git repository...
✓ Remote repository found

ℹ First sync: Cloning repository...
✓ Repository cloned

Next steps:
  1. Review code in: ./4_implementation
  2. Compare with design: ../3_detailed_design/
  3. Document review in: ../reviews/

========================================
Sync Complete
========================================
```

### 以降の実行時（プル）
```
========================================
ePaper CO2 Monitor - Git Sync
========================================

ℹ Testing SSH connection to raspberrypi...
✓ SSH connection OK

ℹ Checking remote Git repository...
✓ Remote repository found

ℹ Updating from remote...
Already up to date.
✓ Repository updated

========================================
Sync Complete
========================================
```

## トラブルシューティング

### SSH接続エラー
```
✗ Cannot connect to <YOUR_RPI_HOSTNAME>
```

**原因と対策：**
1. SSH設定確認
   ```bash
   cat ~/.ssh/config | grep -A 3 "Host <YOUR_RPI_HOSTNAME>"
   ```

2. 直接接続テスト
   ```bash
   ssh <YOUR_RPI_HOSTNAME> "hostname"
   ```

3. IPアドレスで指定する場合
   ```bash
   ./git_sync.sh 192.168.x.x
   ```

### Git リポジトリが見つからない
```
✗ Git repository not found at <YOUR_RPI_HOSTNAME>:~/Project_ePaper_Co2_moniter
```

→ ラズパイ側でGit初期化がまだです。以下を実行：
```bash
ssh <YOUR_RPI_HOSTNAME> "git init ~/Project_ePaper_Co2_moniter"
```

### ローカル変更がある場合のプル失敗
```
⚠ Local changes detected (not pulling)
```

→ PC側の`4_implementation/`フォルダで勝手に編集した場合
```bash
cd 4_implementation/
git stash          # 変更を一時保存
../git_sync.sh <YOUR_RPI_HOSTNAME>  # 再度実行
```

## マネジメントレビューワークフロー

1. **同期実行**
   ```bash
   ./git_sync.sh <YOUR_RPI_HOSTNAME>
   ```

2. **詳細設計と実装を並べて確認**
   ```
   左：3_detailed_design/  中央：4_implementation/  右：reviews/
   ```

3. **レビューテンプレートを使用**
   ```bash
   cp reviews/code_review_template.md reviews/code_review_$(date +%Y-%m-%d).md
   # テンプレートを埋める
   ```

4. **変更が必要な場合：**
   - レビュー指摘をラズパイ側の開発者に連絡
   - ラズパイ側で修正→ `git commit`
   - PC側で `./git_sync.sh <YOUR_RPI_HOSTNAME>` を再実行

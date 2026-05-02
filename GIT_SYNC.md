# Git / GitHub 運用ガイド

**正本**: GitHub 上のモノレポ（設計ドキュメント + `4_implementation/`）。  
ラズパイには設計書を置かず、**実装フォルダだけ**を取り込む。

---

## 1. PC：リポジトリの取得・更新

```bash
git clone https://github.com/<YOUR_USERNAME>/<YOUR_REPO>.git
cd <YOUR_REPO>
```

以降の更新:

```bash
git pull origin main
```

設計書の編集・実装の編集・コミットはすべてここで行い、`git push origin main` で GitHub に反映する。

---

## 2. GitHub へ初回公開（PC）

GitHub 上で空のリポジトリを作成したうえで:

```bash
cd /path/to/Project_ePaper_Co2_moniter
git remote add origin https://github.com/<YOUR_USERNAME>/<YOUR_REPO>.git
git push -u origin main
```

GitHub CLI 例: `gh repo create <YOUR_REPO> --public --source=. --remote=origin --push`

---

## 3. Raspberry Pi：`4_implementation/` だけを取得（sparse checkout）

設計ドキュメント（`1_requirements/` 等）はワークツリーに出さない。Git 2.25+ 推奨。

```bash
mkdir -p ~/Project_ePaper_Co2_moniter && cd ~/Project_ePaper_Co2_moniter

git clone --filter=blob:none --sparse https://github.com/<YOUR_USERNAME>/<YOUR_REPO>.git .
git sparse-checkout init --cone
git sparse-checkout set 4_implementation
```

更新:

```bash
cd ~/Project_ePaper_Co2_moniter
git pull origin main
```

実行例（プロジェクト内の実装ディレクトリで）:

```bash
cd ~/Project_ePaper_Co2_moniter/4_implementation
python3 -m pip install -r requirements.txt
python3 src/main.py
```

### ラズパイで実装だけコミットして push する場合

実装の変更を GitHub に載せるときは、リポジトリルートでコミット対象を `4_implementation/` に限定するのではなく、**モノレポ全体の clone（非 sparse）で作業する PC から push する**のが簡単。  
どうしても RPi から push する場合は、同じ sparse clone でも `4_implementation` 配下の変更をコミットできるが、**親ディレクトリは sparse のため `git add` のパスに注意する**（通常は `cd ~/Project_ePaper_Co2_moniter` で `git add 4_implementation/`, `git commit`, `git push`）。

---

## 4. マネジメントレビュー（PC）

```
左：3_detailed_design/  中央：4_implementation/  右：reviews/
```

---

## 5. 参考：旧 `git_sync.sh`（SSH 直クローン）

過去はラズパイ上の Git を `git clone pi64:...` で PC の `4_implementation/` に取り込む方式だった。**GitHub を正とする運用では不要**。スクリプトはリポジトリに残しているが、新規セットアップでは上記の `git clone` / `git pull` を使う。

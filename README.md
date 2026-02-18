# 業務管理システム（MVP）

中小チーム向けの業務管理システムの最小実装です。以下を提供します。

- プロジェクト登録
- 業務（タスク）登録
- タスクの進捗更新（未着手 / 進行中 / 完了）
- ダッシュボードでの件数把握

## セットアップ

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## 起動

```bash
python app.py
```

ブラウザで `http://127.0.0.1:5000` を開いてください。

## テスト

```bash
pytest -q
```

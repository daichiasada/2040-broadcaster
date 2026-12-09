---
name: aws-diagrams-ja
description: >-
  日本語ラベルの AWS 構成図を PNG で作る。Python の diagrams パッケージと AWS 公式アーキテクチャ
  アイコンを使い、Graphviz・日本語フォント・アイコンをローカルに用意するスクリプト、共通スタイル
  （クラスター、線の色、凡例）、テンプレート、目視チェックの手順を含む。Use when asked to draw AWS
  architecture diagrams or 構成図 with Japanese text, including sandboxes that lack Graphviz or CJK fonts.
  This follows the replacement path for the deprecated AWS Diagram MCP Server (diagrams DSL run by the agent).
metadata:
  version: "1.0.0"
  updated: "2026-12-08"
---

# 日本語の AWS 構成図を作る

AWS Diagram MCP Server は非推奨になり、後継は「エージェントが Python の `diagrams` でスクリプトを書いて実行する」方式です（[移行ガイド](https://github.com/awslabs/mcp/blob/main/docs/migration-diagram.md)）。このスキルはその方式に、日本語フォントと AWS 公式アイコン（2026-07-31 版）の準備、共通スタイル、目視チェックを加えたものです。

編集できる draw.io 形式が必要な場合は、AWS 公式スキル `aws-architecture-diagram`（[awslabs/agent-plugins](https://github.com/awslabs/agent-plugins/tree/main/plugins/deploy-on-aws/skills/aws-architecture-diagram)）を使ってください。

## 手順

### 1. 環境を用意する（初回のみ、20秒程度）

```bash
bash .kiro/skills/aws-diagrams-ja/scripts/setup_diagram_env.sh
```

- リポジトリ直下の `.tools/`（gitignore 済み）に、Graphviz（システムに無ければ conda-forge から）、日本語フォント（見つからなければ Noto Sans JP）、`diagrams` の venv、AWS 公式アイコンを用意し、`.tools/env.sh` を書き出します。
- ホームディレクトリが読み取り専用のサンドボックスでも動きます（`HOME` を `.tools/home` に切り替える）。
- AWS アイコンはダウンロードして使い、リポジトリにはコミットしません。

### 2. 図のスクリプトを書く

`assets/template_diagram.py` を `diagrams/src/NN_名前.py` にコピーして書き換えます（`NN` は2桁の番号。描画スクリプトは数字で始まるファイルだけを対象にします）。

```python
from awsdiag import new_diagram, group, aws, res, own, video, data, control, backup, alert

with new_diagram("タイトル", "01_example", subtitle="この図で伝えたいこと（1文）"):
    with group("局舎（オンプレミス）", "onprem"):
        studio = res("building", "スタジオ")
    with group("AWS 東京リージョン", "region"):
        mc = aws("mediaconnect", "MediaConnect\n（伝送）")
        ml = aws("medialive", "MediaLive\n（符号化）")
    viewers = res("mobile", "視聴者")
    studio >> video("SRT") >> mc >> video() >> ml >> video() >> viewers
```

ヘルパー（`scripts/awsdiag.py`）：

| 関数 | 用途 |
|---|---|
| `new_diagram(title, filename, subtitle="", direction="LR")` | タイトル・サブタイトル・凡例つきの図。出力は `DIAGRAM_OUT_DIR/filename.png` |
| `group(label, kind)` | クラスター。`kind`：`aws` `region` `account` `group` `data` `security` `onprem` `external` `plain` |
| `aws(key, label)` | AWS サービス。`key` は `AWS_ICONS` の短縮名（例 `mediaconnect`）か公式ファイル名（例 `Arch_AWS-Clean-Rooms`） |
| `res(key, label)` | 汎用アイコン（`users` `client` `mobile` `building` `camera` `documents` `servers` など） |
| `own(key, label)` | このスキルのアイコン（`tower`＝送信所・中継局、`community-antenna`＝共聴施設） |
| `video()` `data()` `control()` `backup()` `alert()` | 線の種類（青・緑・紫破線・灰点線・赤） |

短縮名の一覧は `scripts/awsdiag.py` の `AWS_ICONS` にあります。ない場合は `.tools/aws-icons` を `find -name '*名前*'` で探し、ファイル名から `_64@5x.png` を除いた部分を `aws()` に渡します。

### 3. 描画する

```bash
bash .kiro/skills/aws-diagrams-ja/scripts/render_diagrams.sh            # diagrams/src/ をすべて
bash .kiro/skills/aws-diagrams-ja/scripts/render_diagrams.sh diagrams/src/01_example.py
DIAGRAM_OUT_DIR=path/to/out bash .kiro/skills/aws-diagrams-ja/scripts/render_diagrams.sh path/to/src
```

### 4. 目で確かめる（省略しない）

生成した PNG を開いて（Kiro では `read_file` で画像を表示できる）、`references/conventions.md` の「目視チェック」を確かめます。問題があればスクリプトを直して描き直します。描画コマンドが成功しただけでは完了にしません。

### 5. 文書に貼る

Markdown から相対パスで画像を貼り、図ごとに番号付きの流れの説明を書きます。

## レイアウトのこつ

- 左から右へ「入力 → AWS → 出口」と流します。入力と出口の外部ノードは別のクラスターに分けます。
- 右から左に戻る矢印（ログイン、問い合わせなど）は `a << control("…") << b` と書くと、配置を崩さずに矢印だけ逆向きにできます。
- 監視・統制など補助的な線は `constraint="false"` を付け、配置に影響させません。
- 1枚20ノード程度までにし、超えるときは図を分けます。
- ラベルは「サービス名＋改行＋（役割）」で、1行12文字程度にします。

## トラブルシューティング

| 症状 | 対処 |
|---|---|
| 日本語が豆腐（□）になる | `.tools/env.sh` を読み込んだか確認。`fc-list :lang=ja` で日本語フォントが見えるか確認 |
| `icon ... not found` | 公式ファイル名を `find .tools/aws-icons -name '*キーワード*'` で確認 |
| `dot` が見つからない | `setup_diagram_env.sh` を再実行。macOS は `brew install graphviz` |
| 図が横に長すぎる | `direction="TB"` に変えるか、図を分ける |

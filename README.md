# 2040-broadcaster

2026-11-24 の情報通信審議会 放送政策委員会の資料3点（民放連の説明資料、資料6-5「放送インフラに係る論点（案）」、資料6-4「主査ヒアリング結果概要」）から課題を抽出し、AWS で解決・支援するソリューションの一覧と構成図をまとめたリポジトリです。AWS 環境の構築と費用の見積もりは行っていません。

同じ作業を別の資料で繰り返せるように、Kiro の Skill 2つと Workflow 1つを含めています。

## 成果物

| ファイル | 内容 |
|---|---|
| [docs/00_overview-for-management.md](docs/00_overview-for-management.md) | 経営層・企画部門向け。局にとって何が変わるか、共同で負担するものと局に残すもの、費用の構造と比べる相手、最初の1年で試す2件 |
| [docs/01_mcp-powers-research.md](docs/01_mcp-powers-research.md) | 必要な MCP・Powers・Skills の調査結果（AWS 公式・公式ベンダーの GitHub とドキュメントによる） |
| [docs/02_issues.md](docs/02_issues.md) | 資料から抽出した課題40件と、対象外とした制度事項9件（出典ページつき） |
| [docs/03_aws-solutions.md](docs/03_aws-solutions.md) | AWS ソリューション14件の一覧・詳細・段階案・課題との対応表・リージョン別の提供状況 |
| [docs/04_architecture.md](docs/04_architecture.md) | 構成図27枚（draw.io）と、図ごとの流れの説明 |
| [docs/*.drawio](docs/) / [docs/img/](docs/img/) | 構成図（draw.io）とプレビュー画像 |
| [diagrams/](diagrams/) | 構成図のソース（Python）と生成スクリプト |

読む順番：（経営層・企画部門は 00 から）03 の一覧表 → 04 の全体像 → 関心のあるソリューションの詳細と図。

## 再利用のための Kiro 資産

| 種別 | パス | 内容 |
|---|---|---|
| Skill | [.kiro/skills/policy-to-aws-solutions/](.kiro/skills/policy-to-aws-solutions/SKILL.md) | 資料 → 課題一覧 → AWS ソリューション一覧・対応表。放送分野の対応表、提供終了サービスの確認手順、AWS Knowledge MCP の CLI、整合性チェックのスクリプトを同梱 |
| Skill | [.kiro/skills/aws-diagrams-ja/](.kiro/skills/aws-diagrams-ja/SKILL.md) | 日本語ラベルの AWS 構成図（PNG, Python `diagrams`）。現在の構成図は draw.io に移行したため、PNG だけが必要な場合の代替 |
| Steering | [.kiro/steering/drawio-aws-architecture.md](.kiro/steering/drawio-aws-architecture.md) | draw.io 構成図の作図ルール（アイコン配置、グループ、線、ラベル、凡例など） |
| Skill | [.kiro/skills/aws-architecture-diagram/](.kiro/skills/aws-architecture-diagram/SKILL.md) | AWS Labs 公式スキルの取り込み（Apache-2.0）。公式アイコンのシェイプで編集できる draw.io（`.drawio`）を作り、検証する。このリポジトリでは、ステアリング準拠のビルダー・チェッカー・PNG 描画スクリプトを `scripts/` に追加出所と変更点は [UPSTREAM.md](.kiro/skills/aws-architecture-diagram/UPSTREAM.md) |
| Workflow | [.kiro/workflows/policy-to-aws-architecture.workflow.json](.kiro/workflows/policy-to-aws-architecture.workflow.json) | 課題抽出 → ソリューション設計とレビュー（最大3回）→ 構成図 → 整合性チェック → 報告 |
| MCP 設定 | [.kiro/settings/mcp.json](.kiro/settings/mcp.json) | AWS Knowledge MCP Server（認証不要。読み取り専用ツールを自動承認） |

### Skill の使い方

リポジトリを Kiro で開き、チャットで依頼します。Kiro は説明文が合うスキルを自動で読み込みます。`/policy-to-aws-solutions` のように名前で呼ぶこともできます。

```text
添付の資料3点を読んで、課題を解決するAWSソリューション一覧と構成図を docs/ に作って。
主系は東京、副系は大阪。AWSの構築はしない。
```

### Workflow の使い方

Workflows は初期状態では無効です。

1. 有効にする：Kiro Web は Settings → Workflows → **Enable workflows**、IDE はワークスペース設定の Workflows、CLI は `/settings` → Features → Workflows。
2. レシピを読み込ませる：IDE・CLI はリポジトリの `.kiro/workflows/` から自動で読み込みます。Kiro Web は Settings → Workflows から JSON ファイルをアップロードします。
3. 入力を渡して実行する：

| 入力 | 例 |
|---|---|
| `sources` | `inputs/ にある PDF 3点（S1 民放連資料、S2 資料6-5、S3 資料6-4）` |
| `scope` | `主系 ap-northeast-1、副系 ap-northeast-3。構築と費用見積もりはしない。日本語で書く` |
| `repo_dir` | IDE・CLI は `.`、Kiro Web のようにリポジトリがワークスペースの下にある場合は `2040-broadcaster` |
| `output_dir` | `2040-broadcaster/runs/2027-01-xx`（ワークスペースのルートからの相対パス） |

CLI の例：

```bash
/workflow run policy-to-aws-architecture --sources "inputs/*.pdf" --scope "主系 東京・副系 大阪、構築しない" --repo_dir . --output_dir runs/2027-01-15
```

実行前に Kiro に `validate_workflow` でレシピを検証させてください（このリポジトリの作成環境ではこのツールが使えなかったため、ドキュメントの規則に沿った構造チェックだけを行っています）。

### 構成図の再生成

```bash
bash diagrams/build.sh            # 全27枚（docs/*.drawio と docs/img/*.png）
bash diagrams/build.sh sol07-vod-catchup   # 1枚だけ
```

詳しくは [diagrams/README.md](diagrams/README.md) を参照してください。

### 文書の整合性チェック

```bash
python3 .kiro/skills/policy-to-aws-solutions/scripts/check_traceability.py \
  --issues docs/02_issues.md --solutions docs/03_aws-solutions.md \
  --architecture docs/04_architecture.md --extra-docs docs/01_mcp-powers-research.md README.md
```

## 前提と注意

- 調査日は 2026-12-08 です。サービスの提供状況・名称・機能はこの時点のものです。再利用するときは Skill の手順で確かめ直してください。
- リージョンの提供状況は AWS Knowledge MCP Server で確認しました（[03 の付録A](docs/03_aws-solutions.md#付録a-リージョンでの提供状況2026-12-08-確認)）。
- 費用、放送法令の技術基準への適合、パートナー製品の選定、制度上の扱い（ブロードバンド代替、radiko、プロミネンスなど）は確認していません。各ソリューションの「前提・留意点」に書いています。
- 入力資料の本文はこのリポジトリに含めていません。要点と出典ページを [docs/02_issues.md](docs/02_issues.md) に記載しています。

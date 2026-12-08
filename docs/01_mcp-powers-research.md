# 01 MCP・Powers・Skills の調査結果

今回の作業（資料の読み取り → 課題抽出 → AWS ソリューション選定 → 構成図）に必要なツールを、AWS 公式と公式ベンダーの GitHub・ドキュメントで調べました。調査日は 2026-12-08 です。

## 結論

| 種別 | 名前 | 提供元 | 今回の用途 | 認証 | 判断 |
|---|---|---|---|---|---|
| MCP | AWS Knowledge MCP Server | AWS（[awslabs/mcp](https://github.com/awslabs/mcp/tree/main/src/aws-knowledge-mcp-server)） | ドキュメント検索、リージョン別の提供状況、AWS 公式スキルの取得 | 不要 | 必須。`.kiro/settings/mcp.json` に設定済み |
| MCP | AWS MCP Server | AWS（[Agent Toolkit for AWS](https://github.com/aws/agent-toolkit-for-aws)） | 構築段階での AWS API 実行、サンドボックス内のスクリプト実行、スキル | IAM（SigV4。プロキシ経由） | 構築段階で追加。今回は構築しないため未設定 |
| MCP | AWS Pricing MCP Server | AWS（[awslabs/mcp](https://awslabs.github.io/mcp/servers/aws-pricing-mcp-server)） | 費用見積もり | AWS 認証情報 | 見積もり段階で追加 |
| MCP | AWS IaC MCP Server | AWS（awslabs/mcp） | CDK・CloudFormation の作成と検証 | AWS 認証情報 | 構築段階で追加 |
| MCP | draw.io MCP | JGraph（[jgraph/drawio-mcp](https://github.com/jgraph/drawio-mcp)） | 図を draw.io で編集したい場合 | 不要 | 任意 |
| MCP | AWS Diagram MCP Server | AWS（awslabs/mcp） | — | — | 非推奨（廃止）。後継のスキル方式を採用 |
| Skill | aws-media-services | AWS（Agent Toolkit for AWS） | MediaConnect・MediaLive・MediaPackage・MediaTailor の設計ルール | — | 採用（Knowledge MCP から取得） |
| Skill | aws-well-architected-review | AWS（Agent Toolkit for AWS） | 設計レビューの観点 | — | 採用（同上） |
| Skill | waf（AI クローラー対応の手順を含む） | AWS（Agent Toolkit for AWS） | AI ボットの扱い | — | 採用（同上） |
| Skill | aws-architecture-diagram | AWS（[awslabs/agent-plugins](https://github.com/awslabs/agent-plugins) の deploy-on-aws） | draw.io 形式の構成図 | — | 導入済みで、構成図 23 枚の作成に使用（`.kiro/skills/aws-architecture-diagram/`。出所と変更点は同フォルダの `UPSTREAM.md`。作図ルールは `.kiro/steering/drawio-aws-architecture.md`） |
| Power | AWS Core | AWS（[kiro.dev/powers](https://kiro.dev/powers/)） | AWS MCP Server とスキル一式 | AWS 認証情報 | 構築段階で導入 |
| Power | cloud-architect | Kiro 公式リポジトリ（[kirodotdev/powers](https://github.com/kirodotdev/powers)） | Pricing・Knowledge・API の MCP を束ねた設計支援 | AWS 認証情報 | 見積もり・CDK 作成の段階で導入 |
| Power | AWS Security Analyzer | kiro.dev/powers | 構築後のセキュリティ点検 | AWS 認証情報 | 構築後に導入 |

設計だけなら、認証が要らない AWS Knowledge MCP Server と、このリポジトリのスキル（`.kiro/skills/`）で足ります。構築・見積もりに進むときに AWS MCP Server、Pricing MCP、Power を追加します。

## MCP サーバー

### AWS Knowledge MCP Server（採用）

- AWS がホストするリモート MCP サーバーです。エンドポイントは `https://knowledge-mcp.global.api.aws` で、認証は要りません（[README](https://github.com/awslabs/mcp/blob/main/src/aws-knowledge-mcp-server/README.md)）。
- 今回使ったツール：`aws___search_documentation`、`aws___read_documentation`、`aws___get_regional_availability`、`aws___list_regions`、`aws___retrieve_skill`。
- このセッション（Kiro Web）では MCP が未設定だったため、同じエンドポイントを JSON-RPC で直接呼ぶ小さなクライアント（[`aws_knowledge.py`](../.kiro/skills/policy-to-aws-solutions/scripts/aws_knowledge.py)）を作って使いました。東京・大阪の提供状況の確認（[03 の付録A](03_aws-solutions.md#付録a-リージョンでの提供状況2026-12-08-確認)）と、サービスの提供終了の確認（同付録B）はこのツールの結果です。
- `topics: ["agent_skills"]` で検索すると AWS 公式スキルが見つかり、`retrieve_skill` で中身を取得できます。ローカルにインストールしなくても公式スキルを使えるので、Kiro Web でも使えます。

Kiro の設定（このリポジトリの `.kiro/settings/mcp.json` に記載済み）：

```json
{
  "mcpServers": {
    "aws-knowledge-mcp": {
      "url": "https://knowledge-mcp.global.api.aws"
    }
  }
}
```

### AWS MCP Server（構築段階で追加）

- 2026-05-06 に一般提供されたマネージドのリモート MCP サーバーです（[AWS ブログ](https://aws.amazon.com/blogs/aws/the-aws-mcp-server-is-now-generally-available/)）。`call_aws`（AWS API の実行）、`run_script`（AWS 側のサンドボックスで Python を実行）、ドキュメント検索、スキルを提供します。
- Agent Toolkit for AWS の一部で、awslabs の MCP サーバー群の後継と位置付けられています（[awslabs/mcp の README](https://github.com/awslabs/mcp)）。IAM の条件キーでエージェントの操作だけを読み取り専用に制限でき、CloudTrail で監査できます。
- エンドポイントはバージニア北部とフランクフルトにあり、`--metadata AWS_REGION=ap-northeast-1` で東京の API を呼べます。
- Kiro での設定例（[Agent Toolkit for AWS の README](https://github.com/aws/agent-toolkit-for-aws)）：

```json
{
  "mcpServers": {
    "aws": {
      "command": "uvx",
      "args": ["mcp-proxy-for-aws-cli@latest", "https://aws-mcp.us-east-1.api.aws/mcp",
               "--metadata", "AWS_REGION=ap-northeast-1"]
    }
  }
}
```

### AWS Pricing MCP Server・AWS IaC MCP Server（後の段階で追加）

- Pricing MCP は AWS Price List API で料金を引きます（`uvx awslabs.aws-pricing-mcp-server@latest`、AWS 認証情報が必要）。Knowledge MCP からは AWS 公式スキル `estimating-aws-workload-costs`（構成から月額の幅を見積もる手順）も取得できます。
- IaC MCP は CDK・CloudFormation の作成と検証に使います。CDK・CloudFormation 用の旧サーバーは IaC MCP に統合されました（[非推奨サーバーの一覧](https://github.com/awslabs/mcp/discussions/2615)）。

### AWS Diagram MCP Server（採用しない）

- 2026年3月に非推奨になり、awslabs/mcp から削除されました。移行先は「図のエージェントスキル」です（[非推奨サーバーの一覧](https://github.com/awslabs/mcp/discussions/2615)、[移行ガイド](https://github.com/awslabs/mcp/blob/main/docs/migration-diagram.md)）。
- 移行ガイドの方式は、エージェントが Python の `diagrams` で図のスクリプトを書き、シェルで実行するものです。このリポジトリのスキル `aws-diagrams-ja`（PNG 版。現在の構成図は draw.io 形式に作り直したため、使っていません）はこの方式に、日本語フォントと AWS 公式アイコン（2026-07-31 版）の取得を加えたものです。
- 編集できる draw.io 形式が必要な場合は、AWS 公式の `aws-architecture-diagram` スキル（awslabs/agent-plugins の deploy-on-aws プラグイン）か、JGraph 公式の draw.io MCP を使います。

## Kiro Powers

- Power は MCP ツール・スキル・ガイダンスをまとめたもので、会話のキーワードに合うと有効になります（[Kiro ドキュメント](https://kiro.dev/docs/powers/)）。
- Power はユーザー単位のインストールで、リポジトリにコミットしても有効になりません。Kiro Web では **Agent Config > Powers & MCP > Install from catalog** から入れます。
- 公式カタログの AWS 関連：AWS Core（AWS MCP Server と、インフラ・セキュリティ・可観測性・コスト・Well-Architected レビューのスキル）、AWS Data Analytics、AWS Agents、AWS Security Analyzer など。[kirodotdev/powers](https://github.com/kirodotdev/powers) には cloud-architect、aws-mcp、aws-infrastructure-as-code、aws-observability などがあります。
- 構成図専用の公式 Power は見つかりませんでした。
- 今回の設計作業では Power を使っていません。構築に進むときは AWS Core を、費用見積もりと CDK 作成には cloud-architect を入れるのが近道です。

## Agent Skills（公式）

| スキル | 内容 | 入手方法 |
|---|---|---|
| aws-media-services | 映像系サービスの設計ルール、リニアチャンネル、伝送（MediaConnect Router を含む）、冗長化、広告挿入、字幕 | Knowledge MCP の `retrieve_skill`、または `npx skills add aws/agent-toolkit-for-aws/skills` |
| aws-well-architected-review | Well-Architected の観点での設計レビュー | 同上 |
| waf | Bot Control、AI クローラーの扱い | 同上 |
| resilience 系（arc-region-switch など） | リージョン切替・耐障害性 | 同上 |
| estimating-aws-workload-costs | 構成から月額費用を見積もる | Knowledge MCP の `retrieve_skill` |
| aws-architecture-diagram | draw.io XML の構成図 | [awslabs/agent-plugins](https://github.com/awslabs/agent-plugins/tree/main/plugins/deploy-on-aws/skills/aws-architecture-diagram) |

Kiro はスキルを `.kiro/skills/<名前>/SKILL.md` から読み込みます（[Kiro ドキュメント](https://kiro.dev/docs/skills/)）。公式スキルは、必要なときに Knowledge MCP から取得する方針にしました。ただし draw.io 用の `aws-architecture-diagram` は検証スクリプトと一緒に使うため、`.kiro/skills/` に取り込んでいます。

## このリポジトリで作ったもの

| 種別 | パス | 内容 |
|---|---|---|
| Skill | `.kiro/skills/policy-to-aws-solutions/` | 資料から課題を抽出し、AWS ソリューション一覧と対応表を作る手順。放送分野のサービス対応表、提供終了サービスの確認手順、Knowledge MCP の CLI クライアント、対応表の検証スクリプトを含む |
| Skill | `.kiro/skills/aws-diagrams-ja/` | 日本語ラベルの AWS 構成図（PNG）を作る手順。環境構築・描画スクリプト、共通スタイル、アイコン |
| Workflow | `.kiro/workflows/policy-to-aws-architecture.workflow.json` | 上の2つのスキルを使い、課題抽出 → ソリューション設計（レビューのループ）→ 構成図 → 検証を順に実行する Kiro Workflow |
| MCP 設定 | `.kiro/settings/mcp.json` | AWS Knowledge MCP Server |

使い方は [README](../README.md) にあります。

# MCP の設定と CLI での代替

## Kiro の設定ファイル

- ワークスペース：`.kiro/settings/mcp.json`（Kiro Web はリポジトリ内のこのファイルを読む）
- ユーザー：`~/.kiro/settings/mcp.json`（IDE・CLI のみ）

### AWS Knowledge MCP Server（認証不要。このスキルの必須ツール）

```json
{
  "mcpServers": {
    "aws-knowledge-mcp": {
      "url": "https://knowledge-mcp.global.api.aws"
    }
  }
}
```

主なツール：`aws___search_documentation`、`aws___read_documentation`、`aws___get_regional_availability`、`aws___list_regions`、`aws___retrieve_skill`。

### AWS MCP Server（構築段階。IAM 認証）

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

`uv` と、ローカルの AWS 認証情報が必要です。エージェントの操作を読み取り専用にする IAM ポリシー（AWS MCP Server の IAM 条件キー）を先に用意してください。

### AWS Pricing MCP Server（見積もり段階）

```json
{
  "mcpServers": {
    "awslabs.aws-pricing-mcp-server": {
      "command": "uvx",
      "args": ["awslabs.aws-pricing-mcp-server@latest"],
      "env": {"FASTMCP_LOG_LEVEL": "ERROR", "AWS_PROFILE": "${AWS_PROFILE}", "AWS_REGION": "us-east-1"}
    }
  }
}
```

## MCP が使えないときの CLI（`scripts/aws_knowledge.py`）

| やりたいこと | コマンド |
|---|---|
| ツール一覧 | `python3 aws_knowledge.py tools` |
| ドキュメント検索 | `python3 aws_knowledge.py search "<語>" [--topic current_awareness]` |
| ページを読む | `python3 aws_knowledge.py read <URL> [--start N]` |
| リージョンの提供状況 | `python3 aws_knowledge.py availability ap-northeast-1 ap-northeast-3 --product "<名前>" ...` |
| カタログ全件（名前探し） | `python3 aws_knowledge.py catalog ap-northeast-1 > tokyo.tsv` |
| AWS 公式スキルを探す | `python3 aws_knowledge.py search "<分野>" --topic agent_skills` |
| AWS 公式スキルを読む | `python3 aws_knowledge.py skill <skill_name> [--file references/xxx.md]` |

`availability` のステータス：`isAvailableIn`（提供中）、`isPlannedIn`（予定。時期つき）、`isBeingPlannedIn`（計画中）、`isNotExpandingIn`（提供予定なし）、`isNotAvailableIn`（未提供）。

カタログに名前がないサービス（例：AWS Clean Rooms、AWS Data Exchange、Amazon Polly）は、`search "<サービス名> supported Regions"` で公式のエンドポイント一覧や FAQ を見つけて確かめます。

# 提供終了・新規受付停止の確認

AWS は四半期ごとに「AWS Service Availability Updates」でサービスの提供状況の変更を発表します。設計に使うサービスがこれに入っていないか、毎回確かめます。

## 確認の手順

1. 最新の告知を探します。

   ```bash
   python3 scripts/aws_knowledge.py search "AWS Service Availability Updates" --topic current_awareness
   ```

2. 見つかった告知（`https://aws.amazon.com/about-aws/whats-new/<年>/<月>/aws-service-availability/`）を読みます。

   ```bash
   python3 scripts/aws_knowledge.py read https://aws.amazon.com/about-aws/whats-new/2026/09/aws-service-availability/
   ```

3. 個別サービスは `"<サービス名> end of support"` で検索し、サービスのドキュメントの告知で日付を確かめます。
4. [完全に提供を終えたサービスの一覧](https://docs.aws.amazon.com/general/latest/gr/full_shutdown_services.html)も確認します。
5. 結果を `03_aws-solutions.md` の付録（採用しなかったサービス）に、日付と出典つきで書きます。

## 2026-12-08 時点の一覧（放送分野の設計で該当しやすいもの）

| サービス・機能 | 状況 | 代わり |
|---|---|---|
| AWS Elemental MediaStore | 2025-11-13 に提供終了 | Amazon S3、AWS Elemental MediaPackage |
| Amazon Pinpoint | 2026-10-30 にサポート終了 | AWS End User Messaging（SMS・音声・プッシュ）、Amazon SNS |
| AWS IoT Events | 2026-05-20 にサポート終了 | AWS IoT Core のルール + Lambda / Step Functions |
| AWS IoT Analytics | 2025-12-15 に提供終了 | IoT Core + S3 + Athena 等 |
| AWS IoT SiteWise Monitor | 2025-11-07 から新規受付停止 | Amazon Managed Grafana |
| AWS IoT Greengrass v1 | 2026-10-07 にサポート終了 | AWS IoT Greengrass v2 |
| Amazon Lookout for Equipment | 2026-10-07 にサポート終了 | Amazon SageMaker AI |
| AWS WAF Classic | 2025-09-30 にサポート終了 | AWS WAF（現行版） |
| AWS Snowball Edge（Compute / Storage Optimized） | 2025-11-07 から新規受付停止 | AWS Direct Connect、AWS DataSync 等 |
| Amazon Glacier（ボールト方式の旧サービス） | 2025-11-07 から新規受付停止 | Amazon S3 Glacier ストレージクラス |
| AWS CloudTrail Lake | 2026-05-31 から新規受付停止 | Amazon Security Lake、CloudTrail の証跡 + Athena |
| AWS Audit Manager | 2026-04-30 から新規受付停止 | AWS Security Hub、AWS Config |
| ARC Readiness Check | 2026-04-30 から新規受付停止 | ARC のルーティングコントロール・Region switch |
| Amazon Rekognition ストリーミングイベント・画像のバッチモデレーション | 2026-04-30 から新規受付停止 | Rekognition の他の API、Amazon Bedrock |
| Amazon Comprehend のトピックモデリング・イベント検出・プロンプト安全性分類 | 2026-04-30 から新規受付停止 | Amazon Bedrock |
| AWS App Runner | 2026-04-30 から新規受付停止 | Amazon ECS（Fargate）、Lambda |
| Amazon Kendra / Amazon Q Business | 2026-07-30 から新規受付停止 | Amazon Bedrock Knowledge Bases、AWS Quick |
| Amazon Bedrock Agents（Classic） | 2026-07-30 から新規受付停止 | Amazon Bedrock AgentCore |
| SageMaker AI の A2I・Ground Truth・Clarify・Model Monitor ほか | 2026-07-30 から新規受付停止 | Step Functions での人の承認、他の SageMaker AI 機能 |
| Amazon WorkSpaces Secure Browser | 2026-10-29 から新規受付停止 | — |
| Amazon DevOps Guru | 2027-09-30 にサポート終了予定 | AWS DevOps Agent、Amazon CloudWatch |
| AWS Diagram MCP Server（awslabs） | 非推奨・削除 | スキル `aws-diagrams-ja`、`aws-architecture-diagram` |

出典：AWS Service Availability Updates（[2025-10](https://aws.amazon.com/about-aws/whats-new/2025/10/aws-service-availability/)、[2026-03](https://aws.amazon.com/about-aws/whats-new/2026/03/aws-service-availability/)、[2026-06](https://aws.amazon.com/about-aws/whats-new/2026/06/aws-service-availability/)、[2026-09](https://aws.amazon.com/about-aws/whats-new/2026/09/aws-service-availability/)）、各サービスのドキュメントの告知、[awslabs/mcp の非推奨サーバー一覧](https://github.com/awslabs/mcp/discussions/2615)。

## 名称が変わったもの（2026-12-08 時点）

| 旧名称 | 新名称 |
|---|---|
| Amazon QuickSight / Amazon Quick | AWS Quick（BI 機能は Quick Sight） |
| AWS Security Agent | AWS Continuum（侵入テストは Continuum for penetration testing） |
| Project Kuiper | Amazon Leo（AWS ではなく Amazon の衛星ブロードバンド） |
| Agent SOPs（AWS MCP Server） | Skills |

# 放送分野の対応表（課題パターン → AWS の構成要素）

2026-12-08 時点で確かめた内容です。使う前に SKILL.md の手順4で提供状況を確かめ直してください。リージョンの記載は東京（TYO）・大阪（OSA）です。

## 課題パターン別の構成要素

| 課題パターン | AWS の構成要素 | 確かめた制約・注意 | 参考 |
|---|---|---|---|
| マスター設備の集約化・クラウド化 | MediaConnect Router（切替・分配・リージョン間ルーティング）、EC2 上のパートナー送出ソフト、Direct Connect、MediaConnect Gateway（局内マルチキャスト）、MediaLive Anywhere（SDI・オンプレ符号化） | Router は TYO・OSA とも提供。入出力は1系統50 Mbps まで。AWS CDI は TYO のみ。放送法令の技術基準への適合確認が前提 | [Router](https://aws.amazon.com/mediaconnect/features/router/)、[機能別リージョン](https://docs.aws.amazon.com/mediaconnect/latest/ug/what-is-regions.html) |
| 集約しても編成の自由度を残す | 局ごとに AWS アカウントを分け、送出インスタンスを局が運用。共通部分は共同利用アカウント | アカウント分離と費用按分（Billing Conductor）をセットで | — |
| 取材映像・素材の共同利用 | MediaConnect エンタイトルメント、Router のエンドポイント共有（AWS RAM）、S3 のアカウント間共有 | エンタイトルメントは同一リージョンのみ・CDI フロー不可 | [エンタイトルメント](https://docs.aws.amazon.com/mediaconnect/latest/ug/entitlements.html) |
| 同時配信・見逃し配信 | MediaConnect → MediaLive（STANDARD）→ MediaPackage v2（DRM、タイムシフト最大14日）→ MediaTailor（SSAI）→ CloudFront、VOD は MediaConvert | MediaPackage v2 の前段 CDN はオリジンシールド必須（公式スキル）。ARIB 字幕の取り込み可 | [タイムシフト](https://docs.aws.amazon.com/mediapackage/latest/userguide/time-shifted.html) |
| 自動字幕 | Amazon Transcribe（日本語ストリーミング対応）＋人の確認 | AWS Elemental Inference の Smart Subtitles は日本語非対応、Inference は TYO・OSA で未提供 | [Inference のエンドポイント](https://docs.aws.amazon.com/general/latest/gr/elemental-inference.html) |
| 権利処理・配信不可区間 | DynamoDB の権利情報、Bedrock Data Automation（契約書の抽出）、EventBridge Scheduler、Step Functions、MediaLive スケジュールアクション（スレート差替） | Data Automation は TYO から呼べるが処理は APAC 内で振り分け | [BDA のクロスリージョン](https://docs.aws.amazon.com/bedrock/latest/userguide/bda-cris.html) |
| 小規模中継局・ミニサテのブロードバンド代替 | MediaLive・MediaPackage v2（DRM）・CloudFront（署名付き Cookie）、Cognito と DynamoDB（世帯・エリア台帳） | IP 位置情報はエリア判定に使わず登録住所で判定。総務省作業チームの取りまとめに合わせて要件確定 | [3次取りまとめ（案）概要](https://www.soumu.go.jp/main_content/000973783.pdf) |
| 辺地共聴施設の維持 | MediaConnect から施設ごとに SRT 出力 → 現地の IP 受信機・再変調器（パートナー機器） | 小規模中継局の廃止より先に共聴施設を移す（S2 2-②） | — |
| 光回線がない地域の回線 | Amazon Leo（低軌道衛星ブロードバンド、国内はスカパーJSAT が販売代理） | AWS ではなく Amazon の別サービス。エリア・品質・料金は要確認 | [2026-06-12 発表](https://en.skyperfectjsat.space/en/news/20260612) |
| 中継局・共聴施設の監視 | IoT Greengrass、IoT Core、IoT SiteWise、Managed Grafana、SNS、SageMaker AI | IoT 系・Grafana は OSA で提供予定なし。IoT Events・SiteWise Monitor・Lookout for Equipment は使わない | — |
| 廃局・リパックの判断 | S3、Glue、Athena、AWS Quick、Location Service、AWS Batch（伝搬計算）、Lake Formation（共同利用者間の権限） | AWS Quick・Location Service は OSA で提供予定なし | — |
| 災害時の BCP | 2リージョン（TYO 主・OSA 副）の MediaConnect・MediaLive・MediaPackage、Route 53・ARC、CloudFront のオリジン切替 | ARC Readiness Check は新規受付停止 | 公式スキル `arc-region-switch` |
| 災害情報の自動化 | EventBridge、Lambda、Bedrock、Translate、Polly、Step Functions（人の承認）、SNS / End User Messaging | Lアラートは2026年12月から国が運営。Translate は OSA 提供予定なし。Polly のニューラル音声は TYO のみ | [FMMC のお知らせ](https://www.fmmc.or.jp/commons/) |
| ラジオの IP 配信 | MediaConnect（音声 SRT）、MediaLive の音声のみ HLS、MediaPackage v2、CloudFront | radiko を代替手段と認めるかは制度の判断 | — |
| 非特定視聴データの共同利用 | Kinesis Data Streams、Data Firehose、S3、Lake Formation、Macie、Clean Rooms（差分プライバシー）、Redshift Serverless、AWS Quick、Data Exchange、Entity Resolution | Clean Rooms・Data Exchange は OSA 非提供。SARC のプラクティス ver2.4.1 に沿う | [SARC](https://www.sarc.or.jp/NEWS/hogo/20260105.html) |
| 優先表示（プロミネンス）・レコメンド | Personalize（プロモーション機能）、AppConfig（災害モード）、EventBridge、API Gateway（番組メタデータ・緊急情報 API） | 他社 PF・受信機での優先表示は制度と各社の対応が必要 | [プロモーション](https://docs.aws.amazon.com/personalize/latest/dg/promoting-items.html) |
| 違法アップロード | S3 Vectors、埋め込みモデル、Batch / Lambda、Step Functions、S3 Object Lock、AWS Quick、MediaConvert の NexGuard 電子透かし | Nova Multimodal Embeddings は us-east-1 のみ。国内処理なら Transcribe + Titan Text Embeddings V2（TYO・OSA）。取得は PF の利用規約の範囲 | [Nova MME](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-amazon-amazon-nova-multimodal-embeddings.html) |
| 生成 AI・AI クローラーへの対価還元 | AWS WAF Bot Control（AI アクティビティダッシュボード）、AI トラフィック課金（HTTP 402、Stripe 払い出し）、CloudFront、Data Exchange | 対価の水準は交渉・制度の問題 | [AI トラフィック課金](https://aws.amazon.com/about-aws/whats-new/2026/06/aws-waf-ai-traffic-monetization/) |
| ニュース・アーカイブの AI 活用 | S3・S3 Glacier、Transcribe、Bedrock Data Automation、Knowledge Bases、Guardrails（根拠チェックは日本語対応）、AgentCore、Step Functions、Athena、AWS Quick、MediaConvert、MediaTailor チャネルアセンブリ（FAST） | Automated Reasoning checks は英語のみ・TYO 非対応。生成を国内処理にするなら Japan クロスリージョン推論対応のモデル | [Guardrails の言語](https://docs.aws.amazon.com/bedrock/latest/userguide/guardrails-supported-languages.html) |
| サイバーセキュリティ | Control Tower、Organizations（SCP）、IAM Identity Center、GuardDuty、Inspector、Security Hub、Security Lake、Detective、Security Incident Response、AWS Continuum（侵入テスト）、Network Firewall、Shield Advanced、WAF、Backup（論理エアギャップ保管庫）、Elastic Disaster Recovery | Detective は OSA 提供予定なし、Security Incident Response は OSA 計画中。CloudTrail Lake は使わない | [Continuum](https://aws.amazon.com/about-aws/whats-new/2026/12/continuum-continuous-pentest-ga/) |
| 技術人材の不足 | マネージドサービス、AWS DevOps Agent（障害の一次調査）、CloudWatch、AWS Skill Builder | DevOps Agent は OSA 提供予定なし | [DevOps Agent](https://aws.amazon.com/about-aws/whats-new/2026/03/aws-devops-agent-generally-available/) |

## 国内の事例・関連資料

| 内容 | 出典 |
|---|---|
| フジテレビが国際スポーツ大会のライブ制作を AWS 上で実施（EC2 上のスイッチャー等、MediaConnect、遅延約1.7秒、ネットワーク費用45%減） | [AWS ブログ（2026）](https://aws.amazon.com/jp/blogs/news/fuji-television-lcp-2026/) |
| NHK と民放のミニサテ共同利用（子会社 J-BN が保有・管理） | [NHK 放送文化研究所](https://www.nhk.or.jp/bunken/d/article/monthly/trends/BUNA0000010760020011/)、[J-BN 2026年度事業計画](https://www.nhk.or.jp/kanrenjigyo/houkoku/pdf/jbn-jigyokeikaku.pdf) |
| 小規模中継局等のブロードバンド代替（IP ユニキャスト方式）と権利処理 | [3次取りまとめ（案）概要](https://www.soumu.go.jp/main_content/000973783.pdf)、[権利処理](https://www.soumu.go.jp/main_content/000936117.pdf) |
| 非特定視聴履歴の取扱い | [SARC プラクティス ver2.4.1](https://www.sarc.or.jp/NEWS/hogo/20260105.html) |
| Lアラートの運営主体の変更（2026年12月から国） | [FMMC](https://www.fmmc.or.jp/commons/)、[総務省](https://www.soumu.go.jp/menu_seisaku/ictseisaku/ictriyou/02ryutsu06_03000032.html) |

## 用語

| 用語 | 意味 |
|---|---|
| マスター（マスター設備） | 番組・CM を時刻どおりに切り替えて送出する設備 |
| 親局・中継局・ミニサテ | 送信所の規模の区分。ミニサテは山間地などをカバーする小規模な中継局 |
| 辺地共聴施設 | 電波が届きにくい地域で、共同アンテナで受けて同軸ケーブルで各戸に配る施設 |
| STL / TTL | 局舎から送信所、送信所間で番組を送る回線 |
| リパック | 中継局の廃止などに合わせた周波数の再編 |
| プロミネンス | 公共性の高い放送コンテンツを画面上で優先して表示すること |
| 非特定視聴履歴 | 特定の個人を識別しない視聴履歴（オプトアウト方式で取得するもの） |
| FAST | 広告付き無料のネット上のリニアチャンネル |
| SSAI | サーバー側で配信中に広告を差し込む方式 |

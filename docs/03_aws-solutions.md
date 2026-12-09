# 03 AWS ソリューション一覧

[02 課題一覧](02_issues.md) の課題に対し、AWS で実装・支援できる14のソリューション（SOL-01〜14）をまとめました。構成図は [04 構成図](04_architecture.md) にあります。経営層・企画部門の方は、先に [00 局にとって何が変わるか](00_overview-for-management.md) を読むと全体をつかみやすくなります。

## 前提

- 調査日は 2026-12-08。リージョンでの提供状況は AWS Knowledge MCP Server（`get_regional_availability`、`search_documentation`）と AWS 公式ドキュメントで確認しました（結果は末尾の付録A）。
- AWS 環境の構築と料金の見積もりは行っていません。
- 主系は東京リージョン（ap-northeast-1）、副系は大阪リージョン（ap-northeast-3）とします。大阪で提供されていないサービスを使う部分は「東京のみ」と明記しました。
- パートナー製品（送出ソフト、DRM、電子透かし、現地機器など）が必要な部分と、制度・業界合意が前提になる部分は各項目の「前提・留意点」に書きました。
- 提供終了・新規受付停止になったサービスは使っていません（付録B）。

## 一覧

| ID | ソリューション | 主に対応する課題 | 中核の AWS サービス | 着手目安 | 構成図 |
|---|---|---|---|---|---|
| SOL-01 | 共同利用型クラウドマスター | C-1, C-2, C-3, A-1, L-1, D-2 | MediaConnect（Router）、EC2（パートナー送出ソフト）、Direct Connect、MediaLive Anywhere、MediaConnect Gateway | 段階2〜3 | [cloud-master-switching](04_architecture.md#sol01-cloud-master-switching)<br>[emergency-path](04_architecture.md#sol01-emergency-path)<br>[redundancy-monitoring](04_architecture.md#sol01-redundancy-monitoring) |
| SOL-02 | 映像素材の共有基盤（系列・NHK・新聞社、ヘリ映像） | I-5, I-7, J-1, L-1 | MediaConnect エンタイトルメント、Router エンドポイント共有（RAM）、S3 | 段階1 | [material-sharing](04_architecture.md#sol02-material-sharing) |
| SOL-03 | 災害時 BCP（東京・大阪）と災害情報の自動化 | J-1, J-3, A-1 | MediaConnect/MediaLive/MediaPackage（2リージョン）、Route 53・ARC、EventBridge、Lambda、Bedrock、Translate、Polly、Step Functions | 段階1〜2 | [two-region-live-delivery](04_architecture.md#sol03-two-region-live-delivery)<br>[disaster-info-automation](04_architecture.md#sol03-disaster-info-automation)<br>[aws-outage-fallback](04_architecture.md#sol03-aws-outage-fallback) |
| SOL-04 | ブロードバンド代替配信（家庭直接・共聴の受信点IP化） | A-3, A-2, B-1, B-2 | MediaLive、MediaPackage v2、CloudFront、Cognito、DynamoDB、MediaConnect | 段階2〜3 | [broadband-home-delivery](04_architecture.md#sol04-broadband-home-delivery)<br>[community-antenna-ip](04_architecture.md#sol04-community-antenna-ip) |
| SOL-05 | 中継局・共聴施設の遠隔監視と、廃局・リパック判断のデータ基盤 | A-1〜A-5, B-1, L-2, D-2 | IoT Core、IoT Greengrass、IoT SiteWise、Managed Grafana、SageMaker AI、S3、Glue、Athena、AWS Quick、Location Service、Batch | 段階1 | [relay-monitoring](04_architecture.md#sol05-relay-monitoring)<br>[abolition-planning-data](04_architecture.md#sol05-abolition-planning-data) |
| SOL-06 | ラジオの IP 配信補完 | K-1, K-2, J-1 | MediaConnect、MediaLive（音声のみの HLS）、MediaPackage v2、CloudFront、Polly | 段階2 | [radio-ip-streaming](04_architecture.md#sol06-radio-ip-streaming) |
| SOL-07 | 全番組の同時・見逃し配信基盤（報道から先行） | E-1, E-4, E-6, J-1, J-2 | MediaConnect、MediaLive、MediaPackage v2、MediaTailor、MediaConvert、CloudFront、Transcribe | 段階1〜3 | [live-simulcast](04_architecture.md#sol07-live-simulcast)<br>[vod-catchup](04_architecture.md#sol07-vod-catchup) |
| SOL-08 | 権利情報の共通管理と配信可否の自動制御 | E-2, H-3, E-3 | DynamoDB、Bedrock Data Automation、EventBridge Scheduler、Step Functions、MediaLive スケジュール | 段階2 | [rights-control](04_architecture.md#sol08-rights-control) |
| SOL-09 | レコメンドと公共性コンテンツの優先表示（災害モード） | G-1, F-4, E-4, J-1 | Personalize（プロモーション）、AppConfig、EventBridge、API Gateway | 段階2 | [recommendation-priority](04_architecture.md#sol09-recommendation-priority) |
| SOL-10 | 視聴データの共同利活用基盤 | F-1, F-2, F-3, F-4, E-3 | Kinesis、Data Firehose、S3、Lake Formation、Macie、Clean Rooms、Redshift Serverless、AWS Quick、Data Exchange | 段階1 | [viewing-data-collection](04_architecture.md#sol10-viewing-data-collection)<br>[clean-rooms-sharing](04_architecture.md#sol10-clean-rooms-sharing) |
| SOL-11 | 違法アップロードの検知と電子透かし | H-1, H-3 | S3 Vectors、Bedrock（埋め込みモデル）、Batch/Lambda、Step Functions、S3 Object Lock、AWS Quick、MediaConvert（NexGuard） | 段階1 | [illegal-upload-detection](04_architecture.md#sol11-illegal-upload-detection)<br>[live-forensic-watermark](04_architecture.md#sol11-live-forensic-watermark) |
| SOL-12 | AI クローラー対策と対価還元 | H-2, I-1 | AWS WAF Bot Control（AI アクティビティ、AI トラフィック課金）、CloudFront、Data Exchange | 段階1 | [ai-crawler-monetization](04_architecture.md#sol12-ai-crawler-monetization) |
| SOL-13 | 地域ニュース・アーカイブの AI 活用と制作効率化 | I-1〜I-4, I-6, E-5, E-6, J-2, D-2 | S3・S3 Glacier、Transcribe、Bedrock（Knowledge Bases・Guardrails・Data Automation）、AgentCore、Step Functions、Athena、AWS Quick、MediaConvert、MediaTailor チャネルアセンブリ | 段階2 | [archive-ai-search](04_architecture.md#sol13-archive-ai-search)<br>[clip-distribution](04_architecture.md#sol13-clip-distribution)<br>[media-asset-migration](04_architecture.md#sol13-media-asset-migration) |
| SOL-14 | 共同利用基盤のセキュリティ・ガバナンス・運用自動化 | D-1, D-2, L-1, A-5 | Control Tower、Organizations、IAM Identity Center、GuardDuty、Inspector、Security Hub、Security Lake、AWS Continuum、Backup、DevOps Agent、Billing Conductor | 段階1 | [access-governance](04_architecture.md#sol14-access-governance)<br>[detection-response](04_architecture.md#sol14-detection-response)<br>[ops-recovery](04_architecture.md#sol14-ops-recovery) |

## 着手の順序（2040年に向けた段階案）

局が最初の1年で試す件は、段階1の中でも次の2件に絞るのを勧めます。理由と確かめる点は [00 局にとって何が変わるか](00_overview-for-management.md#4-最初の1年で試す2件) にあります。

- 報道番組の同時配信（SOL-07）
- 中継局1局の遠隔監視（SOL-05）

S2 は中長期ロードマップの必要性（L-2）を挙げています。資料にある期限と優先度から、次の3段階を案として置きました。

| 段階 | 期間の目安 | 主なソリューション | 根拠（資料の記載） |
|---|---|---|---|
| 1 | 2027〜2029年度 | SOL-07（報道の同時配信から）、SOL-10、SOL-05、SOL-14、SOL-02、SOL-11、SOL-12、SOL-03（配信系の2リージョン化） | 報道番組の同時配信は早期に（S2 1-③）。視聴データは短期課題（S1 p.1）。辺地共聴は喫緊の課題（S2 2-③） |
| 2 | 2030〜2034年度 | SOL-01（系列・ブロック単位で順次）、SOL-04（共聴施設・ミニサテから）、SOL-08、SOL-09、SOL-13、SOL-06、SOL-03（災害情報の自動化） | マスター設備のクラウド化は並行して検討する課題（S1 p.1）。中継局・マスターは約15年で更新（S3 p.4） |
| 3 | 2035年度〜2040年代前半 | SOL-01 の全面展開、SOL-04 の対象拡大とリパック、SOL-07 の全番組化 | 2040年までに原則全番組を配信（S2 1-③）。中継局の更新は2040年代前半に集中（S2 1-①） |

## 各ソリューションの詳細

### SOL-01 共同利用型クラウドマスター

対応する課題：C-1、C-2、C-3、A-1、L-1、D-2

構成の要点

1. 系列または地域ブロックで「共同利用基盤アカウント」を持ち、[AWS Elemental MediaConnect Router](https://aws.amazon.com/mediaconnect/features/router/) で局間の映像を切り替え・分配します。Router はクラウドプレイアウト、一次配信、複数リージョンの集中管理を用途に挙げており、2025年11月に一般提供されました（[What's New](https://aws.amazon.com/about-aws/whats-new/2025/11/elemental-mediaconnect-router/)）。
2. 送出（プレイリスト実行、CM 送出、テロップ）は AWS Marketplace 等のパートナー送出ソフトを Amazon EC2 で動かします。送出インスタンスは局ごとに AWS アカウントを分け、ローカル枠・ローカル CM の差し替えは各局が自分で運用します。集約しても編成の自由度を局に残すための分け方です（C-2）。
3. 局舎とは AWS Direct Connect（冗長2回線）で結びます。局内の IP マルチキャスト網は [MediaConnect Gateway](https://docs.aws.amazon.com/mediaconnect/latest/ug/gateway.html)、SDI 入力が残る機器は [MediaLive Anywhere](https://aws.amazon.com/medialive/features/anywhere/)（自社ハードウェアでの符号化をクラウドから管理）でつなぎます。
4. 親局送信所への番組送出は、Direct Connect と閉域網で既存の STL/TTL 接続点へ戻します。
5. 大阪リージョンに予備の送出系を置き、Router のリージョン間ルーティングで切り替えます。
6. 緊急地震速報・緊急警報放送の割込み、時報、緊急時の切替は秒単位で動くため、局内の既存装置に残す前提にします。AWS は通常の番組の送出だけを担い、緊急情報は AWS を通さない経路で扱います（[図](04_architecture.md#sol01-emergency-path)）。SOL-03 の L アラート（文案生成とデスク承認）とは別の経路です。どの機能を局内に残すかは各局の技術部門が決めます。
7. 受信は MediaConnect の[ソース冗長](https://docs.aws.amazon.com/mediaconnect/latest/ug/source-failover.html)（SMPTE 2022-7 に対応）、送出は別の AZ に現用・予備の EC2、符号化は MediaLive の[標準チャンネル](https://docs.aws.amazon.com/medialive/latest/ug/plan-redundancy-mode.html)（2パイプライン）にします。MediaLive は入力断・黒画面・無音を[入力切替の条件](https://docs.aws.amazon.com/medialive/latest/apireference/channels.html)にでき、CloudWatch と SNS で運用担当へ通知します（[図](04_architecture.md#sol01-redundancy-monitoring)）。
8. データ放送・EPG・字幕は放送 TS の中にあります。送出から親局までの間の多重化を、局内に残すか、パートナー送出ソフトで行うかを局ごとに決めます。MediaLive は ARIB 字幕（ARIB STD-B37）を入力・出力の両方で扱えます（[対応形式](https://docs.aws.amazon.com/medialive/latest/ug/general-information-supported-formats.html)）。
9. ローカル CM の差替、配信の広告挿入、権利処理が済んでいない区間の差替は、いずれも運行表（営放）の運行データが起点です。運行データを送出と配信の両方に渡し、同じ運行で放送と配信を動かします（[全体像](04_architecture.md#overview-broadcast-on-aws)）。

前提・留意点

- 放送法令の技術基準（設備の故障・損壊への対策など）にクラウド上の送出設備が適合するかの確認が前提です。
- 遅延は、送出に使うと時報や秒単位の CM 運行に影響するため、実測してから局内に残す機能を決めます。目安は未測定で、測る項目は次のとおりです。局舎と AWS の往復（Direct Connect）、SRT のバッファ、Router の切替、送出ソフトの処理、送信所までの既存回線。参考として、フジテレビの制作事例のクラウド経由の遅延は約1.7秒でした（下記の事例。マスター送出の値ではありません）。
- 送出の EC2 を、送信所までの既存回線の起点に近い場所（局舎、またはデータセンター）の AWS Outposts に置く案もあります。局舎と AWS の往復を減らせる可能性があります。ただし MediaConnect などの Media 系は Outposts で動かせず、映像の受信・切替はリージョン側に残ります。詳細と未確認事項は SOL-03 の「AWS 障害時の最低限の備え」に書きました。
- 送信所までの既存回線を再利用する場合の確認事項は次のとおりです。起点が局舎だと災害時に使えないため局舎の外へ移せるか、既存回線が非 IP なら変換機器が要ること、往復による遅延、回線契約上の変更可否。
- ライブ配信の黒・無音・フリーズ・ラウドネス（ARIB TR-B32）の検知は、MediaLive の入力切替条件（入力断・黒画面・無音）と、パートナーの送出ソフトや測定機器で行う想定です。フリーズ検知と TR-B32 準拠の測定を AWS 単体で満たせるかは確認していません。
- Router の入出力は1系統50 Mbps までです。それを超える素材は MediaConnect の Flow で扱います（AWS 公式スキル [aws-media-services](https://github.com/aws/agent-toolkit-for-aws/tree/main/skills/specialized-skills/media-services-skills/aws-media-services) の記載）。
- 非圧縮伝送（AWS CDI）は東京のみ対応で、大阪は非対応です（[MediaConnect の機能別リージョン](https://docs.aws.amazon.com/mediaconnect/latest/ug/what-is-regions.html)）。
- 参考事例：フジテレビは2026年2月の国際スポーツ大会で、スイッチャー・音声ミキサー・CG を EC2 上で動かし、MediaConnect で映像を回す制作をしました。クラウド経由の遅延は約1.7秒、ネットワーク費用は過去大会比45%減と報告されています（[AWS ブログ](https://aws.amazon.com/jp/blogs/news/fuji-television-lcp-2026/)）。マスター送出ではなく制作の事例です。

### SOL-02 映像素材の共有基盤（系列・NHK・新聞社、ヘリ映像）

対応する課題：I-5、I-7、J-1、L-1

構成の要点

1. 取材ヘリや中継の映像を MediaConnect の Flow に入れ、[エンタイトルメント](https://docs.aws.amazon.com/mediaconnect/latest/ug/entitlements.html)で別の AWS アカウント（ブロック内の他局、NHK、新聞社）に同時に渡します。提供元はいつでも共有を取り消せます。
2. Router を使う構成では、2026年10月に追加された[エンドポイントの登録・共有機能](https://aws.amazon.com/about-aws/whats-new/2026/10/mediaconnect-cross-account-endpoints/)（AWS RAM でアカウント間共有）で接続先を一元管理します。
3. 災害時は系列局からの応援映像も同じ仕組みで受けます（J-1）。素材ファイルは S3 のアカウント間共有で受け渡します。

前提・留意点

- エンタイトルメントは提供元と受け手が同じリージョンにいる必要があり、CDI のフローには使えません。

### SOL-03 災害時 BCP（東京・大阪）と災害情報の自動化

対応する課題：J-1、J-3、A-1

構成の要点

1. MediaConnect・MediaLive・MediaPackage は東京と大阪の両方で提供されています。大阪に待機系を置き、Route 53 と Amazon Application Recovery Controller（ARC）でリージョンを切り替え、CloudFront のオリジン切替で配信を続けます。
2. 公共情報コモンズ（Lアラート）の情報を EventBridge で受け、Lambda がテロップ・L字・アプリ通知の文案を作ります。Bedrock で要約とやさしい日本語の案、Amazon Translate で多言語、Amazon Polly で日本語の自動音声を作ります。
3. 外に出す前に Step Functions でデスクの承認を必ず通します（I-6 の「事実確認が不十分な情報は放送に乗せない」に合わせる）。
4. 承認後、テロップ・L字はマスター（SOL-01）へ、通知は Amazon SNS / AWS End User Messaging でアプリへ、駅前ビジョン等のサイネージへは HLS で出します（J-3）。

前提・留意点

- Lアラートは2026年12月から国が運営しています（[FMMC のお知らせ](https://www.fmmc.or.jp/commons/)）。接続仕様は[総務省のページ](https://www.soumu.go.jp/menu_seisaku/ictseisaku/ictriyou/02ryutsu06_03000032.html)で確認します。
- 大阪リージョンでは Translate を提供する予定がなく、Polly のニューラル音声も東京のみです（[Polly FAQ](https://aws.amazon.com/polly/faqs)）。東京が使えない場合の自動化は、標準音声への切替や手動手順で補います。
- 生成文の処理を国内に限る場合は、Japan クロスリージョン推論（東京・大阪で処理が完結）に対応したモデルを選びます（例：[Claude Sonnet 5.5、2026年12月](https://aws.amazon.com/about-aws/whats-new/2026/12/claude-sonnet-5-5-japan-cris/)）。
- ARC の Readiness Check 機能は新規受付を停止しているため使いません（付録B）。
- 緊急地震速報・緊急警報放送は、L アラートの情報とは別に、秒単位で動く局内の経路で扱います（SOL-01 の[図](04_architecture.md#sol01-emergency-path)）。この節の文案生成とデスク承認の経路には入れません。

#### AWS 障害時の最低限の備え

AWS のサービスやリージョンが止まっても放送を止めないための、最低限の備えです（[図](04_architecture.md#sol03-aws-outage-fallback)）。必ず置くものと、余力があれば置くものに分けました。

| 優先 | 備え | 内容 |
|---|---|---|
| 必須 | 局内の予備送出を残す | 移行が済むまで、局内の既存の送出系を予備として残す。AWS の出力が途絶えたら、局内の割込み・切替装置が入力断を検知して予備へ切り替える。切替の判断を AWS の外に置くことで、AWS の管理 API や監視が使えなくても動く。置き場所は既存設備のままか、AWS Outposts（下記） |
| 必須 | 手動運用の手順と訓練 | 自動化（災害情報の文案生成など）が止まった場合に、局内で手動で出す手順を用意する。切戻しの訓練を定期的に行う（AWS Resilience Hub の[推奨レジリエンステスト](https://aws.amazon.com/jp/about-aws/whats-new/2026/08/aws-resilience-hub/)や AWS Fault Injection Service が使える） |
| 必須 | 回線の冗長 | Direct Connect は別拠点の冗長構成にし、Site-to-Site VPN を予備にする（[AWS の推奨](https://aws.amazon.com/directconnect/resiliency-recommendation/)）。VPN は帯域が小さいため、必要な最小の帯域を先に確認する |
| 推奨 | 東京の障害に備えた大阪の待機系 | 大阪に待機系の受信・送出を置く。常時動かすか、障害時に起動するかは費用と切替時間で決める。切替は、障害時に使えなくなる可能性のある管理操作に頼らず、データプレーンの機能（Route 53 のヘルスチェックによる切替、ARC のルーティングコントロール）を使う（[AWS の設計指針](https://docs.aws.amazon.com/wellarchitected/latest/reliability-pillar/rel_withstand_component_failures_avoid_control_plane.html)） |
| 推奨 | ネット配信の縮退 | CloudFront のオリジンを東京と大阪の2つにする。両方が使えない場合は、別リージョンに置いた案内ページを返す（[カスタムエラーページ](https://aws.amazon.com/blogs/networking-and-content-delivery/improve-your-website-availability-with-amazon-cloudfront/)）。災害情報は、地上波・ラジオを一次の手段とする |
| 推奨 | 設定・素材の複製 | 送出ソフトの設定、運行データ、重要な素材は、S3 のリージョン間レプリケーションと局内のコピーの両方に持つ |

**AWS Outposts は、局内の予備送出の置き場所として使える可能性があります。** 局舎またはデータセンターに Outposts を置き、クラウドと同じパートナーの送出ソフトを EC2 で動かす案です。通常時と障害時で同じソフト・同じ運用になり、切替の訓練もしやすくなります。確認できた点は次のとおりです。
- 東京リージョンでは Outposts と EC2 などが提供されています。大阪は Outposts 本体は提供で、Outposts サーバーと EBS on Outposts は提供予定です（2026-12時点、AWS Knowledge で確認）。
- Outposts 上で動かせるのは EC2、ECS、EKS などの汎用の計算資源です（[リソース一覧](https://docs.aws.amazon.com/outposts/latest/userguide/what-is-outposts.html)）。MediaConnect や MediaLive などの Media 系は動かせません。映像の受信と切替の MediaConnect はリージョン側に残ります。
- 第2世代のラックで LocalBoot（ローカルのインスタンスストアから起動）を使うと、リージョンとの接続が切れても、動いている EC2 が最大30日動き続ける設計です（[ワークロード継続性](https://docs.aws.amazon.com/outposts/latest/network-userguide/workload-continuity.html)。保証ではなく運用上の指針）。接続が切れている間はインスタンスの作成や変更ができません。
- AWS の障害時の予備にするには、局内から Outposts へ直接映像を渡す経路と、局内の装置による切替判断が別に必要です。
- 未確認: 局舎やデータセンターの設置条件（電力・冷却・ネットワーク）、費用、納期、パートナーの送出ソフトが Outposts 上で動作確認されているか。

**VPC Multipath Resilience は、今は使えません。** リージョン間の通信を物理的に別の経路へ複製して、パケット欠損や経路切替の遅れを防ぐ機能です。VPC のリージョン間ピアリング、Transit Gateway のリージョン間ピアリング、Cloud WAN のリージョン間通信が対象で、リージョン間の通信に99.999%の可用性 SLA がつきます（[発表](https://aws.amazon.com/about-aws/whats-new/2026/11/vpc-tgw-cloudwan-99999-sla/)、[機能ページ](https://aws.amazon.com/vpc/features/vpc-multipath-resilience/)）。ただし、提供は米国東部（バージニア北部・オハイオ）、米国西部（北カリフォルニア・オレゴン）、欧州（アイルランド）で、東京・大阪では提供されていません（2026-12時点）。東京と大阪の間の通信には使えないため、提供が始まった時点で、SOL-03 の東京・大阪間（素材のレプリケーション、待機系への番組の受け渡し）に使えるかを評価します。この機能が守るのはリージョン間のバックボーンの通信です。サービスやリージョンそのものの障害と、局舎と AWS の間の回線（Direct Connect）は対象外なので、上の表の備えは別に必要です。

### SOL-04 ブロードバンド代替配信（家庭直接・共聴の受信点IP化）

対応する課題：A-3、A-2、B-1、B-2

構成の要点

1. エリア単位の代替配信チャンネルを MediaConnect → MediaLive → MediaPackage v2（SPEKE 対応 DRM）→ CloudFront で作ります。
2. 視聴できる世帯を限るため、世帯アカウント（Amazon Cognito）と対象エリア・世帯台帳（DynamoDB）を持ち、API Gateway と Lambda が視聴トークン（CloudFront 署名付き Cookie）を発行します。IP アドレスの位置情報ではエリアを正確に判定できないため、登録住所による判定を主にし、CloudFront の地理的制限は国外の遮断に使います。
3. 辺地共聴施設は受信点を IP 化します。MediaConnect から施設ごとに SRT で出し、現地の IP 受信機・再変調器（パートナー機器）で既設の同軸網に流します。データ放送・EPG・字幕を含む放送 TS は作り直さず、そのまま SRT で運びます。小規模中継局を止める前に共聴施設を移せるので、S2 2-② の順序に合います。
4. 光回線がない地域の回線候補として、Amazon の低軌道衛星ブロードバンド Amazon Leo があります。国内ではスカパーJSAT が法人・公共向けの販売代理店契約を結んでいます（[2026-06-12 発表](https://en.skyperfectjsat.space/en/news/20260612)）。AWS ではなく Amazon の別サービスで、提供エリア・品質・料金は確認が必要です。
5. 衛星によるセーフティネット（BS 等）は AWS の対象外として構成図に併記しました（B-2、X-9）。

前提・留意点

- 要件は総務省「小規模中継局等のブロードバンド等による代替に関する作業チーム」の取りまとめ（IP ユニキャスト方式の検討。[3次取りまとめ（案）概要](https://www.soumu.go.jp/main_content/000973783.pdf)）と、[代替に係る権利処理の資料](https://www.soumu.go.jp/main_content/000936117.pdf)に合わせて確定します。
- 品質監視（CloudWatch）と、障害時の連絡手段も代替手段の受容性に関わるため要件に含めます。

### SOL-05 中継局・共聴施設の遠隔監視と、廃局・リパック判断のデータ基盤

対応する課題：A-1、A-2、A-3、A-4、A-5、B-1、L-2、D-2

構成の要点

1. 現地に AWS IoT Greengrass のゲートウェイを置き、送信機・電源・空調・受信レベルを MQTT で AWS IoT Core に送ります。
2. AWS IoT SiteWise で設備モデル（局・設備・部品）と時系列データを管理し、Amazon Managed Grafana で監視画面を作り、しきい値を超えたら Amazon SNS で通知します。故障の予兆は Amazon SageMaker AI のモデルで見ます。
3. 計画用には、設備台帳・保守履歴・更新費の見積、国勢調査の人口・世帯、ブロードバンド整備状況、視聴実態（SOL-10 の集計値）を S3 に集めます。AWS Glue と Amazon Athena で集計し、AWS Quick（Quick Sight）で「廃局候補・代替手段・費用」の比較を、Amazon Location Service で地図を表示します。廃局判断を手探りで行っている状況（A-3）に、比較の材料を出します。
4. 電波伝搬やリパックのシミュレーションは、既存のツールをコンテナにして AWS Batch で並列実行します。
5. NHK・民放・J-BN（NHK 子会社の日本ブロードキャストネットワーク。ミニサテを保有・管理する。[NHK 放送文化研究所](https://www.nhk.or.jp/bunken/d/article/monthly/trends/BUNA0000010760020011/)）の間でデータを共有するときは、AWS Lake Formation で列・行単位に権限を絞ります。

前提・留意点

- IoT Core、IoT SiteWise、Managed Grafana、Location Service、AWS Quick は大阪リージョンで提供予定がありません（付録A）。監視は東京で運用します。
- シミュレーションツールのライセンスがクラウド実行に対応しているかを確認します。

### SOL-06 ラジオの IP 配信補完

対応する課題：K-1、K-2、J-1

構成の要点

1. 演奏所の音声を MediaConnect（SRT）で受け、MediaLive の音声のみの HLS 出力、MediaPackage v2、CloudFront で配信します。radiko 等の配信サービスへの入力と自社アプリへの配信を同じ系統から出します。
2. 夜間・無人時間帯の災害情報は、SOL-03 の Polly 自動音声を MediaLive のスケジュールで差し込みます。
3. 2リージョン構成は SOL-03 と共通にし、ラジオ中継局を廃止する地域での聴取手段として安定性を確保します。

前提・留意点

- radiko を放送の代替手段として認めるかは制度の判断です（X-7）。radiko への入力仕様は radiko 社の定めに従います。

### SOL-07 全番組の同時・見逃し配信基盤（報道から先行）

対応する課題：E-1、E-4、E-6、J-1、J-2

構成の要点

1. ライブ：MediaConnect → MediaLive（STANDARD クラスの2パイプライン冗長、ARIB 字幕の取り込み）→ MediaPackage v2（HLS/DASH、SPEKE による DRM、最大14日の[タイムシフト](https://docs.aws.amazon.com/mediapackage/latest/userguide/time-shifted.html)で追っかけ再生）→ AWS Elemental MediaTailor（サーバーサイド広告挿入）→ CloudFront。
2. 見逃し：ライブからの切り出し、またはファイルから AWS Elemental MediaConvert で配信用ファイルを作ります。
3. 字幕がない番組は Amazon Transcribe（日本語のストリーミングに対応）で自動字幕を作り、人が確認してから公開します。
4. 配信先は TVer 等のプラットフォーム、自社アプリ、コネクテッドTV です。SNS 向けの短尺展開は SOL-13 で扱います。
5. 報道番組の同時配信から始め、権利処理が進んだ番組から順に広げます（SOL-08 と連動）。

前提・留意点

- AWS Elemental Inference（縦型化・自動字幕）は東京・大阪リージョンで提供されておらず（[エンドポイント一覧](https://docs.aws.amazon.com/general/latest/gr/elemental-inference.html)）、Smart Subtitles の対応言語にも日本語はありません（[API リファレンス](https://docs.aws.amazon.com/elemental-inference/latest/APIReference/API_SubtitlingConfig.html)）。現時点では使いません。
- AWS 公式スキル aws-media-services は、MediaPackage v2 から取得するすべての CDN でオリジンシールドを有効にするよう求めています（MediaPackage v2 のマニフェスト要求の上限 1,000 RPS への対策）。
- DRM キーサーバーは SPEKE 対応パートナー、広告判定サーバー（ADS）は既存の広告配信事業者等を使います。
- サーバー側の広告挿入（MediaTailor）は、CM 区間の合図（SCTE-35）が入力に含まれることが条件です。運行データから作った合図を、MediaLive に渡す経路を決めます。MediaLive は入力に含まれる SCTE-35 を通すこと、API などで合図を挿入することができます（[ブログ](https://aws.amazon.com/blogs/media/awse-choosing-aws-live-streaming-solution-for-use-case/)）。
- ARIB 字幕を配信用の字幕形式（WebVTT など）に変換できるかは、実機で確認します。MediaLive は ARIB 字幕を入力・出力で扱えますが、MediaConvert の字幕対応表では ARIB を確認できませんでした（[対応表](https://docs.aws.amazon.com/mediaconvert/latest/ug/captions-support-tables.html)）。見逃し配信用の変換は、字幕を別のファイルに変えて渡す方法も含めて確認します。

### SOL-08 権利情報の共通管理と配信可否の自動制御

対応する課題：E-2、H-3、E-3

構成の要点

1. 番組・区間ごとの権利情報（出演者・音楽・映像素材の配信可否、地域、期間）を共通のデータモデルで DynamoDB に持ちます。複数局で同じスキーマと API（API Gateway）を使えば、業界での標準化（E-2）の受け皿になります。
2. 契約書・許諾書から権利項目の候補を Amazon Bedrock Data Automation で抜き出し、担当者が確定します。
3. EventBridge Scheduler と Step Functions が、配信できない区間を MediaLive のスケジュールアクション（入力切替・静止画）でスレートに差し替え、見逃し配信の公開期間も制御します。同時配信で一部が見られない不満（E-2 の視聴者の声）に対しては、差し替え区間をアプリ側で予告できます。

前提・留意点

- 権利処理の円滑化そのものは業界と制度の合意が中心です。AWS が担うのは記録・照会・自動実行の部分です。
- Bedrock Data Automation は東京から呼び出せますが、処理はアジア太平洋の複数リージョンに振り分けられます（[クロスリージョン推論の説明](https://docs.aws.amazon.com/bedrock/latest/userguide/bda-cris.html)）。契約書のデータ所在の要件を確認してください。

### SOL-09 レコメンドと公共性コンテンツの優先表示（災害モード）

対応する課題：G-1、F-4、E-4、J-1

構成の要点

1. Amazon Personalize で番組のおすすめを出し、[プロモーション機能](https://docs.aws.amazon.com/personalize/latest/dg/promoting-items.html)でおすすめの一定割合を報道・地域情報にします。
2. 災害時は、緊急情報のイベント（EventBridge）で AWS AppConfig の「災害モード」を切り替え、アプリの最上位に災害情報とライブ配信を固定します。
3. 平常時の優先表示は控えめにし、強い優先表示は災害・緊急情報に限ります（S3 p.13 の視聴者意見）。広告配信への利用は分けて設定できるようにし、利用しない選択も残します（F-4）。
4. 他社プラットフォームやテレビ受信機での優先表示（プロミネンス本体）は制度と各社の対応が必要です。放送局側は、番組メタデータと緊急情報を渡す API を API Gateway で用意します。

前提・留意点

- Personalize は大阪リージョンで提供予定がありません。

### SOL-10 視聴データの共同利活用基盤

対応する課題：F-1、F-2、F-3、F-4、E-3

構成の要点

1. 各局のアカウントで、ネット結合テレビの非特定視聴履歴と配信ログを Amazon Kinesis Data Streams と Amazon Data Firehose で受け、オプトアウト済みの端末を除き、項目を最小限にして S3（KMS で暗号化）に保存します。
2. Amazon Macie で個人情報の混入を検査し、Lake Formation で列・行単位の権限をかけます。
3. 系列・県単位の共同分析は [AWS Clean Rooms](https://aws.amazon.com/clean-rooms/faqs/) のコラボレーションで行います。生データは各局のアカウントから出さず、[差分プライバシー](https://docs.aws.amazon.com/clean-rooms/latest/userguide/differential-privacy.html)で個人の寄与をぼかした集計結果だけを共有します。収集・管理の仕組みを共通化することで、局の規模に関係なくかかるコスト（F-1）を分担できます。
4. 民放共通の広告指標は Amazon Redshift Serverless で計算し、AWS Quick で見せ、AWS Data Exchange で広告主・広告会社に提供します（F-2）。
5. 通知・オプトアウトの受付と台帳は API Gateway・Lambda・DynamoDB で作ります（F-3）。同意を得た ID を他社データと突き合わせる場合に限り AWS Entity Resolution を使います。

前提・留意点

- 放送セキュリティセンター（SARC）の「オプトアウト方式で取得する非特定視聴履歴の取扱いに関するプラクティス（ver2.4.1）」（[2026-01-05 公表](https://www.sarc.or.jp/NEWS/hogo/20260105.html)）と個人情報保護法に沿って設計します。
- Clean Rooms・Data Exchange・Entity Resolution は東京で提供、大阪では提供されていません（[Clean Rooms FAQ](https://aws.amazon.com/clean-rooms/faqs/)、[Data Exchange のリージョン](https://docs.aws.amazon.com/data-exchange/latest/userguide/what-is.html)）。

### SOL-11 違法アップロードの検知と電子透かし

対応する課題：H-1、H-3

構成の要点

1. 放送済み番組の映像・音声から Amazon Bedrock の埋め込みモデルでベクトルを作り、Amazon S3 Vectors（東京）に参照データとして保存します。
2. 動画プラットフォームの公開 API で候補動画のメタデータとサムネイルを定期的に取得し（AWS Batch / Lambda）、同じモデルでベクトル化して類似検索します。
3. 類似度の高いものは Step Functions で担当者の確認に回し、確定したものを各プラットフォームに削除申請します。証跡は S3 Object Lock で改ざんできない形で残します。
4. 違法アップロードと広告表示の状況を AWS Quick で報告書にし、広告主・広告会社と共有します（S1 p.10 のブランドセーフティの論点）。
5. 自社配信の番組には MediaConvert の Nagra NexGuard ファイルマーカーで電子透かしを入れ（[API リファレンス](https://docs.aws.amazon.com/mediaconvert/latest/apireference/presets.html)、パートナーのライセンスが必要）、流出元の特定に使います。
6. ライブ配信の流出元の特定には、ファイル向けの透かし（上記）が使えません。MediaLive の[A/B 透かし](https://docs.aws.amazon.com/medialive/latest/ug/feature-ab-watermark.html)（Irdeto が最初の対応事業者）で同じ映像の A・B 2種を作り、MediaPackage と CloudFront で視聴セッションごとに組み合わせを変えます。パートナー（Nagra NexGuard など）の[ライブ向けの方式](https://aws.amazon.com/blogs/media/securing-premium-live-content-with-nagra-nexguard-forensic-watermarking-on-aws/)もあります。提供状況とライセンスは要確認です（[図](04_architecture.md#sol11-live-forensic-watermark)）。

前提・留意点

- 取得は各プラットフォームの利用規約と API の範囲に限ります。
- 映像・音声を直接ベクトル化できる Amazon Nova Multimodal Embeddings は、2026-12時点で商用リージョンではバージニア北部のみの提供です（[モデルカード](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-amazon-amazon-nova-multimodal-embeddings.html)）。構成図では、照合の対象を放送済みの公開番組に限ってバージニア北部で処理する形にしました。処理を国内に限る場合は、Transcribe の文字起こしを Titan Text Embeddings V2（東京・大阪で提供、[モデルカード](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-amazon-titan-text-embeddings-v2.html)）でベクトル化する方式に替えます。この方式は音声のない映像の照合には向きません。

### SOL-12 AI クローラー対策と対価還元

対応する課題：H-2、I-1

構成の要点

1. ニュースサイトとアーカイブ API の前段に CloudFront と AWS WAF Bot Control を置き、[AI アクティビティダッシュボード](https://aws.amazon.com/about-aws/whats-new/2026/02/aws-waf-ai-activity-dashboard/)（650以上の AI ボット・エージェントを識別）でアクセスの実態をつかみます。
2. ボットの種類ごとに許可・拒否・チャレンジを決めます。AWS 公式スキル（waf の AI クローラー対応手順）も、一律ではなく種類ごとに扱うよう求めています。
3. [AWS WAF の AI トラフィック課金](https://aws.amazon.com/about-aws/whats-new/2026/06/aws-waf-ai-traffic-monetization/)で、AI ボット・エージェントに HTTP 402 で価格と利用条件を示し、支払いが確認できたアクセスだけを通します。2026年11月から Stripe 経由で法定通貨での受け取りにも対応しました（[What's New](https://aws.amazon.com/about-aws/whats-new/2026/11/aws-waf-stripe-fiat-payouts/)）。
4. 学習用の一括提供は、AWS Data Exchange で利用条件つきのデータ製品として契約します。

前提・留意点

- 対価の水準と相手方の受け入れは交渉と制度の問題です。AWS が担うのは計測・課金・提供の仕組みです。
- AI トラフィック課金の料金と提供条件は導入前に確認します。

### SOL-13 地域ニュース・アーカイブの AI 活用と制作効率化

対応する課題：I-1、I-2、I-3、I-4、I-6、E-5、E-6、J-2、D-2

構成の要点

1. 取材素材・放送済み番組・原稿を S3 に保存し、利用頻度に応じて S3 Glacier のストレージクラスへ移します。
2. Bedrock Data Automation で映像のチャプター・要約・画面内の文字・IAB 分類を、Transcribe で日本語の文字起こしを作ります。これらのテキストを Titan Text Embeddings V2（東京で処理）でベクトル化し、意味検索用に S3 Vectors / OpenSearch に入れます（I-2）。
3. 記者は Bedrock Knowledge Bases で出典つきの検索と下書きを使います。生成した文章は Bedrock Guardrails の根拠チェック（contextual grounding check。標準ティアで日本語に対応、[言語一覧](https://docs.aws.amazon.com/bedrock/latest/userguide/guardrails-supported-languages.html)）を通し、Step Functions でデスクの承認を必須にします（I-6）。取材支援のエージェントは Bedrock AgentCore で動かします。
4. Athena と AWS Quick で、ニュースの地域差・テーマ別の傾向を分析します（I-2）。
5. 承認された区間を MediaConvert で縦型・短尺のクリップにして SNS・配信に出し（E-6）、Translate で多言語にし、MediaTailor の[チャネルアセンブリ](https://docs.aws.amazon.com/mediatailor/latest/ug/ca-cdn-wflw.html)で地域の FAST チャンネル（広告付き無料のネット上のチャンネル）を作ります（I-1、E-3）。
6. 分析結果とアーカイブは、自治体・地域企業向けの放送外事業にも使えます（I-3）。
7. 既存の LTO・ODA・VTR の資産は、先にファイル化してから S3 へ取り込みます（[図](04_architecture.md#sol13-media-asset-migration)）。ファイルとして読み出せる LTO・ODA は AWS DataSync で転送・照合し、VTR は自社設備またはパートナーでデジタル化してから取り込みます。保存層は、収益化の計画（再利用が見込まれるか）に合わせて、取り出しの早い層か安い層かを選びます。LTO のバックアップソフトの形式のまま移す場合は、Storage Gateway のテープゲートウェイ（仮想テープ）が選択肢になります（[FAQ](https://aws.amazon.com/storagegateway/faqs/)）。Snowball Edge は新規受付を終了しているため使いません（付録B）。

前提・留意点

- Bedrock Guardrails の Automated Reasoning checks は英語のみで東京では提供されていないため使いません（[ドキュメント](https://docs.aws.amazon.com/bedrock/latest/userguide/guardrails-automated-reasoning-checks.html)）。
- 未放送の取材素材を扱うため、データの処理場所に注意します。Bedrock Data Automation はアジア太平洋の複数リージョンで処理されます。文章の生成は Japan クロスリージョン推論に対応したモデルを選ぶと処理が国内で完結します。
- 縦型化・ハイライト生成の AWS Elemental Inference は東京で未提供のため、MediaConvert での切り出しで代替します。
- 局ごとの生成 AI ガイドライン、著作権・肖像権の扱いを運用ルールに含めます。

### SOL-14 共同利用基盤のセキュリティ・ガバナンス・運用自動化

対応する課題：D-1、D-2、L-1、A-5

構成の要点

1. AWS Control Tower のランディングゾーンで、局ごと・用途ごとに AWS アカウントを分けます。Organizations の SCP で禁止事項を強制し、IAM Identity Center で局員と委託先にシングルサインオンと MFA を使わせます。
2. 共有ネットワークは Direct Connect、Transit Gateway（局ごとのルートテーブル）、AWS Network Firewall で作ります。
3. 検知は Amazon GuardDuty、Amazon Inspector、AWS Security Hub、Amazon Security Lake（CloudTrail 等のログ集約）、Amazon Detective で行い、重大な事案は AWS Security Incident Response で対応します。
4. 侵入テストは AWS Continuum（旧 AWS Security Agent）で定期的に行います。2026年12月に継続的な侵入テストと脅威モデリングが一般提供になりました（[What's New](https://aws.amazon.com/about-aws/whats-new/2026/12/continuum-continuous-pentest-ga/)）。フロンティア AI で攻撃が速く・安くなる状況（D-1）に、検査の頻度を上げて対応します。
5. 復旧は AWS Backup の論理エアギャップ保管庫（ランサムウェア対策）と、オンプレミスのサーバー向けの AWS Elastic Disaster Recovery で備えます。
6. 運用は CloudWatch と [AWS DevOps Agent](https://aws.amazon.com/about-aws/whats-new/2026/03/aws-devops-agent-generally-available/)（障害の一次調査）で、少人数の体制を補います（D-2）。
7. 共同利用の費用は AWS Billing Conductor で局ごとに按分します（L-1、A-5）。

前提・留意点

- DevOps Agent は大阪で提供予定がなく、Security Incident Response は大阪で計画中です（付録A）。
- CloudTrail Lake は新規受付を停止しているため、ログは Security Lake と CloudTrail の証跡で保管します（付録B）。

## 課題とソリューションの対応表

| 課題 | ソリューション |
|---|---|
| A-1 中継局・マスターの更新集中 | SOL-01、SOL-03、SOL-05 |
| A-2 条件不利地域の維持費 | SOL-04、SOL-05 |
| A-3 小規模中継局・ミニサテの廃止と代替 | SOL-04、SOL-05 |
| A-4 周波数再編（リパック） | SOL-05（判断材料と計算）。再編そのものは制度 |
| A-5 中継局の共同利用 | SOL-05、SOL-14 |
| B-1 辺地共聴の維持困難 | SOL-04、SOL-05 |
| B-2 衛星セーフティネット | SOL-04（回線の選択肢）。費用負担・役割分担は対象外（X-9） |
| C-1 マスターの集約化・クラウド化 | SOL-01 |
| C-2 編成の自由度 | SOL-01 |
| C-3 IP 化・コンパクト化 | SOL-01 |
| D-1 サイバーセキュリティ | SOL-14 |
| D-2 技術人材 | SOL-14、SOL-01、SOL-05、SOL-13 |
| E-1 2040年までの全番組配信・報道の早期同時配信 | SOL-07 |
| E-2 権利処理 | SOL-08 |
| E-3 マネタイズとコストの乖離 | SOL-10、SOL-13、SOL-08 |
| E-4 ローカル番組の認知度 | SOL-07、SOL-09 |
| E-5 県内の共同制作基盤 | SOL-13、SOL-02 |
| E-6 若年層・SNS への到達 | SOL-07、SOL-13 |
| F-1 業界での非特定視聴データ活用 | SOL-10 |
| F-2 視聴率調査の代替・共通広告指標 | SOL-10 |
| F-3 プライバシー・同意・透明性 | SOL-10 |
| F-4 パーソナライズの許容範囲 | SOL-09、SOL-10 |
| G-1 プロミネンス | SOL-09（自社の配信面と API）。法制化は対象外（X-8） |
| H-1 違法アップロード | SOL-11 |
| H-2 生成 AI からの対価還元 | SOL-12 |
| H-3 フリーライド・著作権 | SOL-11、SOL-08 |
| I-1 新しい収益モデル | SOL-12、SOL-13 |
| I-2 アーカイブとニュース分析 | SOL-13 |
| I-3 放送外事業 | SOL-13 |
| I-4 制作の効率化 | SOL-13 |
| I-5 設備の共同利用・取材の効率化 | SOL-02 |
| I-6 生成 AI の事実確認 | SOL-13、SOL-03 |
| I-7 キー局との連携機会の減少 | SOL-02、SOL-01 |
| J-1 災害時のライフライン | SOL-03、SOL-02、SOL-07、SOL-09 |
| J-2 信頼性の高い情報 | SOL-07、SOL-13 |
| J-3 放送以外の伝達経路 | SOL-03 |
| K-1 radiko 等による補完・代替 | SOL-06 |
| K-2 FM 転換の過渡期の経費 | SOL-06 |
| L-1 協調領域でのコスト軽減 | SOL-01、SOL-02、SOL-14 |
| L-2 中長期ロードマップ | 「着手の順序」の段階案、SOL-05 |
| X-1〜X-9 | 対象外（[02 課題一覧](02_issues.md#aws-の対象外とした事項制度政策経営判断)） |

## 付録A リージョンでの提供状況（2026-12-08 確認）

AWS Knowledge MCP Server の `get_regional_availability`（product）で確認しました。カタログにないサービスは公式ドキュメントのリージョン一覧で確認し、出典を書きました。「予定なし」はカタログの `isNotExpandingIn`、「計画中」は `isBeingPlannedIn` です。

| サービス | 東京 | 大阪 | 備考 |
|---|---|---|---|
| MediaConnect（Router を含む） | ○ | ○ | AWS CDI は東京のみ |
| MediaLive / MediaPackage / MediaTailor / MediaConvert | ○ | ○ | |
| AWS Elemental Inference | × | × | 提供はバージニア北部・オレゴン・ムンバイ・シドニー・アイルランド |
| CloudFront / Route 53 | グローバル | グローバル | |
| Direct Connect / Transit Gateway / ARC / Elastic Disaster Recovery | ○ | ○ | |
| Bedrock / Bedrock Guardrails | ○ | ○ | Automated Reasoning checks は東京・大阪とも非対応 |
| Bedrock AgentCore / Bedrock Data Automation | ○ | 計画中 | Data Automation の処理はアジア太平洋内で振り分け |
| Nova Multimodal Embeddings | × | × | 商用リージョンではバージニア北部のみ |
| Titan Text Embeddings V2 | ○ | ○ | |
| Transcribe / Translate / Rekognition / Personalize | ○ | 予定なし | |
| Polly | ○ | ○ | ニューラル音声は東京のみ |
| S3 Vectors / SageMaker AI / Batch | ○ | ○ | |
| Clean Rooms / Data Exchange | ○ | × | 各サービスのリージョン一覧による |
| Entity Resolution / Location Service | ○ | 予定なし | |
| AWS Quick（Quick Sight） | ○ | 予定なし | |
| IoT Core / IoT Greengrass / IoT SiteWise / Managed Grafana | ○ | 予定なし | |
| Lake Formation / Athena / Redshift / Kinesis Data Streams / Data Firehose | ○ | ○ | |
| Security Hub / GuardDuty / Inspector / Security Lake / Shield / WAF / Network Firewall / Backup / Control Tower | ○ | ○ | |
| Detective | ○ | 予定なし | |
| Security Incident Response | ○ | 計画中 | |
| AWS DevOps Agent | ○ | 予定なし | |
| Step Functions / EventBridge / Lambda / DynamoDB / SNS / AppConfig / Cognito / End User Messaging | ○ | ○ | |

## 付録B 採用しなかったサービス（提供終了・新規受付停止）

| サービス・機能 | 状況 | 代わりに使うもの | 出典 |
|---|---|---|---|
| AWS Elemental MediaStore | 2025-11-13 に提供終了 | S3、MediaPackage | [AWS ブログ](https://aws.amazon.com/blogs/media/support-for-aws-elemental-mediastore-ending-soon/) |
| Amazon Pinpoint | 2026-10-30 にサポート終了（SMS・音声・プッシュは AWS End User Messaging へ） | AWS End User Messaging、SNS | [Pinpoint ドキュメント](https://docs.aws.amazon.com/pinpoint/latest/userguide/migrate.html) |
| AWS IoT Events | 2026-05-20 にサポート終了 | IoT Core のルール + Lambda / Step Functions | [FAQ](https://aws.amazon.com/it/iot-events/faqs/) |
| AWS IoT SiteWise Monitor | 2025-11-07 から新規受付停止 | Amazon Managed Grafana | [2025-10 の発表](https://aws.amazon.com/about-aws/whats-new/2025/10/aws-service-availability/) |
| Amazon Lookout for Equipment | 2026-10-07 にサポート終了 | SageMaker AI | [AWS ブログ](https://aws.amazon.com/blogs/machine-learning/preserve-access-and-explore-alternatives-for-amazon-lookout-for-equipment/) |
| AWS Snowball Edge / Amazon Glacier（ボールト方式の旧サービス） | 新規受付停止 | Direct Connect / S3 Glacier ストレージクラス | 同上 |
| AWS CloudTrail Lake / AWS Audit Manager / ARC Readiness Check / Rekognition ストリーミングイベント | 2026-04-30 以降新規受付停止（CloudTrail Lake は 2026-05-31） | Security Lake・CloudTrail 証跡、Security Hub 等 | [2026-03 の発表](https://aws.amazon.com/about-aws/whats-new/2026/03/aws-service-availability/) |
| Amazon Kendra / Amazon Q Business / Bedrock Agents（Classic） / SageMaker A2I・Ground Truth | 2026-07-30 以降新規受付停止 | Bedrock Knowledge Bases、Bedrock AgentCore、Step Functions での人の承認 | [2026-06 の発表](https://aws.amazon.com/about-aws/whats-new/2026/06/aws-service-availability/) |
| Amazon DevOps Guru | 2027-09-30 にサポート終了予定 | AWS DevOps Agent、CloudWatch | [2026-09 の発表](https://aws.amazon.com/about-aws/whats-new/2026/09/aws-service-availability/) |

再利用するときは、[AWS のサービス提供状況の更新](https://docs.aws.amazon.com/general/latest/gr/service-lifecycle.html)で最新の状況を確認してください（手順は `.kiro/skills/policy-to-aws-solutions/references/lifecycle-watchlist.md`）。

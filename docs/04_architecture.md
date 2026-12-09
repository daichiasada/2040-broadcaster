# 04 構成図

[03 AWS ソリューション一覧](03_aws-solutions.md) の構成を図にしました。図は draw.io 形式（`docs/*.drawio`）で、プレビュー画像（`docs/img/*.png`）を本文に埋め込んでいます。作図ルールはステアリング [`.kiro/steering/drawio-aws-architecture.md`](../.kiro/steering/drawio-aws-architecture.md) に従っています。

ソースは [`diagrams/specs/`](../diagrams/specs/) の Python です。`bash diagrams/build.sh` で draw.io と PNG を作り直し、ステアリングの自動チェックと draw.io の検証も実行します。この文書は `python3 diagrams/gen_architecture_doc.py` で作り直せます。手順は [diagrams/README.md](../diagrams/README.md) にあります。

線の種類は図ごとの凡例を見てください。実線が主な流れ、破線が非同期・制御・補助の流れ、点線が統制ルールの適用です。

| 図 | 内容 | ソリューション |
|---|---|---|
| [放送インフラ on AWS](#overview-broadcast-on-aws) | 放送波とネット配信を同じ基盤から届ける | SOL-01〜14 |
| [共同利用クラウドマスター](#sol01-cloud-master-switching) | 局ごとの送出系で編成し、番組を送信所へ戻す | SOL-01 |
| [緊急情報の経路](#sol01-emergency-path) | 緊急地震速報などは AWS を通さず、局内の装置で番組に割り込ませる | SOL-01 |
| [放送の冗長構成と品質監視](#sol01-redundancy-monitoring) | 受信から送出までを2系統にし、黒画面・無音などを検知して切り替える | SOL-01、SOL-07 |
| [映像素材の共有](#sol02-material-sharing) | ヘリ・中継の映像を、NHK・他局・新聞社と共有する | SOL-02 |
| [AWS 障害時の備え](#sol03-aws-outage-fallback) | AWS の出力が途絶えたら、局内の装置が判断して既存の送出系へ切り替える | SOL-01、SOL-03 |
| [災害情報の自動化](#sol03-disaster-info-automation) | 自治体の災害情報から文案を作り、デスクの承認後にアプリとテロップへ出す | SOL-03 |
| [災害時 BCP](#sol03-two-region-live-delivery) | 局舎が被災しても、副系のリージョンから配信を続ける | SOL-03 |
| [ブロードバンド代替](#sol04-broadband-home-delivery) | 対象エリアの登録世帯だけが見られる代替配信 | SOL-04 |
| [辺地共聴施設](#sol04-community-antenna-ip) | 小規模中継局を止める前に、共聴施設へ番組をIPで届ける | SOL-04 |
| [廃局・リパックの判断](#sol05-abolition-planning-data) | 設備・人口・回線の情報を集め、廃局の候補と費用を比べる | SOL-05 |
| [中継局・共聴施設](#sol05-relay-monitoring) | 現地の設備データを集め、状態の確認と障害の通知を行う | SOL-05 |
| [ラジオのIP配信](#sol06-radio-ip-streaming) | 演奏所の音声をIPで届け、夜間の災害情報は自動音声で補う | SOL-06 |
| [同時配信](#sol07-live-simulcast) | 放送と同時に配信し、広告の差し込みと追っかけ再生にも対応する | SOL-07 |
| [見逃し配信](#sol07-vod-catchup) | 放送済みの番組を変換し、字幕をつけて見逃し配信へ出す | SOL-07 |
| [権利情報の管理](#sol08-rights-control) | 契約書から権利情報を整理し、配信できない区間を自動で差し替える | SOL-08 |
| [おすすめと優先表示](#sol09-recommendation-priority) | 平常時は報道・地域情報を一定の割合で混ぜ、災害時は最上位に出す | SOL-09 |
| [共同分析](#sol10-clean-rooms-sharing) | 系列・県単位で集計結果だけを共有し、民放共通の広告指標にする | SOL-10 |
| [視聴データの収集](#sol10-viewing-data-collection) | 非特定視聴履歴を各局のデータレイクに集め、個人情報を含めない | SOL-10 |
| [違法アップロードの検知](#sol11-illegal-upload-detection) | 自社番組と似た動画を見つけ、人が確認してから削除を申請する | SOL-11 |
| [ライブ配信の電子透かし](#sol11-live-forensic-watermark) | 同じ映像の A/B 2種類を作り、視聴者ごとに組み合わせを変えて流出元を特定する | SOL-11 |
| [AIクローラー対策](#sol12-ai-crawler-monetization) | AIボットのアクセスをエッジで見分け、条件を満たすものだけに提供する | SOL-12 |
| [ニュース・アーカイブ](#sol13-archive-ai-search) | 過去の取材・番組を検索し、根拠チェックとデスク確認を通した文案だけを使う | SOL-13 |
| [短尺クリップと地域チャンネル](#sol13-clip-distribution) | デスクが承認した区間を、SNS向けの短尺と地域チャンネルに展開する | SOL-13 |
| [既存の映像資産の移行](#sol13-media-asset-migration) | テープやディスクの資産をファイル化し、使う頻度に合わせた保存層へ置く | SOL-13 |
| [共同利用基盤](#sol14-access-governance) | 局ごとにアカウントを分け、権限と禁止事項を共通のルールで管理する | SOL-14 |
| [脅威の検知と対応](#sol14-detection-response) | 複数の検知サービスの結果を集め、重大なものを対応窓口へつなぐ | SOL-14 |
| [運用の自動化と復旧](#sol14-ops-recovery) | アラームの一次調査をAIに任せ、局舎のサーバーは復旧用に複製しておく | SOL-14 |

## 放送インフラ on AWS - 全体像
<a id="overview-broadcast-on-aws"></a>

![放送インフラ on AWS - 全体像](img/overview-broadcast-on-aws.png)

draw.io ファイル: [overview-broadcast-on-aws.drawio](overview-broadcast-on-aws.drawio)

放送波とネット配信を同じ基盤から届ける。

流れ：

1. 局舎 → Direct Connect（SRT）
2. 運行表（営放） → MediaLive（運行データ（配信））
3. Direct Connect → MediaConnect（SRT）
4. MediaConnect → EC2 送出（放送用の番組）
5. MediaConnect → MediaLive（配信用の番組）
6. EC2 送出 → 親局・中継局（地上波送出 / 閉域網）
7. MediaLive → MediaPackage（符号化映像）
8. MediaPackage → CloudFront（HLS / DASH）
9. CloudFront → 視聴者（HTTPS）

- 目的: 同じ映像を、放送波（上段）とネット配信（下段）の両方へ届ける全体像。個別の仕組みは各ソリューションの図で説明する。
- 設計判断: 受信と切替を MediaConnect に集め、送出系と配信系を分けて運用する。ローカルCMの差替、配信の広告挿入、権利処理が済んでいない区間の差替は、いずれも運行データが起点になるため、同じ運行表で放送と配信を動かす。
- 対応: SOL-01, SOL-07 ほか

## 共同利用クラウドマスター - 番組送出の切替
<a id="sol01-cloud-master-switching"></a>

![共同利用クラウドマスター - 番組送出の切替](img/sol01-cloud-master-switching.png)

draw.io ファイル: [sol01-cloud-master-switching.drawio](sol01-cloud-master-switching.drawio)

局ごとの送出系で編成し、番組を送信所へ戻す。

流れ：

1. キー局 → Direct Connect（ネット番組）
2. ローカル局スタジオ → Direct Connect（ローカル素材）
3. Direct Connect → MediaConnect Router（SRT（映像））
4. MediaConnect Router → EC2 送出（局A）（局A向け分配）
5. MediaConnect Router → EC2 送出（局B）（局B向け分配）
6. EC2 送出（局A） → Direct Connect（番組出力）
7. EC2 送出（局B） → Direct Connect（番組出力）
8. Direct Connect → 既存回線の起点（局A）（局A分）
9. Direct Connect → 既存回線の起点（局B）（局B分）
10. 既存回線の起点（局A） → 親局送信所（局A）（既存のSTL/TTL）
11. 既存回線の起点（局B） → 親局送信所（局B）（既存のSTL/TTL）

- 目的: 系列・ブロック単位でマスター機能をクラウドに集約し、更新費と運用人員を分担する。
- 設計判断: 送出系は局ごとに分け、ローカル枠・CM差替の自由度を局側に残す。送信所までの既存回線は変えず、Direct Connect でその起点まで戻す。
- 要確認: データ放送・EPG・字幕を含む放送 TS の多重化を、局内に残すか、パートナー送出ソフトで行うかを決める。
- 要確認: 回線の起点が局舎だと災害時に使えないため、局舎の外へ移せるか。既存回線が非IPなら変換機器が要る。往復による遅延と、回線契約上の変更可否も実測・確認する。
- 対応: SOL-01（課題 C-1, C-2, C-3, A-1）

## 緊急情報の経路 - 秒単位の処理は局内に残す
<a id="sol01-emergency-path"></a>

![緊急情報の経路 - 秒単位の処理は局内に残す](img/sol01-emergency-path.png)

draw.io ファイル: [sol01-emergency-path.drawio](sol01-emergency-path.drawio)

緊急地震速報などは AWS を通さず、局内の装置で番組に割り込ませる。

流れ：

1. MediaConnect Router → EC2 送出（番組）
2. EC2 送出 → Direct Connect（番組出力）
3. Direct Connect → 割込み・切替装置（通常の番組）
4. 割込み・切替装置 → 親局送信所（既存回線）
5. 気象庁・配信事業者 → 受信装置（AWS を通らない）
6. 受信装置 → 割込み・切替装置（割込み指示）

- 目的: 緊急地震速報や緊急警報放送を、クラウドの遅延や障害に左右されずに放送へ出す。
- 設計判断: 緊急割込み・時報・緊急時の切替は秒単位で動くため、局内の既存装置に残し、AWS は通常の番組の送出だけを担う。Lアラートの文案生成とデスク承認（SOL-03）とは別の経路にする。
- 要確認: どの機能を局内に残すかは各局の技術部門が決める。放送法令の技術基準への適合も確認する。
- 対応: SOL-01（課題 C-1, A-1, J-1）

## 放送の冗長構成と品質監視 - 現用・予備の2系統
<a id="sol01-redundancy-monitoring"></a>

![放送の冗長構成と品質監視 - 現用・予備の2系統](img/sol01-redundancy-monitoring.png)

draw.io ファイル: [sol01-redundancy-monitoring.drawio](sol01-redundancy-monitoring.drawio)

受信から送出までを2系統にし、黒画面・無音などを検知して切り替える。

流れ：

1. 局舎 → Direct Connect（SRT（2系統））
2. Direct Connect → MediaConnect（SRT）
3. MediaConnect → EC2 送出（現用）（現用）
4. MediaConnect → EC2 送出（予備）（予備）
5. EC2 送出（現用） → MediaLive（配信用の番組）
6. MediaLive → CloudWatch（アラーム）
7. CloudWatch → SNS（警報）
8. SNS → 運用担当（通知）

- 目的: 放送事故につながる故障を、2系統の構成と自動検知で小さく抑える。
- 設計判断: 受信は MediaConnect のソース冗長（SMPTE 2022-7 に対応）、送出は別の AZ の現用・予備、配信用の符号化は MediaLive の標準チャンネル（2系統）にする。MediaLive は入力断・黒画面・無音を入力切替の条件にできる。
- 要確認: フリーズ検知とラウドネス（ARIB TR-B32）の測定は、パートナーの送出ソフトまたは測定機器の機能で行う想定。AWS 単体で足りるかは確認していない。
- 対応: SOL-01, SOL-07（課題 C-1, A-1）

## 映像素材の共有 - 取材映像を他社へ同時に渡す
<a id="sol02-material-sharing"></a>

![映像素材の共有 - 取材映像を他社へ同時に渡す](img/sol02-material-sharing.png)

draw.io ファイル: [sol02-material-sharing.drawio](sol02-material-sharing.drawio)

ヘリ・中継の映像を、NHK・他局・新聞社と共有する。

流れ：

1. 取材ヘリ・中継車 → MediaConnect（SRT）
2. MediaConnect → NHK・他局（エンタイトルメント）
3. MediaConnect → Amazon S3（収録）
4. Amazon S3 → 新聞社・系列局（S3 の共有設定）

- 目的: 取材網の維持費を、系列・地域ブロック・新聞社で分担する。災害時は系列局の応援映像も同じ仕組みで受ける。
- 設計判断: ライブはエンタイトルメントで同時に渡し、取り消しは提供元が制御する。ファイルは S3 の共有で渡す。
- 対応: SOL-02（課題 I-5, I-7, J-1, L-1）

## AWS 障害時の備え - 局内の予備送出へ戻す
<a id="sol03-aws-outage-fallback"></a>

![AWS 障害時の備え - 局内の予備送出へ戻す](img/sol03-aws-outage-fallback.png)

draw.io ファイル: [sol03-aws-outage-fallback.drawio](sol03-aws-outage-fallback.drawio)

AWS の出力が途絶えたら、局内の装置が判断して既存の送出系へ切り替える。

流れ：

1. MediaConnect → EC2 送出（東京）（番組）
2. MediaConnect → MediaConnect（待機系へ）
3. MediaConnect → EC2 送出（大阪）（番組）
4. EC2 送出（東京） → Direct Connect（番組出力）
5. EC2 送出（大阪） → Direct Connect（待機系の出力）
6. Direct Connect → 割込み・切替装置（通常の番組）
7. 局内の予備送出 → 割込み・切替装置（予備の番組）
8. 割込み・切替装置 → 親局送信所（既存回線）

- 目的: AWS のサービスやリージョンが止まっても、放送を止めない最低限の備えを置く。
- 設計判断: 切替の判断は AWS の外（局内の装置）に置く。AWS の管理 API や AWS 内の監視が使えない状況でも切り替わるようにするため。移行が済むまで、局内の既存送出系は予備として残す。
- 要確認: 局内の予備を残す範囲と期間、Outposts の設置条件・費用と、送出ソフトの Outposts 対応、切替までの許容時間（未測定）、大阪の待機系を常時動かすか障害時に起動するか。
- 対応: SOL-03, SOL-01（課題 J-1, A-1, C-1）

## 災害情報の自動化 - 承認後に多経路へ配信
<a id="sol03-disaster-info-automation"></a>

![災害情報の自動化 - 承認後に多経路へ配信](img/sol03-disaster-info-automation.png)

draw.io ファイル: [sol03-disaster-info-automation.drawio](sol03-disaster-info-automation.drawio)

自治体の災害情報から文案を作り、デスクの承認後にアプリとテロップへ出す。

流れ：

1. Lアラート → EventBridge（災害情報（XML））
2. EventBridge → Lambda（受信イベント）
3. Lambda → Bedrock（文案の依頼）
4. Bedrock → Step Functions（生成した文案）
5. Step Functions → SNS（承認後の通知）
6. Step Functions → EC2 送出（承認後の指示）
7. SNS → 視聴者（プッシュ通知）
8. EC2 送出 → 親局・中継局（テロップ付き番組）

- 目的: 災害時に、放送とアプリの両方へ短時間で情報を出す。
- 設計判断: 生成した文案は必ず人が承認してから出す。事実確認が不十分な情報を放送に乗せないため。
- 対応: SOL-03（課題 J-1, J-3, I-6）

## 災害時 BCP - 東京・大阪の配信系統
<a id="sol03-two-region-live-delivery"></a>

![災害時 BCP - 東京・大阪の配信系統](img/sol03-two-region-live-delivery.png)

draw.io ファイル: [sol03-two-region-live-delivery.drawio](sol03-two-region-live-delivery.drawio)

局舎が被災しても、副系のリージョンから配信を続ける。

流れ：

1. 局舎 → mc-tokyo（SRT（主系））
2. 局舎 → mc-osaka（SRT（副系））
3. mp-tokyo → CloudFront（HLS / DASH）
4. mp-osaka → CloudFront（副系オリジン）
5. Recovery Controller → CloudFront（切替の指示）
6. CloudFront → 視聴者（HTTPS）

- 目的: 局舎や東京リージョンが使えない場合でも、ネット配信と送出を止めない。
- 設計判断: 副系は常時待機にして、切替の判断と実行を Recovery Controller に集約する。大阪では使えないサービスがあるため、災害情報の自動化は別図で扱う。
- 対応: SOL-03（課題 J-1, A-1）

## ブロードバンド代替 - 家庭への直接配信
<a id="sol04-broadband-home-delivery"></a>

![ブロードバンド代替 - 家庭への直接配信](img/sol04-broadband-home-delivery.png)

draw.io ファイル: [sol04-broadband-home-delivery.drawio](sol04-broadband-home-delivery.drawio)

対象エリアの登録世帯だけが見られる代替配信。

流れ：

1. 局舎 → MediaConnect（SRT）
2. MediaConnect → MediaLive（SRT）
3. MediaLive → MediaPackage（符号化映像）
4. MediaPackage → CloudFront（HLS / DASH）
5. CloudFront → 家庭のテレビ（光回線 / HTTPS）
6. Cognito → API Gateway（世帯の認証）
7. API Gateway → DynamoDB（エリア照会）
8. API Gateway → CloudFront（視聴トークン）

- 目的: 小規模中継局・ミニサテを止める地域で、光回線の世帯に番組を届ける。
- 設計判断: エリア判定は IP アドレスではなく登録住所で行い、視聴トークンを持つ世帯だけに配信する。
- 対応: SOL-04（課題 A-2, A-3, B-2）

## 辺地共聴施設 - 受信点のIP化
<a id="sol04-community-antenna-ip"></a>

![辺地共聴施設 - 受信点のIP化](img/sol04-community-antenna-ip.png)

draw.io ファイル: [sol04-community-antenna-ip.drawio](sol04-community-antenna-ip.drawio)

小規模中継局を止める前に、共聴施設へ番組をIPで届ける。

流れ：

1. 局舎 → MediaConnect（SRT）
2. MediaConnect → IP受信機・再変調器（SRT（施設ごと））
3. MediaConnect → Amazon Leo（SRT）
4. Amazon Leo → IP受信機・再変調器（衛星回線）
5. IP受信機・再変調器 → 既設の同軸網（RF 再送信）

- 目的: 設備の老朽化と組合員の減少で維持が難しい共聴施設を、受信点だけIP化して延命する。
- 設計判断: 放送の TS（データ放送・EPG・字幕を含む）を作り直さず、そのまま SRT で運ぶ。小規模中継局を廃止する前に、その電波を受けている共聴施設を先に移す。光回線がない場所は衛星回線を候補にする（提供条件は要確認）。
- 対応: SOL-04（課題 B-1, A-3）

## 廃局・リパックの判断 - 比較用のデータ基盤
<a id="sol05-abolition-planning-data"></a>

![廃局・リパックの判断 - 比較用のデータ基盤](img/sol05-abolition-planning-data.png)

draw.io ファイル: [sol05-abolition-planning-data.drawio](sol05-abolition-planning-data.drawio)

設備・人口・回線の情報を集め、廃局の候補と費用を比べる。

流れ：

1. 設備台帳 → Amazon S3（台帳データ）
2. 人口・回線の統計 → Amazon S3（統計データ）
3. Amazon S3 → AWS Glue（取り込み）
4. AWS Glue → Athena（テーブル）
5. Athena → AWS Quick（集計結果）
6. AWS Quick → 技術・経営企画（比較画面）
7. Amazon S3 → AWS Batch（計算の入力）
8. AWS Batch → Athena（計算結果）

- 目的: 廃局やリパックの判断を、NHK・民放・共同利用会社が同じ数字で議論できるようにする。
- 設計判断: 電波伝搬などの計算は既存のツールを Batch で並列に実行し、結果を集計に戻す。
- 対応: SOL-05（課題 A-1〜A-5, L-2）

## 中継局・共聴施設 - 遠隔監視と障害通知
<a id="sol05-relay-monitoring"></a>

![中継局・共聴施設 - 遠隔監視と障害通知](img/sol05-relay-monitoring.png)

draw.io ファイル: [sol05-relay-monitoring.drawio](sol05-relay-monitoring.drawio)

現地の設備データを集め、状態の確認と障害の通知を行う。

流れ：

1. 中継局・ミニサテ → IoT Greengrass（センサー値）
2. 辺地共聴施設 → IoT Greengrass（受信レベル）
3. IoT Greengrass → IoT Core（MQTT）
4. IoT Core → IoT SiteWise（設備データ）
5. IoT SiteWise → Managed Grafana（時系列）
6. IoT SiteWise → SNS（しきい値超過）
7. Managed Grafana → 運用担当（ダッシュボード）
8. SNS → 運用担当（メール・SMS）

- 目的: 現地に出向かなくても設備の状態をつかみ、更新・廃局の判断に使うデータを蓄える。
- 設計判断: 現地にはゲートウェイだけを置き、設備モデルを SiteWise に集約して局間で共通の見方にする。
- 対応: SOL-05（課題 A-1, A-5, B-1, D-2）

## ラジオのIP配信 - 中継局の補完・代替
<a id="sol06-radio-ip-streaming"></a>

![ラジオのIP配信 - 中継局の補完・代替](img/sol06-radio-ip-streaming.png)

draw.io ファイル: [sol06-radio-ip-streaming.drawio](sol06-radio-ip-streaming.drawio)

演奏所の音声をIPで届け、夜間の災害情報は自動音声で補う。

流れ：

1. ラジオ演奏所 → MediaConnect（SRT）
2. MediaConnect → MediaLive（SRT）
3. MediaLive → MediaPackage（HLS 音声）
4. MediaPackage → CloudFront（HLS / DASH）
5. CloudFront → 聴取者（HTTPS）
6. Polly → MediaLive（音声ファイル）

- 目的: ラジオ中継局を廃止する地域でも、IPで放送を聴けるようにする。
- 設計判断: 無人の時間帯でも、承認済みの災害情報を自動音声で差し込める。radiko を代替手段と認めるかは制度側の判断。
- 対応: SOL-06（課題 K-1, K-2, J-1）

## 同時配信 - 放送と同じ番組をネットへ
<a id="sol07-live-simulcast"></a>

![同時配信 - 放送と同じ番組をネットへ](img/sol07-live-simulcast.png)

draw.io ファイル: [sol07-live-simulcast.drawio](sol07-live-simulcast.drawio)

放送と同時に配信し、広告の差し込みと追っかけ再生にも対応する。

流れ：

1. 局舎 → MediaConnect（SRT）
2. MediaConnect → MediaLive（SRT）
3. MediaLive → MediaPackage（映像・CM合図）
4. MediaPackage → MediaTailor（HLS / DASH）
5. MediaTailor → CloudFront（広告入り映像）
6. CloudFront → 視聴者（HTTPS）
7. AWS WAF → CloudFront（保護）

- 目的: 報道番組の同時配信から始め、権利処理が整った番組から順に全番組へ広げる。
- 設計判断: 暗号化と広告の差し込みをサーバー側で行い、アプリ側の実装差を小さくする。広告の差し込みは、運行データから作る CM 区間の合図（SCTE-35）が MediaLive から MediaTailor まで届くことが条件になる。
- 要確認: 放送の ARIB 字幕を配信用の字幕形式（WebVTT など）に変換できるか。MediaLive は ARIB 字幕を入力・出力で扱えるが、配信用への変換は実機で確認する。
- 対応: SOL-07（課題 E-1, E-4, E-6, J-2）

## 見逃し配信 - 放送済み番組を配信用に変換
<a id="sol07-vod-catchup"></a>

![見逃し配信 - 放送済み番組を配信用に変換](img/sol07-vod-catchup.png)

draw.io ファイル: [sol07-vod-catchup.drawio](sol07-vod-catchup.drawio)

放送済みの番組を変換し、字幕をつけて見逃し配信へ出す。

流れ：

1. 局舎 → Amazon S3（ファイル転送）
2. Amazon S3 → MediaConvert（変換の入力）
3. MediaConvert → Amazon S3（配信用映像）
4. Amazon S3 → CloudFront（オリジン）
5. CloudFront → 視聴者（HTTPS）
6. Amazon S3 → Transcribe（音声）
7. Transcribe → Amazon S3（字幕）

- 目的: ライブで配信した番組を、権利が許す期間だけ見逃し配信として提供する。
- 設計判断: 字幕がない番組は自動作成し、公開前に人が確認する。公開期間の制御は権利情報の図（SOL-08）で扱う。
- 対応: SOL-07（課題 E-1, E-2, E-6）

## 権利情報の管理 - 配信可否の自動制御
<a id="sol08-rights-control"></a>

![権利情報の管理 - 配信可否の自動制御](img/sol08-rights-control.png)

draw.io ファイル: [sol08-rights-control.drawio](sol08-rights-control.drawio)

契約書から権利情報を整理し、配信できない区間を自動で差し替える。

流れ：

1. 契約書・許諾書 → Bedrock（文書の入力）
2. Bedrock → DynamoDB（権利項目）
3. DynamoDB → Step Functions（区間の情報）
4. Step Functions → MediaLive（スレート差替）
5. Step Functions → Amazon S3（公開期間）
6. MediaLive → CloudFront（映像）
7. Amazon S3 → CloudFront（配信用ファイル）
8. CloudFront → 視聴者（HTTPS）

- 目的: 権利処理が済んでいない区間を、人手の操作なしに配信から外す。
- 設計判断: 抽出結果は担当者が確定してから台帳に入れる。権利処理の標準化は業界側の検討を前提とし、ここでは記録と自動実行を受け持つ。
- 対応: SOL-08（課題 E-2, E-3, H-3）

## おすすめと優先表示 - 平常時と災害時
<a id="sol09-recommendation-priority"></a>

![おすすめと優先表示 - 平常時と災害時](img/sol09-recommendation-priority.png)

draw.io ファイル: [sol09-recommendation-priority.drawio](sol09-recommendation-priority.drawio)

平常時は報道・地域情報を一定の割合で混ぜ、災害時は最上位に出す。

流れ：

1. Amazon S3 → Personalize（学習データ）
2. Personalize → API Gateway（おすすめ）
3. API Gateway → 視聴者のアプリ（HTTPS）
4. EventBridge → AppConfig（緊急イベント）
5. AppConfig → API Gateway（モード設定）

- 目的: 若年層や配信での接点を保ちながら、災害時に必要な情報を最初に目に入るようにする。
- 設計判断: 平常時の優先表示は控えめにし、強い優先表示は災害・緊急情報に限る。広告配信への視聴データの利用は別に設定でき、利用しない選択も残す。
- 対応: SOL-09（課題 G-1, F-4, E-4, J-1）

## 共同分析 - 生データを出さずに広告指標を作る
<a id="sol10-clean-rooms-sharing"></a>

![共同分析 - 生データを出さずに広告指標を作る](img/sol10-clean-rooms-sharing.png)

draw.io ファイル: [sol10-clean-rooms-sharing.drawio](sol10-clean-rooms-sharing.drawio)

系列・県単位で集計結果だけを共有し、民放共通の広告指標にする。

流れ：

1. Amazon S3 → Lake Formation（データ）
2. Lake Formation → AWS Clean Rooms（共有範囲）
3. 他局のデータ → AWS Clean Rooms（分析に参加）
4. AWS Clean Rooms → Redshift（集計結果）
5. Redshift → AWS Quick（指標）
6. Redshift → Data Exchange（提供用データ）
7. AWS Quick → 広告主・広告会社（閲覧）
8. Data Exchange → 広告主・広告会社（データ購入）

- 目的: 視聴率調査の費用を抑え、地上波の価値をデジタル広告と同じ土俵で示す。
- 設計判断: 各局の生データは自局のアカウントから出さず、Clean Rooms の集計結果だけを共有する。
- 対応: SOL-10（課題 F-1, F-2, E-3）

## 視聴データの収集 - 同意とオプトアウトを前提に
<a id="sol10-viewing-data-collection"></a>

![視聴データの収集 - 同意とオプトアウトを前提に](img/sol10-viewing-data-collection.png)

draw.io ファイル: [sol10-viewing-data-collection.drawio](sol10-viewing-data-collection.drawio)

非特定視聴履歴を各局のデータレイクに集め、個人情報を含めない。

流れ：

1. ネット結合テレビ → Kinesis Data Streams（視聴履歴）
2. 配信アプリ → Kinesis Data Streams（視聴ログ）
3. Kinesis Data Streams → Data Firehose（イベント）
4. DynamoDB → Data Firehose（除外リスト）
5. Data Firehose → Amazon S3（最小化後）
6. Amazon S3 → Lake Formation（データ）
7. Macie → Lake Formation（検査結果）
8. Lake Formation → 各局の分析担当（権限つき参照）

- 目的: 視聴データの収集・管理を共通の仕組みにして、局の規模によらない固定費を分担する。
- 設計判断: 取得前に通知とオプトアウトを受け付け、保存前に除外と項目の最小化を行う。個人情報の混入は Macie で検査する。
- 対応: SOL-10（課題 F-1, F-3, F-4）

## 違法アップロードの検知 - 類似検索と確認
<a id="sol11-illegal-upload-detection"></a>

![違法アップロードの検知 - 類似検索と確認](img/sol11-illegal-upload-detection.png)

draw.io ファイル: [sol11-illegal-upload-detection.drawio](sol11-illegal-upload-detection.drawio)

自社番組と似た動画を見つけ、人が確認してから削除を申請する。

流れ：

1. 動画プラットフォーム → AWS Batch（候補動画）
2. AWS Batch → Bedrock（映像・音声）
3. Bedrock → S3 Vectors（ベクトル）
4. S3 Vectors → Step Functions（類似度）
5. Step Functions → 削除申請（削除申請）
6. Amazon S3 → Bedrock（参照データ）
7. Step Functions → Amazon S3（証跡の保存）

- 目的: 違法アップロードの実態を把握し、削除申請と広告主への報告に使う。
- 設計判断: 類似度だけで自動削除せず、必ず担当者が確認する。取得は各プラットフォームの利用規約と公開APIの範囲に限る。
- 留意: 映像・音声を直接ベクトル化できる Nova Multimodal Embeddings は現在バージニア北部のみ。国内処理にする場合は文字起こしを使う方式に替える。
- 対応: SOL-11（課題 H-1, H-3）

## ライブ配信の電子透かし - 視聴セッションごとに識別
<a id="sol11-live-forensic-watermark"></a>

![ライブ配信の電子透かし - 視聴セッションごとに識別](img/sol11-live-forensic-watermark.png)

draw.io ファイル: [sol11-live-forensic-watermark.drawio](sol11-live-forensic-watermark.drawio)

同じ映像の A/B 2種類を作り、視聴者ごとに組み合わせを変えて流出元を特定する。

流れ：

1. 局舎 → MediaConnect（SRT）
2. MediaConnect → MediaLive（SRT）
3. MediaLive → MediaPackage（A/B 映像）
4. MediaPackage → CloudFront（HLS / DASH）
5. CloudFront → 視聴者（HTTPS）

- 目的: ライブ配信が不正に再配信されたとき、どの視聴セッションから流出したかを特定する。
- 設計判断: ファイル向けの透かし（MediaConvert の NexGuard）はライブに使えないため、MediaLive の A/B 透かしを使う。プレーヤー側の対応は要らない構成にできる。
- 要確認: 透かしの提供事業者のライセンスと、東京・大阪での提供状況。セッションごとの A/B 選択と流出映像の解析はパートナーの機能に依存する。
- 対応: SOL-11（課題 H-1, H-3）

## AIクローラー対策 - 許可・拒否・課金
<a id="sol12-ai-crawler-monetization"></a>

![AIクローラー対策 - 許可・拒否・課金](img/sol12-ai-crawler-monetization.png)

draw.io ファイル: [sol12-ai-crawler-monetization.drawio](sol12-ai-crawler-monetization.drawio)

AIボットのアクセスをエッジで見分け、条件を満たすものだけに提供する。

流れ：

1. 生成AIのクローラー → AWS WAF（AIボットのアクセス）
2. AWS WAF → CloudFront（許可・課金済み）
3. CloudFront → API Gateway（HTTPS）
4. API Gateway → Amazon S3（コンテンツ）
5. 生成AI事業者 → Data Exchange（契約・利用）
6. Data Exchange → Amazon S3（提供データ）

- 目的: ニュースや番組が無断で学習・要約に使われる状況に対し、許可・拒否・課金を選べるようにする。
- 設計判断: ボットの種類ごとに扱いを変える。課金は HTTP 402 で条件を示し、支払いを確認できたアクセスだけを通す。対価の水準は交渉と制度の問題で、ここでは計測と提供の仕組みを受け持つ。
- 対応: SOL-12（課題 H-2, I-1）

## ニュース・アーカイブ - 出典つきの検索と下書き
<a id="sol13-archive-ai-search"></a>

![ニュース・アーカイブ - 出典つきの検索と下書き](img/sol13-archive-ai-search.png)

draw.io ファイル: [sol13-archive-ai-search.drawio](sol13-archive-ai-search.drawio)

過去の取材・番組を検索し、根拠チェックとデスク確認を通した文案だけを使う。

流れ：

1. 取材素材・放送済み番組 → Amazon S3（素材の取り込み）
2. Amazon S3 → Bedrock Data Automation（映像・原稿）
3. Bedrock Data Automation → S3 Vectors（要約・索引）
4. S3 Vectors → Knowledge Bases（検索）
5. Knowledge Bases → Guardrails（下書き）
6. Guardrails → 記者・デスク（根拠つき文案）
7. Amazon S3 → Transcribe（音声）
8. Transcribe → S3 Vectors（文字起こし）

- 目的: 地域の記録を検証できる形で残し、検索・傾向分析・短尺化に使って制作の負担を下げる。
- 設計判断: 生成した文案は出典つきで示し、根拠チェックを通したうえで、最終的に人が確認して使う。社内の生成AIガイドラインに従う。
- 対応: SOL-13（課題 I-2, I-4, I-6, J-2, D-2）

## 短尺クリップと地域チャンネル - 承認済み素材の展開
<a id="sol13-clip-distribution"></a>

![短尺クリップと地域チャンネル - 承認済み素材の展開](img/sol13-clip-distribution.png)

draw.io ファイル: [sol13-clip-distribution.drawio](sol13-clip-distribution.drawio)

デスクが承認した区間を、SNS向けの短尺と地域チャンネルに展開する。

流れ：

1. デスク → Amazon S3（区間の指定）
2. Amazon S3 → MediaConvert（原本）
3. MediaConvert → MediaTailor（番組素材）
4. MediaConvert → Amazon S3（短尺クリップ）
5. MediaTailor → CloudFront（広告入り映像）
6. CloudFront → 視聴者（HTTPS）
7. Amazon S3 → SNS・Podcast（投稿用ファイル）

- 目的: 県外に移った人や若年層との接点を作り、放送外の収益につなげる。
- 設計判断: 切り出す区間は人が決め、承認されたものだけを展開する。縦型化と自動ハイライトの専用サービスは東京で未提供のため、切り出しは MediaConvert で行う。
- 対応: SOL-13（課題 I-1, I-3, E-5, E-6）

## 既存の映像資産の移行 - LTO・ODA・VTR から S3 へ
<a id="sol13-media-asset-migration"></a>

![既存の映像資産の移行 - LTO・ODA・VTR から S3 へ](img/sol13-media-asset-migration.png)

draw.io ファイル: [sol13-media-asset-migration.drawio](sol13-media-asset-migration.drawio)

テープやディスクの資産をファイル化し、使う頻度に合わせた保存層へ置く。

流れ：

1. LTO・ODA → DataSync（読み出し）
2. VTR テープ → DataSync（デジタル化後）
3. DataSync → Amazon S3（取り込み）
4. Amazon S3 → S3 Glacier（ライフサイクル）
5. Amazon S3 → Bedrock Data Automation（索引化）
6. Bedrock Data Automation → S3 Vectors（索引）

- 目的: 地域の記録を、劣化する前にファイル化し、検索と二次利用ができる状態にする。
- 設計判断: VTR は先にデジタル化（自社設備またはパートナー）してから取り込む。保存層は収益化の計画に合わせ、再利用が見込まれるものは取り出しの早い層に置く。
- 要確認: LTO のバックアップソフトの形式のまま移す場合は Storage Gateway のテープゲートウェイが選択肢になる。Snowball Edge は新規受付を終了しているため使わない。
- 対応: SOL-13（課題 I-2, I-4, I-6）

## 共同利用基盤 - アカウント分離とアクセス管理
<a id="sol14-access-governance"></a>

![共同利用基盤 - アカウント分離とアクセス管理](img/sol14-access-governance.png)

draw.io ファイル: [sol14-access-governance.drawio](sol14-access-governance.drawio)

局ごとにアカウントを分け、権限と禁止事項を共通のルールで管理する。

流れ：

1. 局員・委託先 → IAM Identity Center（ログイン）
2. IAM Identity Center → 局別ワークロード（権限つき操作）
3. Control Tower → Organizations（ガードレール）
4. Organizations → 局別ワークロード（禁止事項の適用）

- 目的: 少人数の運用でも、局ごとの権限を間違えず、共通の安全基準を守れるようにする。
- 設計判断: 局ごとにアカウントを分け、費用と権限の境界をそろえる。禁止事項は組織側で強制し、各局のアカウントでは外せないようにする。
- 対応: SOL-14（課題 D-1, D-2, L-1, A-5）

## 脅威の検知と対応 - 検出結果を1か所に集約
<a id="sol14-detection-response"></a>

![脅威の検知と対応 - 検出結果を1か所に集約](img/sol14-detection-response.png)

draw.io ファイル: [sol14-detection-response.drawio](sol14-detection-response.drawio)

複数の検知サービスの結果を集め、重大なものを対応窓口へつなぐ。

流れ：

1. GuardDuty → Security Hub（検知）
2. Inspector → Security Hub（脆弱性）
3. AWS Continuum → Security Hub（侵入テスト結果）
4. Security Hub → Incident Response（重大な検出）
5. Security Hub → Detective（調査の依頼）
6. Incident Response → 運用担当・外部支援（連絡・支援）

- 対応と報告
- 目的: 生成AIの進展で攻撃が速く・安くなる状況に、検査の頻度を上げて備える。
- 設計判断: 検出結果は Security Hub に集め、重大なものだけを対応窓口へ渡す。侵入テストは Continuum で継続的に実施する。
- 対応: SOL-14（課題 D-1, D-2）

## 運用の自動化と復旧 - 少人数でも回る体制
<a id="sol14-ops-recovery"></a>

![運用の自動化と復旧 - 少人数でも回る体制](img/sol14-ops-recovery.png)

draw.io ファイル: [sol14-ops-recovery.drawio](sol14-ops-recovery.drawio)

アラームの一次調査をAIに任せ、局舎のサーバーは復旧用に複製しておく。

流れ：

1. CloudWatch → DevOps Agent（アラーム）
2. DevOps Agent → 運用担当（調査結果）
3. 局舎のサーバー → Elastic Disaster Recovery（継続複製）
4. Elastic Disaster Recovery → EC2（復旧用イメージ）

- 目的: 技術人材が少ない局でも、障害の初動と復旧を回せるようにする。
- 設計判断: 一次調査はAIエージェントに任せ、対処の判断は運用担当が行う。復旧用のサーバーは通常時は起動せず、必要なときに立ち上げる。
- 対応: SOL-14（課題 D-2, A-1）

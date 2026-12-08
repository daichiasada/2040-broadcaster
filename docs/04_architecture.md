# 04 構成図

[03 AWS ソリューション一覧](03_aws-solutions.md) の構成を図にしました。図は Python の `diagrams` パッケージと AWS 公式アーキテクチャアイコン（2026-07-31 版）で描いています。ソースは [`diagrams/src/`](../diagrams/src/)、再生成の手順は [diagrams/README.md](../diagrams/README.md) にあります。

線の色は全図共通です：青＝映像・音声、緑＝データ、紫の破線＝制御・API、灰の点線＝待機系・切替、赤＝緊急情報・セキュリティ。

| 図 | 内容 | ソリューション |
|---|---|---|
| [00](#00-全体像) | 全体像 | SOL-01〜14 |
| [01](#01-共同利用型クラウドマスターと映像素材の共有) | 共同利用型クラウドマスターと映像素材の共有 | SOL-01、SOL-02 |
| [02](#02-災害時の情報ライフラインとラジオのip配信) | 災害時の情報ライフラインとラジオの IP 配信 | SOL-03、SOL-06 |
| [03](#03-ブロードバンド代替配信) | ブロードバンド代替配信 | SOL-04 |
| [04](#04-中継局共聴施設の遠隔監視と廃局判断のデータ基盤) | 中継局・共聴施設の遠隔監視と廃局判断のデータ基盤 | SOL-05 |
| [05](#05-同時見逃し配信と権利情報による配信制御) | 同時・見逃し配信と権利情報による配信制御 | SOL-07、SOL-08 |
| [06](#06-視聴データの共同利活用とレコメンド優先表示) | 視聴データの共同利活用とレコメンド・優先表示 | SOL-09、SOL-10 |
| [07](#07-違法アップロード検知とai対価還元) | 違法アップロード検知と AI からの対価還元 | SOL-11、SOL-12 |
| [08](#08-地域ニュースアーカイブのai活用) | 地域ニュース・アーカイブの AI 活用 | SOL-13 |
| [09](#09-セキュリティガバナンス運用) | セキュリティ・ガバナンス・運用 | SOL-14 |

## 00 全体像

![全体像](../diagrams/out/00_overview.png)

- 局舎・取材現場の映像は、Direct Connect と SRT で AWS の MediaConnect に集まります。
- クラウドマスターの出力は2方向に分かれます。閉域網で親局・中継局へ戻す放送波の経路と、MediaLive → MediaPackage → MediaTailor → CloudFront のネット配信の経路です。
- 辺地共聴施設には MediaConnect から SRT で直接送り（SOL-04）、ブロードバンド代替の家庭とラジオ聴取者には CloudFront から届けます。
- 配信ログは視聴データ基盤（SOL-10）へ、放送した番組はアーカイブと AI 活用（SOL-11、SOL-13）へ流れます。
- 中継局の設備データは IoT Core で集め（SOL-05）、全体を Control Tower と Security Hub で統制します（SOL-14）。

## 01 共同利用型クラウドマスターと映像素材の共有

![共同利用型クラウドマスター](../diagrams/out/01_cloud_master.png)

1. キー局のネット番組とローカル局の自社制作は、Direct Connect 経由で共同利用基盤アカウントの MediaConnect Router に入ります。局内の IP 網は MediaConnect Gateway、SDI の機器は MediaLive Anywhere でつなぎます。
2. Router は番組を局別テナント（局ごとの AWS アカウント）の送出ソフトへ分配します。ローカル枠と CM の差し替えは各局の送出が行うため、集約しても編成は局ごとに決められます（C-2）。
3. 送出の出力は親局送信所と、ネット同時配信（図05）へ出ます。
4. 大阪リージョンの予備送出へは Router のリージョン間ルーティングで切り替えます。
5. 取材ヘリなどの映像は、提供元アカウントの Flow からエンタイトルメントで NHK・他局・新聞社のアカウントに共有します（SOL-02）。

対応課題：C-1、C-2、C-3、A-1、L-1、D-2、I-5、I-7

## 02 災害時の情報ライフラインとラジオのIP配信

![災害時の情報ライフライン](../diagrams/out/02_bcp_disaster_radio.png)

1. 局舎は東京（主系）と大阪（副系）の両方に SRT で送り、両リージョンで同じ配信系統を動かします。Route 53 と ARC がリージョンを切り替え、CloudFront はオリジンを自動で切り替えます。
2. Lアラートの情報は EventBridge から Lambda に渡り、テロップ・L字・通知文の案を作ります。Bedrock が要約、Translate が多言語化、Polly が日本語音声を作ります。
3. Step Functions のデスク承認を通ったものだけが、クラウドマスター（テロップ）、アプリ通知、サイネージに出ます。
4. ラジオは MediaLive の音声のみの HLS で配信し、Polly の音声ファイルを差し込めます（SOL-06）。

対応課題：J-1、J-3、A-1、K-1、K-2、I-6

## 03 ブロードバンド代替配信

![ブロードバンド代替配信](../diagrams/out/03_broadband_substitution.png)

1. クラウドマスターの出力から、エリアごとの代替配信チャンネルを MediaLive と MediaPackage v2（DRM）で作り、CloudFront で光回線（FTTH）経由で家庭に届けます。
2. 家庭の端末は Cognito で世帯としてログインし、API Gateway と Lambda が台帳（DynamoDB）で対象エリアを確かめてから視聴トークンを出します。
3. 辺地共聴施設には MediaConnect から施設ごとに SRT で送り、IP 受信機・再変調器から既設の同軸網で各戸に届けます。
4. 光回線がない場所では Amazon Leo（Amazon の低軌道衛星ブロードバンド）を回線の候補にします。
5. 衛星によるセーフティネットは AWS の対象外として灰色の枠で示しました。

対応課題：A-3、A-2、B-1、B-2

## 04 中継局・共聴施設の遠隔監視と廃局判断のデータ基盤

![遠隔監視とデータ基盤](../diagrams/out/04_relay_monitoring_planning.png)

1. 中継局・ミニサテと共聴施設のデータは、現地の IoT Greengrass から IoT Core と IoT SiteWise に送られます。
2. Managed Grafana で状態を監視し、しきい値を超えたら SNS で通知します。SageMaker AI で故障の予兆を見ます。
3. 設備の時系列データ、台帳・保守費、人口・ブロードバンド整備状況、視聴実態を S3 に集め、Glue と Athena で集計します。
4. AWS Quick で廃局候補と費用を比べ、Location Service で地図に示します。電波伝搬やリパックの計算は AWS Batch で回します。
5. NHK・民放・J-BN の間の共有範囲は Lake Formation で決めます。

対応課題：A-1〜A-5、B-1、L-2、D-2

## 05 同時・見逃し配信と権利情報による配信制御

![同時・見逃し配信](../diagrams/out/05_simulcast_vod_rights.png)

1. ライブは MediaConnect → MediaLive（2パイプライン、ARIB 字幕）→ MediaPackage v2（DRM、最大14日のタイムシフト）→ MediaTailor（広告挿入）→ CloudFront で配信します。前段に WAF と Shield Advanced を置きます。
2. MediaPackage からライブを切り出して見逃し配信用のファイルにし、字幕がなければ Transcribe で自動字幕を作ってから MediaConvert で変換します。
3. 契約書から Bedrock Data Automation で権利項目を抜き出し、DynamoDB の権利情報にします。
4. EventBridge Scheduler と Step Functions が、配信できない区間を MediaLive のスケジュールでスレートに差し替え、見逃し配信の公開期間を制御します（SOL-08）。

対応課題：E-1、E-2、E-4、E-6、J-1、J-2、H-3、E-3

## 06 視聴データの共同利活用とレコメンド・優先表示

![視聴データ](../diagrams/out/06_viewing_data.png)

1. ネット結合テレビと配信アプリの視聴ログは Kinesis Data Streams と Data Firehose を通り、オプトアウト済みの端末を除いて各局の S3 に入ります。
2. Macie が個人情報の混入を検査し、Lake Formation が権限を管理します。
3. 系列・県単位の共同分析は Clean Rooms で行い、集計結果だけを Redshift Serverless の共通広告指標にします。AWS Quick で見せ、Data Exchange で広告主・広告会社に渡します。
4. Personalize はおすすめの一定割合を報道・地域情報にし、緊急時は AppConfig の災害モードでアプリの最上位に災害情報を出します（SOL-09）。

対応課題：F-1〜F-4、E-3、G-1、E-4、J-1

## 07 違法アップロード検知とAI対価還元

![コンテンツ保護](../diagrams/out/07_content_protection.png)

1. 放送済み番組から参照ベクトルを作り、東京の S3 Vectors に入れます。映像・音声のベクトル化に使う Nova Multimodal Embeddings はバージニア北部でしか提供されていないため、照合の対象は放送済みの公開番組に限ります（国内で処理する代替案は 03 の SOL-11 に記載）。配信用の番組には MediaConvert で電子透かしを入れます。
2. 動画プラットフォームの公開 API で取った候補動画を同じモデルでベクトル化して照合し、Step Functions で担当者が確認してから削除申請します。証跡は S3 Object Lock に残し、報告書は AWS Quick で広告主に共有します（SOL-11）。
3. 生成 AI のクローラー・エージェントには AWS WAF が HTTP 402 で価格と条件を示し、支払い済みのアクセスだけを CloudFront 経由でニュース・アーカイブ API に通します。学習用の一括提供は Data Exchange で契約します（SOL-12）。

対応課題：H-1、H-2、H-3、I-1

## 08 地域ニュース・アーカイブのAI活用

![ニュース・アーカイブAI](../diagrams/out/08_newsroom_archive_ai.png)

1. 取材素材・番組・原稿を S3 に保存し、ライフサイクルで S3 Glacier に移します。
2. Bedrock Data Automation（要約・チャプター）と Transcribe（文字起こし）でテキストのメタデータを作り、Titan Text Embeddings V2（東京で処理）で意味検索用のベクトルにします。
3. 記者は Knowledge Bases で出典つきの検索・下書きを使い、Guardrails の根拠チェックとデスク承認（Step Functions）を通ったものだけを使います。
4. メタデータは Athena と AWS Quick でニュースの傾向分析に使い、承認された区間は MediaConvert で短尺クリップ、Translate で多言語、MediaTailor チャネルアセンブリで地域 FAST チャンネルにします。

対応課題：I-1〜I-4、I-6、E-5、E-6、J-2、D-2

## 09 セキュリティ・ガバナンス・運用

![セキュリティと運用](../diagrams/out/09_security_operations.png)

1. Control Tower と Organizations で局ごとにアカウントを分け、SCP で統制します。局員と委託先は IAM Identity Center でログインします。
2. 局舎・送信所とは Direct Connect、Transit Gateway、Network Firewall を通してつながります。配信エッジは Shield Advanced と WAF で守ります。
3. GuardDuty・Inspector・AWS Continuum の検出結果を Security Hub に集め、重大な事案は Security Incident Response で対応します。ログは Security Lake に集め、Detective で調べます。
4. CloudWatch のアラームを DevOps Agent が一次調査し、少人数の運用担当に調査結果と対処案を渡します。バックアップは AWS Backup、オンプレのサーバーは Elastic Disaster Recovery で復旧に備えます。
5. 共同利用の費用は Billing Conductor で局ごとに按分します。

対応課題：D-1、D-2、L-1、A-5

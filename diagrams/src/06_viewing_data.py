"""06 SOL-10 視聴データ共同利活用基盤 / SOL-09 レコメンドと公共性コンテンツの優先表示."""
from awsdiag import alert, aws, control, data, group, new_diagram, res

with new_diagram(
    "SOL-09/10 視聴データの共同利活用と、レコメンド・災害時の優先表示",
    "06_viewing_data",
    subtitle="生データは各局のアカウントから出さず、クリーンルームで集計結果だけを共有。収集・管理コストを系列・県単位で分担する",
):
    with group("データの発生源", "external"):
        ctv = res("client", "ネット結合テレビ\n（非特定視聴履歴）")
        player = res("mobile", "配信アプリ・プレイヤー\n（視聴ログ）")

    with group("AWS 東京リージョン", "region"):
        with group("同意・オプトアウト管理（各局）", "security"):
            api = aws("apigateway", "API Gateway + Lambda\n（通知・オプトアウト受付）")
            consent = aws("dynamodb", "DynamoDB\n（同意・オプトアウト台帳）")
        with group("各局のデータレイク（局ごとにAWSアカウント分離）", "account"):
            kds = aws("kinesis", "Kinesis Data Streams")
            fh = aws("firehose", "Data Firehose\n（オプトアウト除外・\n項目の最小化）")
            s3 = aws("s3", "Amazon S3\n（KMS暗号化）")
            macie = aws("macie", "Amazon Macie\n（個人情報の混入検査）")
            lf = aws("lakeformation", "Lake Formation\n（列・行レベル権限）")
        with group("共同分析（系列・県単位のコラボレーション）", "data"):
            clean = aws("cleanrooms", "AWS Clean Rooms\n（差分プライバシー・\n集計結果のみ出力）")
            rs = aws("redshift", "Redshift Serverless\n（民放共通の広告指標）")
            quick = aws("quick", "AWS Quick\n（指標ダッシュボード）")
            dx = aws("dataexchange", "AWS Data Exchange\n（広告主・広告会社へ提供）")
        with group("レコメンドと優先表示（SOL-09）", "group"):
            pers = aws("personalize", "Amazon Personalize\n（プロモーション機能で\n報道・地域情報を一定割合表示）")
            appcfg = aws("appconfig", "AWS AppConfig\n（災害モードの切替）")
            eb = aws("eventbridge", "EventBridge\n（緊急情報イベント）")

    with group("データの利用者", "external"):
        adv = res("users", "広告主・広告会社")
        app = res("mobile", "視聴者のアプリ画面\n（おすすめ・災害時の最上位表示）")

    ctv >> data("番組・時刻・\n非特定ID") >> kds
    player >> data() >> kds
    kds >> data() >> fh >> data() >> s3
    api >> data() >> consent
    consent >> control("除外リスト", constraint="false") >> fh
    macie >> control("検査", constraint="false") >> s3
    s3 >> data() >> lf >> data() >> clean >> data("集計結果") >> rs >> data() >> quick
    rs >> data() >> dx >> data() >> adv
    s3 >> data("視聴傾向") >> pers >> data() >> app
    eb >> alert("緊急時") >> appcfg >> alert("最上位に表示") >> app

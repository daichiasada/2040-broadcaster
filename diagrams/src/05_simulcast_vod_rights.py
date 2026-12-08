"""05 SOL-07 全番組の同時・見逃し配信 / SOL-08 権利情報の共通管理と配信可否の自動制御."""
from awsdiag import aws, control, data, group, new_diagram, res, video

with new_diagram(
    "SOL-07/08 全番組の同時・見逃し配信と、権利情報による配信可否の自動制御",
    "05_simulcast_vod_rights",
    subtitle="報道の同時配信から始め、2040年までに原則全番組へ。権利処理が済まない区間は自動でスレートに差し替える",
):
    with group("入力", "onprem"):
        src = aws("ec2", "マスター出力\n（SOL-01 / 局舎）")
        contracts = res("documents", "出演・音楽などの\n契約書・許諾情報")

    with group("AWS 東京リージョン", "region"):
        with group("権利情報と配信可否（SOL-08）", "account"):
            bda = aws("bedrock", "Bedrock Data Automation\n（契約書から権利項目を抽出）")
            rights = aws("dynamodb", "DynamoDB\n（番組・区間ごとの権利情報）")
            sched = aws("eventbridge", "EventBridge Scheduler")
            sfn = aws("stepfunctions", "Step Functions\n（スレート差替・公開期間）")
        with group("ライブ（同時配信・追っかけ再生）", "group"):
            mc = aws("mediaconnect", "MediaConnect")
            ml = aws("medialive", "MediaLive\n（2パイプライン・\nARIB字幕変換）")
            mp = aws("mediapackage", "MediaPackage v2\n（HLS/DASH・DRM・\n最大14日のタイムシフト）")
            mt = aws("mediatailor", "MediaTailor\n（サーバーサイド広告挿入）")
        with group("見逃し配信（VOD）", "group"):
            vod_in = aws("s3", "番組ファイル\n（Amazon S3）")
            stt = aws("transcribe", "Transcribe\n（字幕がない番組の\n自動字幕・人が確認）")
            mcv = aws("mediaconvert", "MediaConvert\n（変換・字幕・電子透かし）")
            vod_out = aws("s3", "配信用ファイル\n（Amazon S3）")

    with group("エッジ", "aws"):
        waf = aws("waf", "AWS WAF /\nShield Advanced")
        cf = aws("cloudfront", "CloudFront\n（署名付きURL・国内限定）")

    with group("パートナー", "external"):
        drm = res("servers", "DRMキーサーバー\n（SPEKE 対応）")
        ads = res("servers", "広告判定サーバー\n（ADS）")

    with group("視聴者", "external"):
        viewers = res("mobile", "TVer・自社アプリ\nコネクテッドTV")

    src >> video("SRT") >> mc >> video() >> ml >> video() >> mp >> video() >> mt >> video() >> cf >> video() >> viewers
    waf >> control("保護") >> cf
    mp >> control("鍵取得") >> drm
    mt >> control("広告リクエスト") >> ads
    mp >> video("ハーベスト\n（ライブ→VOD）") >> vod_in
    vod_in >> video() >> stt >> data("字幕") >> mcv
    vod_in >> video() >> mcv >> video() >> vod_out >> video() >> cf
    contracts >> data() >> bda >> data("権利項目") >> rights >> data() >> sched >> control() >> sfn
    sfn >> control("スケジュールアクション\n（入力切替・スレート）") >> ml
    sfn >> control("公開期間の制御", constraint="false") >> vod_out

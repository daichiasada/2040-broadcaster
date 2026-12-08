"""04 SOL-05 中継局・共聴施設の遠隔監視と、廃局・リパック判断のデータ基盤."""
from awsdiag import alert, aws, control, data, group, new_diagram, own, res

with new_diagram(
    "SOL-05 中継局・共聴施設の遠隔監視と、廃局・周波数再編（リパック）判断のデータ基盤",
    "04_relay_monitoring_planning",
    subtitle="設備の状態・保守費・人口・ブロードバンド整備・視聴実態を1か所に集め、局やNHK・J-BNと同じ数字で判断する",
):
    with group("現地設備", "onprem"):
        relay = own("tower", "中継局・ミニサテ\n（送信機・電源・空調）")
        kyocho = own("community-antenna", "辺地共聴施設\n（受信レベル・増幅器）")
        gg = aws("greengrass", "IoT Greengrass\n（現地ゲートウェイ）")

    with group("外部・社内データ", "external"):
        ledger = res("documents", "設備台帳・保守履歴\n・更新費見積")
        stats = res("data-table", "国勢調査人口・世帯\nブロードバンド整備状況")
        viewing = res("data-table", "視聴実態\n（SOL-10 の集計値）")

    with group("AWS 東京リージョン", "region"):
        with group("遠隔監視", "group"):
            iot = aws("iotcore", "AWS IoT Core")
            sw = aws("sitewise", "IoT SiteWise\n（設備モデル・時系列）")
            graf = aws("grafana", "Managed Grafana\n（監視画面）")
            sns = aws("sns", "Amazon SNS\n（障害通知）")
            ml = aws("sagemaker", "SageMaker AI\n（故障予兆モデル）")
        with group("計画データ基盤（共同利用者で共有）", "data"):
            s3 = aws("s3", "Amazon S3\n（データレイク）")
            glue = aws("glue", "AWS Glue\n（カタログ・変換）")
            lf = aws("lakeformation", "Lake Formation\n（NHK・民放・J-BN 間の権限）")
            athena = aws("athena", "Amazon Athena")
            batch = aws("batch", "AWS Batch\n（電波伝搬・リパック\nシミュレーション）")
            quick = aws("quick", "AWS Quick（Quick Sight）\n（廃局候補・費用比較）")
            loc = aws("location", "Amazon Location Service\n（地図表示）")

    planners = res("users", "技術・経営企画\n共同利用会社・自治体")

    relay >> data("MQTT") >> gg
    kyocho >> data() >> gg
    gg >> data() >> iot >> data() >> sw >> data() >> graf
    sw >> alert("しきい値超過") >> sns
    sw >> data() >> ml
    sw >> data("時系列エクスポート") >> s3
    ledger >> data() >> s3
    stats >> data() >> s3
    viewing >> data() >> s3
    s3 >> data() >> glue >> data() >> athena >> data() >> quick
    lf >> control("列・行レベル権限", constraint="false") >> glue
    s3 >> data("入力") >> batch >> data("結果") >> athena
    quick >> data() >> loc
    quick >> data() >> planners
    graf >> data() >> planners

"""00 全体像: 資料の課題に対応する14のソリューションの配置."""
from awsdiag import aws, control, data, group, new_diagram, own, res, video

with new_diagram(
    "2040年に向けた放送インフラ on AWS：全体像",
    "00_overview",
    subtitle="放送政策委員会（2026-11-24）資料の課題に対応する14ソリューション（SOL-01〜14）の配置",
):
    with group("局舎・取材現場（オンプレミス）", "onprem"):
        cam = res("camera", "取材・中継\n（ヘリ映像を含む）")
        studio = res("building", "スタジオ・副調整室\n（IP化した制作設備）")
        gw = aws("Res_AWS-Elemental-MediaConnect_MediaConnect-Gateway",
                 "MediaConnect Gateway /\nMediaLive Anywhere")

    with group("AWS（東京リージョン主系・大阪リージョン副系）", "aws"):
        with group("SOL-01〜03 送出・素材共有・BCP", "group"):
            router = aws("mediaconnect", "MediaConnect\n（Router・素材共有）")
            master = aws("ec2", "クラウドマスター\n（送出SW on EC2）")
        with group("SOL-07〜09 ネット配信", "group"):
            ml = aws("medialive", "MediaLive")
            mp = aws("mediapackage", "MediaPackage v2\n（見逃し・追っかけ）")
            mt = aws("mediatailor", "MediaTailor\n（広告挿入）")
        with group("配信エッジ（SOL-12 AIボット管理）", "group"):
            cf = aws("cloudfront", "CloudFront")
            waf = aws("waf", "AWS WAF\n（AIボット管理・課金）")
        with group("SOL-10 視聴データ", "data"):
            lake = aws("s3", "データレイク\n（S3・Lake Formation）")
            clean = aws("cleanrooms", "AWS Clean Rooms\n（局間の共同分析）")
        with group("SOL-11 権利保護 / SOL-13 ニュース・アーカイブAI", "data"):
            archive = aws("s3-glacier", "番組・素材アーカイブ\n（S3 Glacier）")
            bedrock = aws("bedrock", "Amazon Bedrock\n（検索・要約・切り出し）")
            vectors = aws("s3-vectors", "違法アップロード検知\n（S3 Vectors 類似検索）")
        with group("SOL-05 監視・計画 / SOL-14 共通基盤", "security"):
            iot = aws("iotcore", "AWS IoT Core\n（中継局・共聴の監視）")
            sec = aws("controltower", "Control Tower /\nSecurity Hub")

    with group("放送波・共聴で届ける（SOL-04）", "external"):
        tower = own("tower", "親局・中継局\n（地上波）")
        antenna = own("community-antenna", "辺地共聴施設\n（IP再送信）")

    with group("ネット経由で届ける（SOL-04/06/07）", "external"):
        apps = res("mobile", "TVer・自社アプリ・SNS\n（同時・見逃し配信）")
        home = res("client", "ブロードバンド代替\n（家庭へ直接）")
        radio = res("users", "ラジオ聴取者\n（IP配信）")

    cam >> video("SRT") >> router
    studio >> video() >> gw >> video("Direct Connect") >> router
    router >> video() >> master
    master >> video("閉域網") >> tower
    router >> video("SRT") >> antenna
    master >> video() >> ml >> video() >> mp >> video() >> mt >> video() >> cf
    cf >> video() >> apps
    cf >> video() >> home
    cf >> video() >> radio
    waf >> control("保護") >> cf
    cf >> data("配信ログ") >> lake >> data() >> clean
    mp >> data("番組") >> archive >> data() >> bedrock
    archive >> data("参照データ") >> vectors
    tower >> data("設備データ", constraint="false") >> iot
    sec >> control("統制", constraint="false") >> router

"""01 SOL-01 共同利用型クラウドマスター / SOL-02 映像素材の共有基盤."""
from awsdiag import aws, backup, control, data, group, new_diagram, own, res, video

with new_diagram(
    "SOL-01/02 共同利用型クラウドマスターと映像素材の共有",
    "01_cloud_master",
    subtitle="系列・地域ブロック単位でマスター機能をAWSに集約しつつ、局ごとのテナント分離でローカル編成の自由度を保つ",
):
    with group("キー局・ローカル局（局舎）", "onprem"):
        key = res("building", "キー局\n（ネット番組・CM）")
        studio = res("building", "ローカル局スタジオ\n（自社制作・報道）")
        gw = aws("Res_AWS-Elemental-MediaConnect_MediaConnect-Gateway",
                 "MediaConnect Gateway\n（局内マルチキャスト↔AWS）")
        emla = aws("medialive", "MediaLive Anywhere\n（SDI入力・オンプレ符号化）")

    with group("取材現場・共同取材", "onprem"):
        heli = res("camera", "取材ヘリ（ブロック共同運用）\n・中継車")

    dx = aws("directconnect", "AWS Direct Connect\n（冗長2回線）")

    with group("AWS 東京リージョン（主系）", "region"):
        with group("共同利用基盤アカウント（系列・ブロック共通）", "account"):
            router = aws("mediaconnect", "MediaConnect Router\n（切替・分配・局間ルーティング）")
            assets = aws("s3", "番組・CM素材\n（Amazon S3）")
            watch = aws("cloudwatch", "CloudWatch\n（監視・アラーム）")
        with group("局別テナント（AWSアカウントを局ごとに分離）", "account"):
            po_a = aws("ec2", "ローカル局A 送出\n（パートナー送出SW）\nローカル枠・CM差替")
            po_b = aws("ec2", "ローカル局B 送出\n（パートナー送出SW）\nローカル枠・CM差替")
        with group("素材の提供元アカウント（ヘリ運用局など）", "account"):
            share = aws("mediaconnect", "MediaConnect Flow\n（エンタイトルメントで共有）")

    with group("AWS 大阪リージョン（副系・ウォームスタンバイ）", "region"):
        osaka = aws("mediaconnect", "MediaConnect / EC2\n（予備送出）")

    with group("送信・二次利用", "external"):
        tower = own("tower", "親局送信所\n（STL/TTL 接続点）")
        ott = aws("medialive", "ネット同時配信へ\n（SOL-07）")
        partners = res("users", "NHK・他局・新聞社\n（別AWSアカウント）")

    key >> video("SRT") >> dx
    studio >> video() >> gw >> video() >> dx
    studio >> video("SDI") >> emla >> video() >> dx
    dx >> video() >> router
    router >> video() >> po_a
    router >> video() >> po_b
    assets >> data("素材・プレイリスト") >> po_a
    assets >> data() >> po_b
    po_a >> video("番組出力") >> tower
    po_b >> video() >> tower
    po_a >> video() >> ott
    heli >> video("SRT") >> share >> video("エンタイトルメント /\nエンドポイント共有（RAM）") >> partners
    share >> video() >> router
    router >> backup("リージョン間ルーティング") >> osaka
    osaka >> backup("切替時") >> tower
    watch >> control("監視", constraint="false") >> router

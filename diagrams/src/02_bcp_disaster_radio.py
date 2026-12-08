"""02 SOL-03 災害時BCPと災害情報の自動化 / SOL-06 ラジオのIP配信補完."""
from awsdiag import alert, aws, backup, control, data, group, new_diagram, own, res, video

with new_diagram(
    "SOL-03/06 災害時の情報ライフライン：東京・大阪の2リージョン構成とラジオIP配信",
    "02_bcp_disaster_radio",
    subtitle="局舎が被災しても送出・配信を続け、公共情報コモンズ（L-Alert）等の情報を人の承認つきで素早く多経路に出す",
):
    with group("情報源・局舎", "onprem"):
        lalert = res("alert", "L-Alert（公共情報コモンズ）\n気象・地震・自治体情報")
        studio = res("building", "テレビ・ラジオ局舎\n（演奏所・報道フロア）")

    with group("AWS 東京リージョン（主系）", "region"):
        with group("災害情報の自動化", "group"):
            eb = aws("eventbridge", "EventBridge\n（受信イベント）")
            fn = aws("lambda", "Lambda\n（テロップ・L字・通知文を生成）")
            llm = aws("bedrock", "Bedrock\n（要約・やさしい日本語案）")
            tr = aws("translate", "Translate\n（多言語化）")
            tts = aws("polly", "Polly\n（日本語の自動音声）")
            sf = aws("stepfunctions", "Step Functions\n（デスク承認フロー）")
        with group("送出・配信（主）", "group"):
            mc1 = aws("mediaconnect", "MediaConnect")
            ml1 = aws("medialive", "MediaLive\n（映像 / ラジオ音声HLS）")
            mp1 = aws("mediapackage", "MediaPackage v2")

    with group("AWS 大阪リージョン（副系）", "region"):
        mc2 = aws("mediaconnect", "MediaConnect")
        ml2 = aws("medialive", "MediaLive")
        mp2 = aws("mediapackage", "MediaPackage v2")

    with group("グローバル（DNS・エッジ）", "aws"):
        r53 = aws("route53", "Route 53 / ARC\n（リージョン切替）")
        cf = aws("cloudfront", "CloudFront\n（オリジン自動切替）")

    with group("届け先", "external"):
        master = aws("ec2", "クラウドマスター\n（SOL-01：テロップ・L字）")
        signage = res("client", "駅前ビジョン等\nデジタルサイネージ")
        push = aws("end-user-messaging", "SNS / End User Messaging\n（アプリ通知）")
        listeners = res("mobile", "テレビ・ラジオ配信\n（radiko等・自社アプリ）")
        tower = own("tower", "親局・中継局")

    lalert >> alert("XML・API") >> eb >> alert() >> fn
    fn >> control() >> llm
    fn >> control() >> tr
    fn >> control() >> tts
    fn >> control("承認依頼") >> sf
    sf >> alert("承認後") >> master
    sf >> alert() >> push
    tts >> data("音声ファイル") >> ml1
    studio >> video("SRT") >> mc1 >> video() >> ml1 >> video() >> mp1 >> video() >> cf
    studio >> backup("SRT（副系）") >> mc2 >> backup() >> ml2 >> backup() >> mp2 >> backup("オリジン切替") >> cf
    cf >> video() >> listeners
    cf >> video() >> signage
    master >> video() >> tower
    r53 >> control("名前解決・切替") >> cf

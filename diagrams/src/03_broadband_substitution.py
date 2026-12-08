"""03 SOL-04 ブロードバンド代替配信（家庭直接・共聴ヘッドエンド）とセーフティネット."""
from diagrams.aws.satellite import Satellite

from awsdiag import aws, backup, control, data, group, new_diagram, own, res, video

with new_diagram(
    "SOL-04 小規模中継局・ミニサテ・辺地共聴のブロードバンド代替（IPユニキャスト）",
    "03_broadband_substitution",
    subtitle="対象エリアの登録世帯だけが視聴できる代替配信と、共聴施設の受信点をIP化する経路を同じ基盤で提供する",
):
    src = aws("ec2", "クラウドマスター出力\n（SOL-01）")

    with group("AWS 東京リージョン", "region"):
        with group("代替配信チャンネル（エリア単位）", "group"):
            mc = aws("mediaconnect", "MediaConnect\n（入力・分配）")
            ml = aws("medialive", "MediaLive\n（エリア別チャンネル）")
            mp = aws("mediapackage", "MediaPackage v2\n（DRM：SPEKE）")
        with group("世帯登録・視聴権限", "account"):
            cog = aws("cognito", "Amazon Cognito\n（世帯アカウント）")
            api = aws("apigateway", "API Gateway + Lambda\n（エリア判定・トークン発行）")
            ddb = aws("dynamodb", "DynamoDB\n（対象エリア・世帯台帳）")
        cw = aws("cloudwatch", "CloudWatch\n（品質・障害監視）")

    cf = aws("cloudfront", "CloudFront\n（署名付きCookie・国内限定）")

    with group("対象地域（ブロードバンド整備済み）", "external"):
        home = res("client", "家庭のテレビ・STB\n（代替配信アプリ）")

    with group("辺地共聴施設（受信点のIP化）", "external"):
        head = res("servers", "IP受信機＋再変調器\n（パートナー機器）")
        antenna = own("community-antenna", "既設の同軸網で\n各戸へ配信")

    with group("光回線が届かない地域の回線", "external"):
        leo = Satellite("Amazon Leo（LEO衛星）\n※Amazonのサービス\n国内はスカパーJSAT経由")

    with group("AWS対象外（制度検討中）", "plain"):
        bs = Satellite("衛星による\nセーフティネット")

    src >> video() >> mc >> video() >> ml >> video() >> mp >> video() >> cf
    cf >> video("FTTH") >> home
    # "<<" keeps households on the right while the arrow points to Cognito
    cog << control("ログイン（世帯認証）") << home
    cog >> control() >> api >> data() >> ddb
    api >> control("視聴トークン", constraint="false") >> cf
    mc >> video("SRT（施設ごとの出力）") >> head >> video("RF") >> antenna
    mc >> backup("SRT") >> leo >> backup() >> head
    mp >> data("メトリクス", constraint="false") >> cw
    bs >> backup("衛星受信") >> antenna

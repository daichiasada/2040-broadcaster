"""NN <図の名前>: <この図で伝えたいこと>.

Copy to diagrams/src/NN_name.py, then render with
  bash .kiro/skills/aws-diagrams-ja/scripts/render_diagrams.sh diagrams/src/NN_name.py
"""
from awsdiag import aws, backup, control, data, group, new_diagram, own, res, video

with new_diagram(
    "SOL-xx <図のタイトル>",
    "NN_name",  # output: diagrams/out/NN_name.png
    subtitle="<この図で伝えたい設計判断を1文で>",
):
    # 1. 入力（左端）
    with group("局舎・取材現場（オンプレミス）", "onprem"):
        studio = res("building", "スタジオ")

    # 2. AWS（中央）
    with group("AWS 東京リージョン（主系）", "region"):
        with group("<機能のまとまり>", "group"):
            mc = aws("mediaconnect", "MediaConnect\n（伝送）")
            ml = aws("medialive", "MediaLive\n（符号化）")
            mp = aws("mediapackage", "MediaPackage v2\n（パッケージング）")
        logs = aws("s3", "Amazon S3\n（ログ）")

    with group("AWS 大阪リージョン（副系）", "region"):
        standby = aws("medialive", "MediaLive\n（待機系）")

    cf = aws("cloudfront", "CloudFront")

    # 3. 出口（右端）
    with group("視聴者", "external"):
        viewers = res("mobile", "アプリ・コネクテッドTV")
        tower = own("tower", "送信所")

    # 4. 線：主な流れ → 補助的な線（constraint="false"）の順に書く
    studio >> video("SRT") >> mc >> video() >> ml >> video() >> mp >> video() >> cf >> video() >> viewers
    mc >> backup("切替時") >> standby
    ml >> video("閉域網") >> tower
    mp >> data("ログ") >> logs
    # 右から左へ戻る矢印は "<<" で書く（矢印は cf を向き、viewers は右側のまま）
    cf << control("ログイン") << viewers
    # 緊急情報・セキュリティの検知は alert() を使う（例：sns >> alert("通知") >> ops）

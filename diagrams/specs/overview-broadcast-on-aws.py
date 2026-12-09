"""全体像: 放送波とネット配信の2つの流れ（ステークホルダー向け）."""
from drawio_builder import Diagram

d = Diagram(
    "overview-broadcast-on-aws",
    "放送インフラ on AWS - 全体像",
    "放送波とネット配信を同じ基盤から届ける",
    region_labels={"tokyo": "Region: 東京"},
    cloud_label="AWS Cloud（共同利用基盤アカウント）",
    vpc_labels={"vpc:tokyo:playout": "VPC: 送出"},
    legend={"solid": "実線: 番組映像の流れ"},
)
d.node("station", "servers", "局舎", "キー局・ローカル局", col=0, row=0, scope="office")
d.node("traffic", "servers", "運行表（営放）", "CM・番組の運行データ", col=0, row=1, scope="office")
d.node("direct-connect", "direct_connect", "Direct Connect", "閉域接続", col=1, row=0, scope="global")
d.node("router", "elemental_mediaconnect", "MediaConnect", "受信・切替", col=2, row=0, scope="region:tokyo")
d.node("playout", "ec2", "EC2 送出", "クラウドマスター", col=3, row=0, scope="vpc:tokyo:playout")
d.node("medialive", "elemental_medialive", "MediaLive", "符号化", col=3, row=1, scope="region:tokyo")
d.node("mediapackage", "elemental_mediapackage", "MediaPackage", "配信形式への変換", col=4, row=1, scope="region:tokyo")
d.node("cloudfront", "cloudfront", "CloudFront", "配信", col=5, row=1, scope="global")
d.node("tower", "office_building", "親局・中継局", "地上波送信", col=6, row=0, scope="right")
d.node("viewers", "mobile_client", "視聴者", "アプリ・コネクテッドTV", col=6, row=1, scope="right")

d.edge("station", "direct-connect", "SRT")
d.edge("traffic", "medialive", "運行データ（配信）")
d.edge("direct-connect", "router", "SRT")
d.edge("router", "playout", "放送用の番組")
d.edge("router", "medialive", "配信用の番組")
d.edge("playout", "tower", "地上波送出 / 閉域網")
d.edge("medialive", "mediapackage", "符号化映像")
d.edge("mediapackage", "cloudfront", "HLS / DASH")
d.edge("cloudfront", "viewers", "HTTPS")
d.note([
    "目的: 同じ映像を、放送波（上段）とネット配信（下段）の両方へ届ける全体像。個別の仕組みは各ソリューションの図で説明する。",
    "設計判断: 受信と切替を MediaConnect に集め、送出系と配信系を分けて運用する。ローカルCMの差替、配信の広告挿入、権利処理が済んでいない区間の差替は、いずれも運行データが起点になるため、同じ運行表で放送と配信を動かす。",
    "対応: SOL-01, SOL-07 ほか / 更新: 2026-12-08",
])
d.write("docs/overview-broadcast-on-aws.drawio")

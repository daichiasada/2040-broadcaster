"""SOL-03 災害時 BCP: 東京・大阪の2リージョンで配信を続ける."""
from drawio_builder import Diagram

d = Diagram(
    "sol03-two-region-live-delivery",
    "災害時 BCP - 東京・大阪の配信系統",
    "局舎が被災しても、副系のリージョンから配信を続ける",
    region_labels={"tokyo": "Region: 東京（主系）", "osaka": "Region: 大阪（副系）"},
    legend={"solid": "実線: 主系の映像", "dashed": "破線: 副系（待機）の映像", "dotted": "点線: 切替の制御"},
)
d.node("station", "servers", "局舎", "演奏所・報道フロア", col=0, row=0, scope="office")
for key, row, label in (("tokyo", 0, "主系"), ("osaka", 2, "副系")):
    d.node(f"mc-{key}", "elemental_mediaconnect", "MediaConnect", label, col=1, row=row, scope=f"region:{key}")
    d.node(f"ml-{key}", "elemental_medialive", "MediaLive", "符号化", col=2, row=row, scope=f"region:{key}")
    d.node(f"mp-{key}", "elemental_mediapackage", "MediaPackage", "配信形式への変換", col=3, row=row, scope=f"region:{key}")
d.node("arc", "application_recovery_controller", "Recovery Controller", "リージョン切替", col=3, row=-1.3, scope="global")
d.node("cloudfront", "cloudfront", "CloudFront", "オリジン切替", col=4, row=0, scope="global")
d.node("viewers", "mobile_client", "視聴者", "アプリ・コネクテッドTV", col=5, row=0, scope="right")

d.edge("station", "mc-tokyo", "SRT（主系）")
d.edge("station", "mc-osaka", "SRT（副系）", style="dashed")
for key, st in (("tokyo", "solid"), ("osaka", "dashed")):
    d.edge(f"mc-{key}", f"ml-{key}", "SRT", style=st)
    d.edge(f"ml-{key}", f"mp-{key}", "符号化映像", style=st)
d.edge("mp-tokyo", "cloudfront", "HLS / DASH")
d.edge("mp-osaka", "cloudfront", "副系オリジン", style="dashed")
d.edge("arc", "cloudfront", "切替の指示", style="dotted")
d.edge("cloudfront", "viewers", "HTTPS")
d.note([
    "目的: 局舎や東京リージョンが使えない場合でも、ネット配信と送出を止めない。",
    "設計判断: 副系は常時待機にして、切替の判断と実行を Recovery Controller に集約する。大阪では使えないサービスがあるため、災害情報の自動化は別図で扱う。",
    "対応: SOL-03（課題 J-1, A-1） / 更新: 2026-12-08",
])
d.write("docs/sol03-two-region-live-delivery.drawio")

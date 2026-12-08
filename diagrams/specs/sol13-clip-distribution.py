"""SOL-13 承認済み区間の短尺化と地域FASTチャンネル."""
from drawio_builder import Diagram

d = Diagram(
    "sol13-clip-distribution",
    "短尺クリップと地域チャンネル - 承認済み素材の展開",
    "デスクが承認した区間を、SNS向けの短尺と地域チャンネルに展開する",
    region_labels={"tokyo": "Region: 東京"},
    legend={"solid": "実線: 番組・クリップの流れ"},
)
d.node("desk", "users", "デスク", "承認した区間の指定", col=0, row=0, scope="office")
d.node("s3", "s3", "Amazon S3", "アーカイブ", col=1, row=0, scope="region:tokyo")
d.node("mediaconvert", "elemental_mediaconvert", "MediaConvert", "切り出し・縦型化", col=2, row=0, scope="region:tokyo")
d.node("mediatailor", "elemental_mediatailor", "MediaTailor", "地域チャンネル・広告", col=3, row=0, scope="region:tokyo")
d.node("clips", "s3", "Amazon S3", "短尺クリップ", col=3, row=1, scope="region:tokyo")
d.node("cloudfront", "cloudfront", "CloudFront", "配信", col=4, row=0, scope="global")
d.node("viewers", "mobile_client", "視聴者", "地域外の視聴者も含む", col=5, row=0, scope="right")
d.node("social", "generic_application", "SNS・Podcast", "各社アカウントへ投稿", col=5, row=1, scope="right")

d.edge("desk", "s3", "区間の指定")
d.edge("s3", "mediaconvert", "原本")
d.edge("mediaconvert", "mediatailor", "番組素材")
d.edge("mediaconvert", "clips", "短尺クリップ")
d.edge("mediatailor", "cloudfront", "広告入り映像")
d.edge("cloudfront", "viewers", "HTTPS")
d.edge("clips", "social", "投稿用ファイル")
d.note([
    "目的: 県外に移った人や若年層との接点を作り、放送外の収益につなげる。",
    "設計判断: 切り出す区間は人が決め、承認されたものだけを展開する。縦型化と自動ハイライトの専用サービスは東京で未提供のため、切り出しは MediaConvert で行う。",
    "対応: SOL-13（課題 I-1, I-3, E-5, E-6） / 更新: 2026-12-08",
])
d.write("docs/sol13-clip-distribution.drawio")

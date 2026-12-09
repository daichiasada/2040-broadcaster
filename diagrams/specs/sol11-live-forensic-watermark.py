"""SOL-11 ライブ配信の流出元特定（A/B 透かし）."""
from drawio_builder import Diagram

d = Diagram(
    "sol11-live-forensic-watermark",
    "ライブ配信の電子透かし - 視聴セッションごとに識別",
    "同じ映像の A/B 2種類を作り、視聴者ごとに組み合わせを変えて流出元を特定する",
    region_labels={"tokyo": "Region: 東京"},
    legend={"solid": "実線: 番組映像の流れ"},
)
d.node("station", "servers", "局舎", "マスター出力", col=0, row=0, scope="office")
d.node("mediaconnect", "elemental_mediaconnect", "MediaConnect", "受信", col=1, row=0, scope="region:tokyo")
d.node("medialive", "elemental_medialive", "MediaLive", "A/B 2種の透かしを作成", col=2, row=0, scope="region:tokyo")
d.node("mediapackage", "elemental_mediapackage", "MediaPackage", "A/B を保って変換", col=3, row=0, scope="region:tokyo")
d.node("cloudfront", "cloudfront", "CloudFront", "セッションごとに A/B を選択", col=4, row=0, scope="global")
d.node("viewers", "mobile_client", "視聴者", "セッションごとに違う組み合わせ", col=5, row=0, scope="right")

d.edge("station", "mediaconnect", "SRT")
d.edge("mediaconnect", "medialive", "SRT")
d.edge("medialive", "mediapackage", "A/B 映像")
d.edge("mediapackage", "cloudfront", "HLS / DASH")
d.edge("cloudfront", "viewers", "HTTPS")
d.note([
    "目的: ライブ配信が不正に再配信されたとき、どの視聴セッションから流出したかを特定する。",
    "設計判断: ファイル向けの透かし（MediaConvert の NexGuard）はライブに使えないため、MediaLive の A/B 透かしを使う。プレーヤー側の対応は要らない構成にできる。",
    "要確認: 透かしの提供事業者のライセンスと、東京・大阪での提供状況。セッションごとの A/B 選択と流出映像の解析はパートナーの機能に依存する。",
    "対応: SOL-11（課題 H-1, H-3） / 更新: 2026-12-08",
])
d.write("docs/sol11-live-forensic-watermark.drawio")

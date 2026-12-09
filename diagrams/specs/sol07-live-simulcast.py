"""SOL-07 同時配信・追っかけ再生."""
from drawio_builder import Diagram

d = Diagram(
    "sol07-live-simulcast",
    "同時配信 - 放送と同じ番組をネットへ",
    "放送と同時に配信し、広告の差し込みと追っかけ再生にも対応する",
    region_labels={"tokyo": "Region: 東京"},
    legend={"solid": "実線: 番組映像の流れ", "dotted": "点線: 配信の保護"},
)
d.node("station", "servers", "局舎", "マスター出力", col=0, row=0, scope="office")
d.node("mediaconnect", "elemental_mediaconnect", "MediaConnect", "受信", col=1, row=0, scope="region:tokyo")
d.node("medialive", "elemental_medialive", "MediaLive", "符号化・字幕", col=2, row=0, scope="region:tokyo")
d.node("mediapackage", "elemental_mediapackage", "MediaPackage", "暗号化・追っかけ再生", col=3, row=0, scope="region:tokyo")
d.node("mediatailor", "elemental_mediatailor", "MediaTailor", "広告の差し込み", col=4, row=0, scope="region:tokyo")
d.node("cloudfront", "cloudfront", "CloudFront", "配信", col=5, row=0, scope="global")
d.node("waf", "waf", "AWS WAF", "不正アクセスの遮断", col=4, row=1, scope="global")
d.node("viewers", "mobile_client", "視聴者", "TVer・自社アプリ", col=6, row=0, scope="right")

d.edge("station", "mediaconnect", "SRT")
d.edge("mediaconnect", "medialive", "SRT")
d.edge("medialive", "mediapackage", "映像・CM合図")
d.edge("mediapackage", "mediatailor", "HLS / DASH")
d.edge("mediatailor", "cloudfront", "広告入り映像")
d.edge("cloudfront", "viewers", "HTTPS")
d.edge("waf", "cloudfront", "保護", style="dotted")
d.note([
    "目的: 報道番組の同時配信から始め、権利処理が整った番組から順に全番組へ広げる。",
    "設計判断: 暗号化と広告の差し込みをサーバー側で行い、アプリ側の実装差を小さくする。広告の差し込みは、運行データから作る CM 区間の合図（SCTE-35）が MediaLive から MediaTailor まで届くことが条件になる。",
    "要確認: 放送の ARIB 字幕を配信用の字幕形式（WebVTT など）に変換できるか。MediaLive は ARIB 字幕を入力・出力で扱えるが、配信用への変換は実機で確認する。",
    "対応: SOL-07（課題 E-1, E-4, E-6, J-2） / 更新: 2026-12-08",
])
d.write("docs/sol07-live-simulcast.drawio")

"""SOL-06 ラジオのIP配信."""
from drawio_builder import Diagram

d = Diagram(
    "sol06-radio-ip-streaming",
    "ラジオのIP配信 - 中継局の補完・代替",
    "演奏所の音声をIPで届け、夜間の災害情報は自動音声で補う",
    region_labels={"tokyo": "Region: 東京"},
    legend={"solid": "実線: 音声の流れ", "dashed": "破線: 自動音声の差し込み"},
)
d.node("studio", "servers", "ラジオ演奏所", "放送用の音声", col=0, row=0, scope="office")
d.node("mediaconnect", "elemental_mediaconnect", "MediaConnect", "音声の受信", col=1, row=0, scope="region:tokyo")
d.node("medialive", "elemental_medialive", "MediaLive", "音声のみで符号化", col=2, row=0, scope="region:tokyo")
d.node("mediapackage", "elemental_mediapackage", "MediaPackage", "配信形式への変換", col=3, row=0, scope="region:tokyo")
d.node("polly", "polly", "Polly", "災害情報の自動音声", col=1, row=1, scope="region:tokyo")
d.node("cloudfront", "cloudfront", "CloudFront", "配信", col=4, row=0, scope="global")
d.node("listeners", "mobile_client", "聴取者", "radiko・自社アプリ", col=5, row=0, scope="right")

d.edge("studio", "mediaconnect", "SRT")
d.edge("mediaconnect", "medialive", "SRT")
d.edge("medialive", "mediapackage", "HLS 音声")
d.edge("mediapackage", "cloudfront", "HLS / DASH")
d.edge("cloudfront", "listeners", "HTTPS")
d.edge("polly", "medialive", "音声ファイル", style="dashed")
d.note([
    "目的: ラジオ中継局を廃止する地域でも、IPで放送を聴けるようにする。",
    "設計判断: 無人の時間帯でも、承認済みの災害情報を自動音声で差し込める。radiko を代替手段と認めるかは制度側の判断。",
    "対応: SOL-06（課題 K-1, K-2, J-1） / 更新: 2026-12-08",
])
d.write("docs/sol06-radio-ip-streaming.drawio")

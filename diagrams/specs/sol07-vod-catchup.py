"""SOL-07 見逃し配信."""
from drawio_builder import Diagram

d = Diagram(
    "sol07-vod-catchup",
    "見逃し配信 - 放送済み番組を配信用に変換",
    "放送済みの番組を変換し、字幕をつけて見逃し配信へ出す",
    region_labels={"tokyo": "Region: 東京"},
    legend={"solid": "実線: 番組ファイルの流れ", "dashed": "破線: 字幕の作成"},
)
d.node("archive", "servers", "局舎", "放送済み番組", col=0, row=0, scope="office")
d.node("s3-source", "s3", "Amazon S3", "番組ファイル", col=1, row=0, scope="region:tokyo")
d.node("mediaconvert", "elemental_mediaconvert", "MediaConvert", "配信用に変換", col=2, row=0, scope="region:tokyo")
d.node("s3-output", "s3", "Amazon S3", "配信用ファイル", col=3, row=0, scope="region:tokyo")
d.node("transcribe", "transcribe", "Transcribe", "字幕の自動作成", col=2, row=1, scope="region:tokyo")
d.node("cloudfront", "cloudfront", "CloudFront", "署名つき配信", col=4, row=0, scope="global")
d.node("viewers", "mobile_client", "視聴者", "TVer・自社アプリ", col=5, row=0, scope="right")

d.edge("archive", "s3-source", "ファイル転送")
d.edge("s3-source", "mediaconvert", "変換の入力")
d.edge("mediaconvert", "s3-output", "配信用映像")
d.edge("s3-output", "cloudfront", "オリジン")
d.edge("cloudfront", "viewers", "HTTPS")
d.edge("s3-source", "transcribe", "音声", style="dashed")
d.edge("transcribe", "s3-output", "字幕", style="dashed")
d.note([
    "目的: ライブで配信した番組を、権利が許す期間だけ見逃し配信として提供する。",
    "設計判断: 字幕がない番組は自動作成し、公開前に人が確認する。公開期間の制御は権利情報の図（SOL-08）で扱う。",
    "対応: SOL-07（課題 E-1, E-2, E-6） / 更新: 2026-12-08",
])
d.write("docs/sol07-vod-catchup.drawio")

"""SOL-02 映像素材の共有基盤."""
from drawio_builder import Diagram

d = Diagram(
    "sol02-material-sharing",
    "映像素材の共有 - 取材映像を他社へ同時に渡す",
    "ヘリ・中継の映像を、NHK・他局・新聞社と共有する",
    region_labels={"tokyo": "Region: 東京"},
    cloud_label="AWS Cloud（素材の提供元アカウント）",
    legend={"solid": "実線: 映像・素材の共有"},
)
d.node("field", "camera", "取材ヘリ・中継車", "取材現場", col=0, row=0, scope="office")
d.node("flow", "elemental_mediaconnect", "MediaConnect", "素材の入口", col=1, row=0, scope="region:tokyo")
d.node("recording", "s3", "Amazon S3", "素材の収録", col=2, row=1, scope="region:tokyo")
d.node("partner-live", "office_building", "NHK・他局", "別AWSアカウント", col=3, row=0, scope="right")
d.node("partner-file", "office_building", "新聞社・系列局", "別AWSアカウント", col=3, row=1, scope="right")

d.edge("field", "flow", "SRT")
d.edge("flow", "partner-live", "エンタイトルメント")
d.edge("flow", "recording", "収録")
d.edge("recording", "partner-file", "S3 の共有設定")
d.note([
    "目的: 取材網の維持費を、系列・地域ブロック・新聞社で分担する。災害時は系列局の応援映像も同じ仕組みで受ける。",
    "設計判断: ライブはエンタイトルメントで同時に渡し、取り消しは提供元が制御する。ファイルは S3 の共有で渡す。",
    "対応: SOL-02（課題 I-5, I-7, J-1, L-1） / 更新: 2026-12-08",
])
d.write("docs/sol02-material-sharing.drawio")

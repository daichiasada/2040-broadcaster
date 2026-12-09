"""SOL-08 権利情報による配信可否の自動制御."""
from drawio_builder import Diagram

d = Diagram(
    "sol08-rights-control",
    "権利情報の管理 - 配信可否の自動制御",
    "契約書から権利情報を整理し、配信できない区間を自動で差し替える",
    region_labels={"tokyo": "Region: 東京"},
    legend={"solid": "実線: 権利情報の流れ", "dashed": "破線: 配信の制御"},
)
d.node("contracts", "documents", "契約書・許諾書", "出演・音楽・素材", col=0, row=0, scope="office")
d.node("bedrock", "bedrock", "Bedrock", "権利項目の抽出", col=1, row=0, scope="region:tokyo")
d.node("rights", "dynamodb", "DynamoDB", "区間ごとの権利情報", col=2, row=0, scope="region:tokyo")
d.node("workflow", "step_functions", "Step Functions", "差替・公開期間の制御", col=3, row=0, scope="region:tokyo")
d.node("medialive", "elemental_medialive", "MediaLive", "同時配信の切替", col=4, row=0, scope="region:tokyo")
d.node("vod", "s3", "Amazon S3", "見逃し配信の公開", col=4, row=1, scope="region:tokyo")
d.node("cloudfront", "cloudfront", "CloudFront", "配信", col=5, row=0, scope="global")
d.node("viewers", "mobile_client", "視聴者", "TVer・自社アプリ", col=6, row=0, scope="right")

d.edge("contracts", "bedrock", "文書の入力")
d.edge("bedrock", "rights", "権利項目")
d.edge("rights", "workflow", "区間の情報")
d.edge("workflow", "medialive", "スレート差替", style="dashed")
d.edge("workflow", "vod", "公開期間", style="dashed")
d.edge("medialive", "cloudfront", "映像")
d.edge("vod", "cloudfront", "配信用ファイル")
d.edge("cloudfront", "viewers", "HTTPS")
d.note([
    "目的: 権利処理が済んでいない区間を、人手の操作なしに配信から外す。",
    "設計判断: 抽出結果は担当者が確定してから台帳に入れる。権利処理の標準化は業界側の検討を前提とし、ここでは記録と自動実行を受け持つ。",
    "対応: SOL-08（課題 E-2, E-3, H-3） / 更新: 2026-12-08",
])
d.write("docs/sol08-rights-control.drawio")

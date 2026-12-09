"""SOL-10 視聴データの収集（非特定視聴履歴）."""
from drawio_builder import Diagram

d = Diagram(
    "sol10-viewing-data-collection",
    "視聴データの収集 - 同意とオプトアウトを前提に",
    "非特定視聴履歴を各局のデータレイクに集め、個人情報を含めない",
    region_labels={"tokyo": "Region: 東京"},
    legend={"solid": "実線: 視聴データの流れ", "dashed": "破線: オプトアウトの反映・検査"},
)
d.node("tv", "client", "ネット結合テレビ", "非特定視聴履歴", col=0, row=0, scope="office")
d.node("app", "mobile_client", "配信アプリ", "視聴ログ", col=0, row=1, scope="office")
d.node("kinesis", "kinesis_data_streams", "Kinesis Data Streams", "視聴イベント", col=1, row=0, scope="region:tokyo")
d.node("optout", "dynamodb", "DynamoDB", "オプトアウト台帳", col=2, row=1, scope="region:tokyo")
d.node("firehose", "kinesis_data_firehose", "Data Firehose", "除外・項目の最小化", col=3, row=0, scope="region:tokyo")
d.node("s3", "s3", "Amazon S3", "各局のデータレイク", col=4, row=0, scope="region:tokyo")
d.node("macie", "macie", "Macie", "個人情報の混入検査", col=4, row=1, scope="region:tokyo")
d.node("lakeformation", "lake_formation", "Lake Formation", "列・行の権限", col=5, row=0, scope="region:tokyo")
d.node("analysts", "users", "各局の分析担当", "権限の範囲で参照", col=6, row=0, scope="right")

d.edge("tv", "kinesis", "視聴履歴")
d.edge("app", "kinesis", "視聴ログ")
d.edge("kinesis", "firehose", "イベント")
d.edge("optout", "firehose", "除外リスト", style="dashed")
d.edge("firehose", "s3", "最小化後")
d.edge("s3", "lakeformation", "データ")
d.edge("macie", "lakeformation", "検査結果", style="dashed")
d.edge("lakeformation", "analysts", "権限つき参照")
d.note([
    "目的: 視聴データの収集・管理を共通の仕組みにして、局の規模によらない固定費を分担する。",
    "設計判断: 取得前に通知とオプトアウトを受け付け、保存前に除外と項目の最小化を行う。個人情報の混入は Macie で検査する。",
    "対応: SOL-10（課題 F-1, F-3, F-4） / 更新: 2026-12-08",
])
d.write("docs/sol10-viewing-data-collection.drawio")

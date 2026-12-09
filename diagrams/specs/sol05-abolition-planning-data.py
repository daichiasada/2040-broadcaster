"""SOL-05 廃局・リパック判断のためのデータ基盤."""
from drawio_builder import Diagram

d = Diagram(
    "sol05-abolition-planning-data",
    "廃局・リパックの判断 - 比較用のデータ基盤",
    "設備・人口・回線の情報を集め、廃局の候補と費用を比べる",
    region_labels={"tokyo": "Region: 東京"},
    legend={"solid": "実線: 分析データの流れ"},
)
d.node("ledger", "documents", "設備台帳", "保守履歴・更新費", col=0, row=0, scope="office")
d.node("stats", "documents", "人口・回線の統計", "世帯数・光回線の整備", col=0, row=1, scope="office")
d.node("s3", "s3", "Amazon S3", "データレイク", col=1, row=0, scope="region:tokyo")
d.node("glue", "glue", "AWS Glue", "カタログ・変換", col=2, row=0, scope="region:tokyo")
d.node("athena", "athena", "Athena", "集計", col=3, row=0, scope="region:tokyo")
d.node("quick", "quick_suite", "AWS Quick", "廃局候補の比較", col=4, row=0, scope="region:tokyo")
d.node("batch", "batch", "AWS Batch", "電波伝搬の計算", col=2, row=1, scope="region:tokyo")
d.node("planners", "users", "技術・経営企画", "共同利用会社・自治体", col=5, row=0, scope="right")

d.edge("ledger", "s3", "台帳データ")
d.edge("stats", "s3", "統計データ")
d.edge("s3", "glue", "取り込み")
d.edge("glue", "athena", "テーブル")
d.edge("athena", "quick", "集計結果")
d.edge("quick", "planners", "比較画面")
d.edge("s3", "batch", "計算の入力", style="dashed")
d.edge("batch", "athena", "計算結果", style="dashed")
d.note([
    "目的: 廃局やリパックの判断を、NHK・民放・共同利用会社が同じ数字で議論できるようにする。",
    "設計判断: 電波伝搬などの計算は既存のツールを Batch で並列に実行し、結果を集計に戻す。",
    "対応: SOL-05（課題 A-1〜A-5, L-2） / 更新: 2026-12-08",
])
d.write("docs/sol05-abolition-planning-data.drawio")

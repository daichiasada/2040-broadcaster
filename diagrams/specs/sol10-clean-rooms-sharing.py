"""SOL-10 クリーンルームでの共同分析と広告指標の提供."""
from drawio_builder import Diagram

d = Diagram(
    "sol10-clean-rooms-sharing",
    "共同分析 - 生データを出さずに広告指標を作る",
    "系列・県単位で集計結果だけを共有し、民放共通の広告指標にする",
    region_labels={"tokyo": "Region: 東京"},
    legend={"solid": "実線: 集計結果の流れ", "dashed": "破線: 他局アカウントのデータ参加"},
)
d.node("partner", "servers", "他局のデータ", "別AWSアカウント", col=0, row=1, scope="office")
d.node("s3", "s3", "Amazon S3", "自局のデータレイク", col=1, row=0, scope="region:tokyo")
d.node("lakeformation", "lake_formation", "Lake Formation", "共有する列の指定", col=2, row=0, scope="region:tokyo")
d.node("cleanrooms", "clean_rooms", "AWS Clean Rooms", "集計結果だけを出力", col=3, row=0, scope="region:tokyo")
d.node("redshift", "redshift", "Redshift", "民放共通の広告指標", col=4, row=0, scope="region:tokyo")
d.node("quick", "quick_suite", "AWS Quick", "指標ダッシュボード", col=5, row=0, scope="region:tokyo")
d.node("exchange", "data_exchange", "Data Exchange", "広告主への提供", col=5, row=1, scope="region:tokyo")
d.node("advertisers", "users", "広告主・広告会社", "指標の購入・利用", col=6, row=0, scope="right")

d.edge("s3", "lakeformation", "データ")
d.edge("lakeformation", "cleanrooms", "共有範囲")
d.edge("partner", "cleanrooms", "分析に参加", style="dashed", bend=0.92)
d.edge("cleanrooms", "redshift", "集計結果")
d.edge("redshift", "quick", "指標")
d.edge("redshift", "exchange", "提供用データ")
d.edge("quick", "advertisers", "閲覧")
d.edge("exchange", "advertisers", "データ購入")
d.note([
    "目的: 視聴率調査の費用を抑え、地上波の価値をデジタル広告と同じ土俵で示す。",
    "設計判断: 各局の生データは自局のアカウントから出さず、Clean Rooms の集計結果だけを共有する。",
    "対応: SOL-10（課題 F-1, F-2, E-3） / 更新: 2026-12-08",
])
d.write("docs/sol10-clean-rooms-sharing.drawio")

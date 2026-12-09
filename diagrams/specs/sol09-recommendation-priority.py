"""SOL-09 レコメンドと公共性コンテンツの優先表示."""
from drawio_builder import Diagram

d = Diagram(
    "sol09-recommendation-priority",
    "おすすめと優先表示 - 平常時と災害時",
    "平常時は報道・地域情報を一定の割合で混ぜ、災害時は最上位に出す",
    region_labels={"tokyo": "Region: 東京"},
    legend={"solid": "実線: おすすめの流れ", "dashed": "破線: 災害時の切替"},
)
d.node("viewing", "s3", "Amazon S3", "視聴傾向（集計済み）", col=1, row=0, scope="region:tokyo")
d.node("personalize", "personalize", "Personalize", "報道を一定割合で混ぜる", col=2, row=0, scope="region:tokyo")
d.node("api", "api_gateway", "API Gateway", "画面の構成を返す", col=3, row=0, scope="region:tokyo")
d.node("emergency", "eventbridge", "EventBridge", "緊急情報の発生", col=1, row=1, scope="region:tokyo")
d.node("appconfig", "app_config", "AppConfig", "災害モードの切替", col=2, row=1, scope="region:tokyo")
d.node("app", "mobile_client", "視聴者のアプリ", "おすすめ・災害時の最上位", col=4, row=0, scope="right")

d.edge("viewing", "personalize", "学習データ")
d.edge("personalize", "api", "おすすめ")
d.edge("api", "app", "HTTPS")
d.edge("emergency", "appconfig", "緊急イベント", style="dashed")
d.edge("appconfig", "api", "モード設定", style="dashed")
d.note([
    "目的: 若年層や配信での接点を保ちながら、災害時に必要な情報を最初に目に入るようにする。",
    "設計判断: 平常時の優先表示は控えめにし、強い優先表示は災害・緊急情報に限る。広告配信への視聴データの利用は別に設定でき、利用しない選択も残す。",
    "対応: SOL-09（課題 G-1, F-4, E-4, J-1） / 更新: 2026-12-08",
])
d.write("docs/sol09-recommendation-priority.drawio")

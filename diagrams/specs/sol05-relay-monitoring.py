"""SOL-05 中継局・共聴施設の遠隔監視."""
from drawio_builder import Diagram

d = Diagram(
    "sol05-relay-monitoring",
    "中継局・共聴施設 - 遠隔監視と障害通知",
    "現地の設備データを集め、状態の確認と障害の通知を行う",
    region_labels={"tokyo": "Region: 東京"},
    legend={"solid": "実線: 設備データの流れ", "dashed": "破線: テレメトリ・通知"},
)
d.node("relay", "servers", "中継局・ミニサテ", "送信機・電源・空調", col=0, row=0, scope="office")
d.node("community", "servers", "辺地共聴施設", "受信レベル・増幅器", col=0, row=1, scope="office")
d.node("greengrass", "greengrass", "IoT Greengrass", "現地ゲートウェイ", col=1, row=0, scope="office")
d.node("iot-core", "iot_core", "IoT Core", "設備データの受信", col=2, row=0, scope="region:tokyo")
d.node("sitewise", "iot_sitewise", "IoT SiteWise", "設備モデル・時系列", col=3, row=0, scope="region:tokyo")
d.node("grafana", "managed_service_for_grafana", "Managed Grafana", "監視画面", col=4, row=0, scope="region:tokyo")
d.node("sns", "sns", "SNS", "障害の通知", col=4, row=1, scope="region:tokyo")
d.node("viewer", "users", "運用担当", "監視画面の確認", col=5, row=0, scope="right")
d.node("oncall", "mobile_client", "運用担当", "障害の通知を受信", col=5, row=1, scope="right")

d.edge("relay", "greengrass", "センサー値")
d.edge("community", "greengrass", "受信レベル")
d.edge("greengrass", "iot-core", "MQTT", style="dashed")
d.edge("iot-core", "sitewise", "設備データ")
d.edge("sitewise", "grafana", "時系列")
d.edge("sitewise", "sns", "しきい値超過", style="dashed")
d.edge("grafana", "viewer", "ダッシュボード")
d.edge("sns", "oncall", "メール・SMS", style="dashed")
d.note([
    "目的: 現地に出向かなくても設備の状態をつかみ、更新・廃局の判断に使うデータを蓄える。",
    "設計判断: 現地にはゲートウェイだけを置き、設備モデルを SiteWise に集約して局間で共通の見方にする。",
    "対応: SOL-05（課題 A-1, A-5, B-1, D-2） / 更新: 2026-12-08",
])
d.write("docs/sol05-relay-monitoring.drawio")

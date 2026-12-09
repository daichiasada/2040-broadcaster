"""SOL-14 障害の一次調査と復旧."""
from drawio_builder import Diagram

d = Diagram(
    "sol14-ops-recovery",
    "運用の自動化と復旧 - 少人数でも回る体制",
    "アラームの一次調査をAIに任せ、局舎のサーバーは復旧用に複製しておく",
    region_labels={"tokyo": "Region: 東京"},
    vpc_labels={"vpc:tokyo:recovery": "VPC: 復旧用"},
    legend={"solid": "実線: 障害の調査", "dashed": "破線: サーバーの複製"},
)
d.node("servers", "servers", "局舎のサーバー", "送出・管理系", col=0, row=1, scope="office")
d.node("cloudwatch", "cloudwatch_2", "CloudWatch", "監視・アラーム", col=1, row=0, scope="region:tokyo")
d.node("devops", "devops_agent", "DevOps Agent", "障害の一次調査", col=2, row=0, scope="region:tokyo")
d.node("drs", "cloudendure_disaster_recovery", "Elastic Disaster Recovery", "サーバーの複製", col=1, row=1, scope="region:tokyo")
d.node("recovery", "ec2", "EC2", "復旧時に起動", col=2, row=1, scope="vpc:tokyo:recovery")
d.node("operators", "users", "運用担当", "調査結果と対処案の確認", col=3, row=0, scope="right")

d.edge("cloudwatch", "devops", "アラーム")
d.edge("devops", "operators", "調査結果")
d.edge("servers", "drs", "継続複製", style="dashed")
d.edge("drs", "recovery", "復旧用イメージ", style="dashed")
d.note([
    "目的: 技術人材が少ない局でも、障害の初動と復旧を回せるようにする。",
    "設計判断: 一次調査はAIエージェントに任せ、対処の判断は運用担当が行う。復旧用のサーバーは通常時は起動せず、必要なときに立ち上げる。",
    "対応: SOL-14（課題 D-2, A-1） / 更新: 2026-12-08",
])
d.write("docs/sol14-ops-recovery.drawio")

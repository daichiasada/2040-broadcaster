"""SOL-14 アカウント分離とアクセス管理."""
from drawio_builder import Diagram

d = Diagram(
    "sol14-access-governance",
    "共同利用基盤 - アカウント分離とアクセス管理",
    "局ごとにアカウントを分け、権限と禁止事項を共通のルールで管理する",
    region_labels={"tokyo": "Region: 東京"},
    legend={"solid": "実線: ログインと操作の流れ", "dotted": "点線: 統制ルールの適用"},
)
d.node("staff", "users", "局員・委託先", "シングルサインオン", col=0, row=0, scope="office")
d.node("sso", "single_sign_on", "IAM Identity Center", "権限セットと多要素認証", col=1, row=0, scope="region:tokyo")
d.node("workload", "elemental_mediaconnect", "局別ワークロード", "送出・配信の各系統", col=3, row=0, scope="region:tokyo")
d.node("control-tower", "control_tower", "Control Tower", "アカウントの標準設定", col=1, row=1, scope="region:tokyo")
d.node("organizations", "organizations", "Organizations", "禁止事項（SCP）", col=2, row=2, scope="global")

d.edge("staff", "sso", "ログイン")
d.edge("sso", "workload", "権限つき操作")
d.edge("control-tower", "organizations", "ガードレール", style="dotted")
d.edge("organizations", "workload", "禁止事項の適用", style="dotted", bend=0.8)
d.note([
    "目的: 少人数の運用でも、局ごとの権限を間違えず、共通の安全基準を守れるようにする。",
    "設計判断: 局ごとにアカウントを分け、費用と権限の境界をそろえる。禁止事項は組織側で強制し、各局のアカウントでは外せないようにする。",
    "対応: SOL-14（課題 D-1, D-2, L-1, A-5） / 更新: 2026-12-08",
])
d.write("docs/sol14-access-governance.drawio")

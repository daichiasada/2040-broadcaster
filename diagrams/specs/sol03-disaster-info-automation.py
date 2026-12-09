"""SOL-03 災害情報の自動化（人の承認つき）."""
from drawio_builder import Diagram

d = Diagram(
    "sol03-disaster-info-automation",
    "災害情報の自動化 - 承認後に多経路へ配信",
    "自治体の災害情報から文案を作り、デスクの承認後にアプリとテロップへ出す",
    region_labels={"tokyo": "Region: 東京"},
    vpc_labels={"vpc:tokyo:playout": "VPC: 送出"},
    legend={"solid": "実線: 災害情報の流れ", "dashed": "破線: 承認後の出力"},
)
d.node("lalert", "alert", "Lアラート", "公共情報コモンズ", col=0, row=0, scope="left")
d.node("eventbridge", "eventbridge", "EventBridge", "受信イベント", col=1, row=0, scope="region:tokyo")
d.node("lambda", "lambda", "Lambda", "文案の作成", col=2, row=0, scope="region:tokyo")
d.node("bedrock", "bedrock", "Bedrock", "要約・やさしい日本語", col=3, row=0, scope="region:tokyo")
d.node("approval", "step_functions", "Step Functions", "デスク承認", col=4, row=0, scope="region:tokyo")
d.node("sns", "sns", "SNS", "アプリ通知", col=5, row=0, scope="region:tokyo")
d.node("master", "ec2", "EC2 送出", "テロップ・L字", col=5, row=1, scope="vpc:tokyo:playout")
d.node("app-users", "mobile_client", "視聴者", "アプリ", col=6, row=0, scope="right")
d.node("tower", "office_building", "親局・中継局", "地上波送信", col=6, row=1, scope="right")

d.edge("lalert", "eventbridge", "災害情報（XML）")
d.edge("eventbridge", "lambda", "受信イベント")
d.edge("lambda", "bedrock", "文案の依頼")
d.edge("bedrock", "approval", "生成した文案")
d.edge("approval", "sns", "承認後の通知", style="dashed")
d.edge("approval", "master", "承認後の指示", style="dashed", bend=0.25)
d.edge("sns", "app-users", "プッシュ通知", style="dashed")
d.edge("master", "tower", "テロップ付き番組", style="dashed")
d.note([
    "目的: 災害時に、放送とアプリの両方へ短時間で情報を出す。",
    "設計判断: 生成した文案は必ず人が承認してから出す。事実確認が不十分な情報を放送に乗せないため。",
    "対応: SOL-03（課題 J-1, J-3, I-6） / 更新: 2026-12-08",
])
d.write("docs/sol03-disaster-info-automation.drawio")

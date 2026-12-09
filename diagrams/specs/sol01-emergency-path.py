"""SOL-01 緊急地震速報・緊急警報放送: 局内に残す秒単位の経路."""
from drawio_builder import Diagram

d = Diagram(
    "sol01-emergency-path",
    "緊急情報の経路 - 秒単位の処理は局内に残す",
    "緊急地震速報などは AWS を通さず、局内の装置で番組に割り込ませる",
    region_labels={"tokyo": "Region: 東京"},
    cloud_label="AWS Cloud（共同利用基盤アカウント）",
    vpc_labels={"vpc:tokyo:playout": "VPC: 局別送出"},
    legend={"solid": "実線: 番組映像の流れ", "dashed": "破線: 緊急情報の流れ（AWS を通らない）"},
)
d.node("router", "elemental_mediaconnect", "MediaConnect Router", "番組の分配", col=1, row=0, scope="region:tokyo")
d.node("playout", "ec2", "EC2 送出", "通常の番組", col=2, row=0, scope="vpc:tokyo:playout")
d.node("direct-connect", "direct_connect", "Direct Connect", "送出の戻り", col=3, row=0, scope="global")
d.node("switcher", "servers", "割込み・切替装置", "局内に残す", col=5, row=1, scope="right")
d.node("tower", "office_building", "親局送信所", col=6, row=1, scope="right")
d.node("source", "alert", "気象庁・配信事業者", "緊急地震速報・緊急警報信号", col=0, row=1, scope="left")
d.node("receiver", "servers", "受信装置", "局内の既存設備", col=4, row=1, scope="right")

d.edge("router", "playout", "番組")
d.edge("playout", "direct-connect", "番組出力")
d.edge("direct-connect", "switcher", "通常の番組", bend=0.75)
d.edge("switcher", "tower", "既存回線")
d.edge("source", "receiver", "AWS を通らない", style="dashed")
d.edge("receiver", "switcher", "割込み指示", style="dashed")
d.note([
    "目的: 緊急地震速報や緊急警報放送を、クラウドの遅延や障害に左右されずに放送へ出す。",
    "設計判断: 緊急割込み・時報・緊急時の切替は秒単位で動くため、局内の既存装置に残し、AWS は通常の番組の送出だけを担う。Lアラートの文案生成とデスク承認（SOL-03）とは別の経路にする。",
    "要確認: どの機能を局内に残すかは各局の技術部門が決める。放送法令の技術基準への適合も確認する。",
    "対応: SOL-01（課題 C-1, A-1, J-1） / 更新: 2026-12-08",
])
d.write("docs/sol01-emergency-path.drawio")

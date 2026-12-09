"""SOL-03 AWS 障害時の最低限の備え: 局内の予備送出へ戻す."""
from drawio_builder import Diagram

d = Diagram(
    "sol03-aws-outage-fallback",
    "AWS 障害時の備え - 局内の予備送出へ戻す",
    "AWS の出力が途絶えたら、局内の装置が判断して既存の送出系へ切り替える",
    region_labels={"tokyo": "Region: 東京（主系）", "osaka": "Region: 大阪（待機系）"},
    vpc_labels={"vpc:tokyo:playout": "VPC: 送出", "vpc:osaka:playout": "VPC: 送出（待機）"},
    cloud_label="AWS Cloud（共同利用基盤アカウント）",
    legend={"solid": "実線: 通常時の番組", "dashed": "破線: 待機系・予備の経路"},
)
d.node("router", "elemental_mediaconnect", "MediaConnect", "受信", col=1, row=0, scope="region:tokyo")
d.node("playout-tokyo", "ec2", "EC2 送出（東京）", "通常時の送出", col=3, row=0, scope="vpc:tokyo:playout")
d.node("router-osaka", "elemental_mediaconnect", "MediaConnect", "待機系の受信", col=2, row=2, scope="region:osaka")
d.node("playout-osaka", "ec2", "EC2 送出（大阪）", "東京の障害時に起動", col=3, row=2, scope="vpc:osaka:playout")
d.node("direct-connect", "direct_connect", "Direct Connect", "VPN を予備回線に", col=4, row=0, scope="global")
d.node("standby", "servers", "局内の予備送出", "既存設備または Outposts", col=5, row=1, scope="right")
d.node("switcher", "servers", "割込み・切替装置", "局内で入力断を検知", col=6, row=1, scope="right")
d.node("tower", "office_building", "親局送信所", col=7, row=1, scope="right")

d.edge("router", "playout-tokyo", "番組")
d.edge("router", "router-osaka", "待機系へ", style="dashed", bend=0.12)
d.edge("router-osaka", "playout-osaka", "番組", style="dashed")
d.edge("playout-tokyo", "direct-connect", "番組出力")
d.edge("playout-osaka", "direct-connect", "待機系の出力", style="dashed", bend=0.75)
d.edge("direct-connect", "switcher", "通常の番組", bend=0.75)
d.edge("standby", "switcher", "予備の番組", style="dashed")
d.edge("switcher", "tower", "既存回線")
d.note([
    "目的: AWS のサービスやリージョンが止まっても、放送を止めない最低限の備えを置く。",
    "設計判断: 切替の判断は AWS の外（局内の装置）に置く。AWS の管理 API や AWS 内の監視が使えない状況でも切り替わるようにするため。移行が済むまで、局内の既存送出系は予備として残す。",
    "選択肢: 局内の予備は既存設備のまま残すか、局舎・データセンターに Outposts を置いて同じ送出ソフトを動かす。Outposts では MediaConnect などの Media 系は動かせず、EC2 のみ。",
    "要確認: 局内の予備を残す範囲と期間、Outposts の設置条件・費用と、送出ソフトの Outposts 対応、切替までの許容時間（未測定）、大阪の待機系を常時動かすか障害時に起動するか。",
    "対応: SOL-03, SOL-01（課題 J-1, A-1, C-1） / 更新: 2026-12-08",
])
d.write("docs/sol03-aws-outage-fallback.drawio")

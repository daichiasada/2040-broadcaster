"""SOL-01 共同利用型クラウドマスター: 番組送出の切替."""
from drawio_builder import Diagram

d = Diagram(
    "sol01-cloud-master-switching",
    "共同利用クラウドマスター - 番組送出の切替",
    "局ごとの送出系で編成し、番組を送信所へ戻す",
    region_labels={"tokyo": "Region: 東京"},
    cloud_label="AWS Cloud（共同利用基盤アカウント）",
    vpc_labels={"vpc:tokyo:playout": "VPC: 局別送出"},
    legend={"solid": "実線: 番組映像の流れ"},
)
d.node("key-station", "servers", "キー局", "ネット番組・CM", col=0, row=0, scope="office")
d.node("local-studio", "servers", "ローカル局スタジオ", "自社制作・報道", col=0, row=1, scope="office")
d.node("direct-connect", "direct_connect", "Direct Connect", "局舎との閉域接続", col=1, row=0, scope="global")
d.node("router", "elemental_mediaconnect", "MediaConnect Router", "切替・分配", col=2, row=0, scope="region:tokyo")
d.node("playout-a", "ec2", "EC2 送出（局A）", "パートナー送出ソフト", col=3, row=0, scope="vpc:tokyo:playout")
d.node("playout-b", "ec2", "EC2 送出（局B）", "ローカル枠・CM差替", col=3, row=1, scope="vpc:tokyo:playout")
d.node("direct-connect-out", "direct_connect", "Direct Connect", "送出の戻り（冗長構成）", col=4, row=0, scope="global")
d.node("line-a", "office_building", "既存回線の起点（局A）", "局舎・データセンター", col=5, row=0, scope="right")
d.node("line-b", "office_building", "既存回線の起点（局B）", "局舎・データセンター", col=5, row=1, scope="right")
d.node("tower-a", "office_building", "親局送信所（局A）", col=6, row=0, scope="right")
d.node("tower-b", "office_building", "親局送信所（局B）", col=6, row=1, scope="right")

d.edge("key-station", "direct-connect", "ネット番組")
d.edge("local-studio", "direct-connect", "ローカル素材", bend=0.75)
d.edge("direct-connect", "router", "SRT（映像）")
d.edge("router", "playout-a", "局A向け分配")
d.edge("router", "playout-b", "局B向け分配")
d.edge("playout-a", "direct-connect-out", "番組出力")
d.edge("playout-b", "direct-connect-out", "番組出力", bend=0.75)
d.edge("direct-connect-out", "line-a", "局A分")
d.edge("direct-connect-out", "line-b", "局B分")
d.edge("line-a", "tower-a", "既存のSTL/TTL")
d.edge("line-b", "tower-b", "既存のSTL/TTL")
d.note([
    "目的: 系列・ブロック単位でマスター機能をクラウドに集約し、更新費と運用人員を分担する。",
    "設計判断: 送出系は局ごとに分け、ローカル枠・CM差替の自由度を局側に残す。送信所までの既存回線は変えず、Direct Connect でその起点まで戻す。",
    "要確認: データ放送・EPG・字幕を含む放送 TS の多重化を、局内に残すか、パートナー送出ソフトで行うかを決める。",
    "要確認: 回線の起点が局舎だと災害時に使えないため、局舎の外へ移せるか。既存回線が非IPなら変換機器が要る。往復による遅延と、回線契約上の変更可否も実測・確認する。",
    "対応: SOL-01（課題 C-1, C-2, C-3, A-1） / 更新: 2026-12-08",
])
d.write("docs/sol01-cloud-master-switching.drawio")

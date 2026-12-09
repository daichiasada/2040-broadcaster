"""SOL-04 辺地共聴施設の受信点をIP化する."""
from drawio_builder import Diagram

d = Diagram(
    "sol04-community-antenna-ip",
    "辺地共聴施設 - 受信点のIP化",
    "小規模中継局を止める前に、共聴施設へ番組をIPで届ける",
    region_labels={"tokyo": "Region: 東京"},
    legend={"solid": "実線: 光回線での送出", "dashed": "破線: 衛星回線での送出（要確認）"},
)
d.node("station", "servers", "局舎", "クラウドマスターの出力", col=0, row=0, scope="office")
d.node("mediaconnect", "elemental_mediaconnect", "MediaConnect", "施設ごとに出力", col=1, row=0, scope="region:tokyo")
d.node("leo", "satellite", "Amazon Leo", "※Amazonの衛星回線", col=2, row=1, scope="right")
d.node("receiver", "servers", "IP受信機・再変調器", "共聴施設（パートナー機器）", col=3, row=0, scope="right")
d.node("coax", "office_building", "既設の同軸網", "各戸へ配信", col=4, row=0, scope="right")

d.edge("station", "mediaconnect", "SRT")
d.edge("mediaconnect", "receiver", "SRT（施設ごと）")
d.edge("mediaconnect", "leo", "SRT", style="dashed")
d.edge("leo", "receiver", "衛星回線", style="dashed")
d.edge("receiver", "coax", "RF 再送信")
d.note([
    "目的: 設備の老朽化と組合員の減少で維持が難しい共聴施設を、受信点だけIP化して延命する。",
    "設計判断: 放送の TS（データ放送・EPG・字幕を含む）を作り直さず、そのまま SRT で運ぶ。小規模中継局を廃止する前に、その電波を受けている共聴施設を先に移す。光回線がない場所は衛星回線を候補にする（提供条件は要確認）。",
    "対応: SOL-04（課題 B-1, A-3） / 更新: 2026-12-08",
])
d.write("docs/sol04-community-antenna-ip.drawio")

"""SOL-01 現用・予備の2系統と品質監視."""
from drawio_builder import Diagram

d = Diagram(
    "sol01-redundancy-monitoring",
    "放送の冗長構成と品質監視 - 現用・予備の2系統",
    "受信から送出までを2系統にし、黒画面・無音などを検知して切り替える",
    region_labels={"tokyo": "Region: 東京"},
    cloud_label="AWS Cloud（共同利用基盤アカウント）",
    vpc_labels={"vpc:tokyo:playout": "VPC: 局別送出（2つの AZ）"},
    legend={"solid": "実線: 番組映像・警報の流れ", "dashed": "破線: 予備系統"},
)
d.node("station", "servers", "局舎", "現用・予備の2系統", col=0, row=0, scope="office")
d.node("direct-connect", "direct_connect", "Direct Connect", "冗長構成の回線", col=1, row=0, scope="global")
d.node("mediaconnect", "elemental_mediaconnect", "MediaConnect", "ソース冗長", col=2, row=0, scope="region:tokyo")
d.node("playout-a", "ec2", "EC2 送出（現用）", "AZ を分ける", col=3, row=0, scope="vpc:tokyo:playout")
d.node("playout-b", "ec2", "EC2 送出（予備）", "別の AZ", col=3, row=1, scope="vpc:tokyo:playout")
d.node("medialive", "elemental_medialive", "MediaLive", "標準チャンネル", col=4, row=0, scope="region:tokyo")
d.node("cloudwatch", "cloudwatch_2", "CloudWatch", "入力断・黒画面・無音の警報", col=5, row=0, scope="region:tokyo")
d.node("sns", "sns", "SNS", "運用担当へ通知", col=6, row=0, scope="region:tokyo")
d.node("ops", "users", "運用担当", "切替の確認", col=7, row=0, scope="right")

d.edge("station", "direct-connect", "SRT（2系統）")
d.edge("direct-connect", "mediaconnect", "SRT")
d.edge("mediaconnect", "playout-a", "現用")
d.edge("mediaconnect", "playout-b", "予備", style="dashed", bend=0.25)
d.edge("playout-a", "medialive", "配信用の番組")
d.edge("medialive", "cloudwatch", "アラーム")
d.edge("cloudwatch", "sns", "警報")
d.edge("sns", "ops", "通知")
d.note([
    "目的: 放送事故につながる故障を、2系統の構成と自動検知で小さく抑える。",
    "設計判断: 受信は MediaConnect のソース冗長（SMPTE 2022-7 に対応）、送出は別の AZ の現用・予備、配信用の符号化は MediaLive の標準チャンネル（2系統）にする。MediaLive は入力断・黒画面・無音を入力切替の条件にできる。",
    "要確認: フリーズ検知とラウドネス（ARIB TR-B32）の測定は、パートナーの送出ソフトまたは測定機器の機能で行う想定。AWS 単体で足りるかは確認していない。",
    "対応: SOL-01, SOL-07（課題 C-1, A-1） / 更新: 2026-12-08",
])
d.write("docs/sol01-redundancy-monitoring.drawio")

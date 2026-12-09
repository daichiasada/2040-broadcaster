"""SOL-14 脅威の検知と対応."""
from drawio_builder import Diagram

d = Diagram(
    "sol14-detection-response",
    "脅威の検知と対応 - 検出結果を1か所に集約",
    "複数の検知サービスの結果を集め、重大なものを対応窓口へつなぐ",
    region_labels={"tokyo": "Region: 東京"},
    legend={"solid": "実線: 検出結果の流れ", "dashed": "破線: 定期的な点検"},
)
d.node("guardduty", "guardduty", "GuardDuty", "不審な操作の検知", col=1, row=0, scope="region:tokyo")
d.node("inspector", "inspector", "Inspector", "脆弱性の検出", col=1, row=1, scope="region:tokyo")
d.node("continuum", "security_agent", "AWS Continuum", "侵入テスト（旧 Security Agent）", col=1, row=2, scope="region:tokyo")
d.node("securityhub", "security_hub", "Security Hub", "検出結果の集約", col=2, row=0, scope="region:tokyo")
d.node("response", "security_incident_response", "Incident Response", "重大事案の対応", col=3, row=0, scope="region:tokyo")
d.node("detective", "detective", "Detective", "原因の調査", col=3, row=1, scope="region:tokyo")
d.node("operators", "users", "運用担当・外部支援", "対応と報告", col=4, row=0, scope="right")

d.edge("guardduty", "securityhub", "検知")
d.edge("inspector", "securityhub", "脆弱性", style="dashed")
d.edge("continuum", "securityhub", "侵入テスト結果", style="dashed")
d.edge("securityhub", "response", "重大な検出")
d.edge("securityhub", "detective", "調査の依頼", style="dashed")
d.edge("response", "operators", "連絡・支援")
d.note([
    "目的: 生成AIの進展で攻撃が速く・安くなる状況に、検査の頻度を上げて備える。",
    "設計判断: 検出結果は Security Hub に集め、重大なものだけを対応窓口へ渡す。侵入テストは Continuum で継続的に実施する。",
    "対応: SOL-14（課題 D-1, D-2） / 更新: 2026-12-08",
])
d.write("docs/sol14-detection-response.drawio")

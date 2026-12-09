"""SOL-12 AIクローラー対策と対価還元."""
from drawio_builder import Diagram

d = Diagram(
    "sol12-ai-crawler-monetization",
    "AIクローラー対策 - 許可・拒否・課金",
    "AIボットのアクセスをエッジで見分け、条件を満たすものだけに提供する",
    region_labels={"tokyo": "Region: 東京"},
    legend={"solid": "実線: アクセスの流れ", "dashed": "破線: 契約に基づく一括提供"},
)
d.node("crawler", "generic_application", "生成AIのクローラー", "エージェント", col=0, row=0, scope="left")
d.node("licensee", "generic_application", "生成AI事業者", "学習用データの契約", col=0, row=1, scope="left")
d.node("waf", "waf", "AWS WAF", "AIボットの識別・課金", col=1, row=0, scope="global")
d.node("cloudfront", "cloudfront", "CloudFront", "配信", col=2, row=0, scope="global")
d.node("api", "api_gateway", "API Gateway", "記事・映像のAPI", col=3, row=0, scope="region:tokyo")
d.node("archive", "s3", "Amazon S3", "ニュース・アーカイブ", col=4, row=0, scope="region:tokyo")
d.node("exchange", "data_exchange", "Data Exchange", "データ製品の提供", col=3, row=1, scope="region:tokyo")

d.edge("crawler", "waf", "AIボットのアクセス")
d.edge("waf", "cloudfront", "許可・課金済み")
d.edge("cloudfront", "api", "HTTPS")
d.edge("api", "archive", "コンテンツ")
d.edge("licensee", "exchange", "契約・利用", style="dashed", bend=0.9)
d.edge("exchange", "archive", "提供データ", style="dashed")
d.note([
    "目的: ニュースや番組が無断で学習・要約に使われる状況に対し、許可・拒否・課金を選べるようにする。",
    "設計判断: ボットの種類ごとに扱いを変える。課金は HTTP 402 で条件を示し、支払いを確認できたアクセスだけを通す。対価の水準は交渉と制度の問題で、ここでは計測と提供の仕組みを受け持つ。",
    "対応: SOL-12（課題 H-2, I-1） / 更新: 2026-12-08",
])
d.write("docs/sol12-ai-crawler-monetization.drawio")

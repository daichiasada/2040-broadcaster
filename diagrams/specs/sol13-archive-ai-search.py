"""SOL-13 ニュース・アーカイブの検索と下書き支援."""
from drawio_builder import Diagram

d = Diagram(
    "sol13-archive-ai-search",
    "ニュース・アーカイブ - 出典つきの検索と下書き",
    "過去の取材・番組を検索し、根拠チェックとデスク確認を通した文案だけを使う",
    region_labels={"tokyo": "Region: 東京"},
    legend={"solid": "実線: 検索・下書きの流れ", "dashed": "破線: 文字起こしの追加"},
)
d.node("footage", "servers", "取材素材・放送済み番組", "原稿・取材メモ", col=0, row=0, scope="office")
d.node("s3", "s3", "Amazon S3", "アーカイブ", col=1, row=0, scope="region:tokyo")
d.node("automation", "bedrock", "Bedrock Data Automation", "要約・チャプター", col=2, row=0, scope="region:tokyo")
d.node("transcribe", "transcribe", "Transcribe", "日本語の文字起こし", col=2, row=1, scope="region:tokyo")
d.node("vectors", "s3_vectors", "S3 Vectors", "意味検索の索引", col=3, row=0, scope="region:tokyo")
d.node("knowledge", "bedrock", "Knowledge Bases", "出典つきの検索・下書き", col=4, row=0, scope="region:tokyo")
d.node("guardrails", "bedrock", "Guardrails", "根拠チェック", col=5, row=0, scope="region:tokyo")
d.node("desk", "users", "記者・デスク", "確認して使用", col=6, row=0, scope="right")

d.edge("footage", "s3", "素材の取り込み")
d.edge("s3", "automation", "映像・原稿")
d.edge("automation", "vectors", "要約・索引")
d.edge("vectors", "knowledge", "検索")
d.edge("knowledge", "guardrails", "下書き")
d.edge("guardrails", "desk", "根拠つき文案")
d.edge("s3", "transcribe", "音声", style="dashed")
d.edge("transcribe", "vectors", "文字起こし", style="dashed")
d.note([
    "目的: 地域の記録を検証できる形で残し、検索・傾向分析・短尺化に使って制作の負担を下げる。",
    "設計判断: 生成した文案は出典つきで示し、根拠チェックを通したうえで、最終的に人が確認して使う。社内の生成AIガイドラインに従う。",
    "対応: SOL-13（課題 I-2, I-4, I-6, J-2, D-2） / 更新: 2026-12-08",
])
d.write("docs/sol13-archive-ai-search.drawio")

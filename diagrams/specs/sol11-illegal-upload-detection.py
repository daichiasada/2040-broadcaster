"""SOL-11 違法アップロードの検知."""
from drawio_builder import Diagram

d = Diagram(
    "sol11-illegal-upload-detection",
    "違法アップロードの検知 - 類似検索と確認",
    "自社番組と似た動画を見つけ、人が確認してから削除を申請する",
    region_labels={"tokyo": "Region: 東京"},
    legend={"solid": "実線: 検知の流れ", "dashed": "破線: 参照データの作成・証跡"},
)
d.node("platform", "globe", "動画プラットフォーム", "公開APIで取得", col=0, row=0, scope="left")
d.node("batch", "batch", "AWS Batch", "候補動画の取得", col=1, row=0, scope="region:tokyo")
d.node("embedding", "bedrock", "Bedrock", "埋め込みモデル", col=2, row=0, scope="region:tokyo")
d.node("vectors", "s3_vectors", "S3 Vectors", "番組の類似検索", col=3, row=0, scope="region:tokyo")
d.node("review", "step_functions", "Step Functions", "担当者の確認", col=4, row=0, scope="region:tokyo")
d.node("archive", "s3", "Amazon S3", "番組アーカイブ", col=1, row=1, scope="region:tokyo")
d.node("evidence", "s3", "Amazon S3", "証跡（改ざん防止）", col=5, row=1, scope="region:tokyo")
d.node("takedown", "documents", "削除申請", "各プラットフォーム", col=6, row=0, scope="right")

d.edge("platform", "batch", "候補動画")
d.edge("batch", "embedding", "映像・音声")
d.edge("embedding", "vectors", "ベクトル")
d.edge("vectors", "review", "類似度")
d.edge("review", "takedown", "削除申請")
d.edge("archive", "embedding", "参照データ", style="dashed")
d.edge("review", "evidence", "証跡の保存", style="dashed")
d.note([
    "目的: 違法アップロードの実態を把握し、削除申請と広告主への報告に使う。",
    "設計判断: 類似度だけで自動削除せず、必ず担当者が確認する。取得は各プラットフォームの利用規約と公開APIの範囲に限る。",
    "留意: 映像・音声を直接ベクトル化できる Nova Multimodal Embeddings は現在バージニア北部のみ。国内処理にする場合は文字起こしを使う方式に替える。",
    "対応: SOL-11（課題 H-1, H-3） / 更新: 2026-12-08",
])
d.write("docs/sol11-illegal-upload-detection.drawio")

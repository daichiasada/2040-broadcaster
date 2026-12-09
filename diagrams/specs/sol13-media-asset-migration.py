"""SOL-13 LTO・ODA・VTR の映像資産をS3へ移す."""
from drawio_builder import Diagram

d = Diagram(
    "sol13-media-asset-migration",
    "既存の映像資産の移行 - LTO・ODA・VTR から S3 へ",
    "テープやディスクの資産をファイル化し、使う頻度に合わせた保存層へ置く",
    region_labels={"tokyo": "Region: 東京"},
    legend={"solid": "実線: ファイルの流れ", "dashed": "破線: 検索用の索引づくり"},
)
d.node("lto", "servers", "LTO・ODA", "ファイルで読出し可", col=0, row=0, scope="office")
d.node("vtr", "servers", "VTR テープ", "要デジタル化", col=0, row=1, scope="office")
d.node("datasync", "datasync", "DataSync", "転送と照合", col=1, row=0, scope="region:tokyo")
d.node("s3", "s3", "Amazon S3", "取り込み先", col=2, row=0, scope="region:tokyo")
d.node("glacier", "glacier", "S3 Glacier", "利用頻度に合わせた保存層", col=3, row=0, scope="region:tokyo")
d.node("bda", "bedrock", "Bedrock Data Automation", "要約・チャプター", col=3, row=1, scope="region:tokyo")
d.node("vectors", "s3_vectors", "S3 Vectors", "意味検索の索引", col=4, row=1, scope="region:tokyo")

d.edge("lto", "datasync", "読み出し")
d.edge("vtr", "datasync", "デジタル化後", bend=0.75)
d.edge("datasync", "s3", "取り込み")
d.edge("s3", "glacier", "ライフサイクル")
d.edge("s3", "bda", "索引化", style="dashed", bend=0.25)
d.edge("bda", "vectors", "索引")
d.note([
    "目的: 地域の記録を、劣化する前にファイル化し、検索と二次利用ができる状態にする。",
    "設計判断: VTR は先にデジタル化（自社設備またはパートナー）してから取り込む。保存層は収益化の計画に合わせ、再利用が見込まれるものは取り出しの早い層に置く。",
    "要確認: LTO のバックアップソフトの形式のまま移す場合は Storage Gateway のテープゲートウェイが選択肢になる。Snowball Edge は新規受付を終了しているため使わない。",
    "対応: SOL-13（課題 I-2, I-4, I-6） / 更新: 2026-12-08",
])
d.write("docs/sol13-media-asset-migration.drawio")

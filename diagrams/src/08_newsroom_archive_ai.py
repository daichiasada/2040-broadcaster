"""08 SOL-13 地域ニュース・アーカイブのAI活用と制作効率化."""
from awsdiag import aws, control, data, group, new_diagram, res, video

with new_diagram(
    "SOL-13 地域ニュース・アーカイブのAI活用と制作効率化（人の確認を前提）",
    "08_newsroom_archive_ai",
    subtitle="取材・放送素材を検証できる形で保存し、検索・傾向分析・短尺化・多言語化に使う。生成AIの出力は根拠チェックとデスク承認を必須にする",
):
    with group("入力", "onprem"):
        footage = res("multimedia", "取材素材・放送済み番組")
        scripts = res("documents", "原稿・取材メモ・資料")

    with group("AWS 東京リージョン", "region"):
        with group("保存（アーカイブ）", "data"):
            s3 = aws("s3", "Amazon S3\n（Intelligent-Tiering）")
            glacier = aws("s3-glacier", "S3 Glacier\n（Instant Retrieval /\nDeep Archive）")
        with group("メタデータ化", "group"):
            bda = aws("bedrock", "Bedrock Data Automation\n（チャプター・要約・\n画面内文字・IAB分類）")
            stt = aws("transcribe", "Amazon Transcribe\n（日本語の文字起こし）")
            emb = aws("bedrock", "Titan Text Embeddings V2\n（東京で処理）")
            vec = aws("s3-vectors", "S3 Vectors / OpenSearch\n（意味検索）")
        with group("記者・デスクの支援", "account"):
            kb = aws("bedrock", "Bedrock Knowledge Bases\n（出典つき検索・下書き）")
            guard = aws("bedrock", "Bedrock Guardrails\n（根拠チェック：日本語対応）")
            agent = aws("agentcore", "Bedrock AgentCore\n（取材支援エージェント）")
            approve = aws("stepfunctions", "Step Functions\n（デスク承認を必須に）")
        with group("分析・展開", "group"):
            athena = aws("athena", "Amazon Athena")
            quick = aws("quick", "AWS Quick\n（ニュースの地域差・\nテーマ別傾向）")
            mcv = aws("mediaconvert", "MediaConvert\n（縦型・短尺クリップ）")
            tr = aws("translate", "Amazon Translate\n（多言語化）")
            fast = aws("mediatailor", "MediaTailor チャネルアセンブリ\n（地域FASTチャンネル）")

    with group("出口（放送・配信・放送外事業）", "external"):
        reporters = res("users", "記者・デスク")
        outlets = res("mobile", "放送・配信・SNS・Podcast")
        partners = res("building", "自治体・地域企業\n（受託・データ提供）")

    footage >> video() >> s3 >> data("ライフサイクル") >> glacier
    scripts >> data() >> s3
    s3 >> data() >> stt >> data("文字起こし") >> emb
    s3 >> data() >> bda >> data("要約・チャプター") >> emb
    emb >> data() >> vec
    vec >> data() >> kb >> control() >> guard >> control("根拠つき候補") >> approve
    agent >> control("ツール呼び出し", constraint="false") >> kb
    approve >> data("承認済み") >> reporters
    bda >> data("メタデータ") >> athena >> data() >> quick >> data() >> partners
    approve >> control("切り出し区間") >> mcv >> video() >> outlets
    approve >> data() >> tr >> data() >> outlets
    s3 >> video("番組・特集", constraint="false") >> fast
    fast >> video() >> outlets

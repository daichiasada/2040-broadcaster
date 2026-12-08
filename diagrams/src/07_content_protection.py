"""07 SOL-11 違法アップロード検知と電子透かし / SOL-12 AIクローラー対策と対価還元."""
from awsdiag import alert, aws, control, data, group, new_diagram, res, video

with new_diagram(
    "SOL-11/12 違法アップロードの検知と、生成AI・AIクローラーからの対価還元",
    "07_content_protection",
    subtitle="自社番組の参照データとの類似検索で違法アップロードを見つけて証跡を保全。AIボットにはエッジで許可・拒否・課金を選べるようにする",
):
    with group("外部（取得元・アクセス元）", "external"):
        platforms = res("globe", "動画プラットフォーム\n（公開API・利用規約の範囲で取得）")
        aibots = res("internet", "生成AI事業者の\nクローラー・エージェント")

    with group("AWS 東京リージョン", "region"):
        with group("参照データと電子透かし", "group"):
            archive = aws("s3", "番組アーカイブ\n（Amazon S3）")
            mcv = aws("mediaconvert", "MediaConvert\n（NexGuard 電子透かし・\nパートナーライセンス）")
        with group("違法アップロード検知（SOL-11）", "security"):
            sch = aws("eventbridge", "EventBridge Scheduler\n（定期実行）")
            crawl = aws("batch", "AWS Batch / Lambda\n（候補動画のメタデータ・\nサムネイル取得）")
            vec = aws("s3-vectors", "Amazon S3 Vectors\n（番組の参照ベクトルと\n類似検索）")
            sfn = aws("stepfunctions", "Step Functions\n（判定→担当者確認→申請）")
            lock = aws("s3-object-lock", "S3 Object Lock\n（証跡の改ざん防止）")
            quick = aws("quick", "AWS Quick\n（違法アップロードと\n広告表示の報告書）")
        with group("ニュース・アーカイブの提供（SOL-12）", "group"):
            origin = aws("apigateway", "API Gateway / S3\n（記事・映像・メタデータ）")
            dxch = aws("dataexchange", "AWS Data Exchange\n（AI学習用データの\nライセンス提供）")

    # Nova Multimodal Embeddings is offered only in us-east-1 among commercial Regions (2026-12).
    with group("AWS バージニア北部リージョン（公開済み番組の照合に限る）", "region"):
        emb = aws("nova", "Nova Multimodal Embeddings\n（Amazon Bedrock）\n※国内処理なら Transcribe＋\nTitan Text Embeddings V2")

    with group("エッジ（SOL-12）", "aws"):
        waf = aws("waf", "AWS WAF Bot Control\n（AIアクティビティ可視化・\nAIトラフィック課金）")
        cf = aws("cloudfront", "Amazon CloudFront")

    with group("外部（報告・申請先）", "external"):
        takedown = res("documents", "各プラットフォームの\n削除申請窓口")
        advertisers = res("users", "広告主・広告会社\n（ブランドセーフティ）")

    platforms >> data("候補動画") >> crawl
    sch >> control() >> crawl
    crawl >> data() >> emb
    archive >> data("映像・音声") >> emb
    archive >> video() >> mcv
    emb >> data() >> vec >> data("類似スコア") >> sfn
    sfn >> alert("証跡") >> lock
    sfn >> alert("削除申請") >> takedown
    sfn >> data() >> quick >> data() >> advertisers
    aibots >> control("HTTP 402\n（価格・条件を提示）") >> waf >> control("許可・課金済みのみ") >> cf >> data() >> origin
    aibots >> data("契約に基づく\n一括提供") >> dxch

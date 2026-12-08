"""09 SOL-14 共同利用基盤のセキュリティ・ガバナンス・運用自動化."""
from awsdiag import alert, aws, backup, control, data, group, new_diagram, res, video

with new_diagram(
    "SOL-14 共同利用基盤のセキュリティ・ガバナンス・運用自動化",
    "09_security_operations",
    subtitle="局ごとにAWSアカウントを分け、統制・検知・復旧を共通化する。少人数の運用を、マネージドサービスとAIエージェントの一次調査で支える",
):
    with group("局・委託先", "onprem"):
        staff = res("users", "局の技術者・委託先\n（シングルサインオン）")
        site = res("building", "局舎・送信所の\nネットワーク・サーバー")

    with group("AWS Organizations（Control Tower のランディングゾーン）", "aws"):
        with group("管理・統制", "account"):
            ct = aws("controltower", "Control Tower\n（ガードレール）")
            org = aws("organizations", "Organizations\n（SCP）")
            idc = aws("identitycenter", "IAM Identity Center\n（権限セット・MFA）")
            bc = aws("billing-conductor", "Billing Conductor\n（局別の費用按分）")
        with group("共有ネットワーク", "group"):
            dx = aws("directconnect", "Direct Connect")
            tgw = aws("transitgateway", "Transit Gateway\n（局別ルートテーブル）")
            nfw = aws("networkfirewall", "Network Firewall")
        with group("ワークロード（共同利用基盤・局別テナント）", "group"):
            edge = aws("shield", "Shield Advanced + WAF\n（配信エッジの防御）")
            work = aws("mediaconnect", "送出・配信ワークロード\n（SOL-01/07 ほか）")
        with group("セキュリティ（監査用アカウント）", "security"):
            gd = aws("guardduty", "GuardDuty\n（脅威検知）")
            insp = aws("inspector", "Inspector\n（脆弱性管理）")
            cont = aws("security-agent", "AWS Continuum\n（旧 Security Agent：\n侵入テスト）")
            hub = aws("securityhub", "Security Hub\n（検出結果の集約）")
            slake = aws("securitylake", "Security Lake\n（CloudTrail 等のログ集約）")
            det = aws("detective", "Detective\n（原因の調査）")
            sir = aws("security-incident-response", "Security Incident Response\n（インシデント対応支援）")
        with group("運用・復旧", "data"):
            cw = aws("cloudwatch", "CloudWatch\n（メトリクス・ログ）")
            dev = aws("devops-agent", "AWS DevOps Agent\n（障害の一次調査）")
            bkp = aws("backup", "AWS Backup\n（論理エアギャップ保管庫）")
            drs = aws("drs", "Elastic Disaster Recovery\n（オンプレサーバーの復旧）")

    ops = res("users", "運用担当（少人数）")

    staff >> control("SSO") >> idc >> control("権限") >> work
    site >> video() >> dx >> video() >> tgw >> video() >> nfw >> video() >> work
    edge >> control("保護") >> work
    ct >> control() >> org
    org >> control("SCP", constraint="false") >> work
    work >> data("ログ") >> slake >> data() >> det
    gd >> alert() >> hub
    insp >> alert() >> hub
    cont >> alert("検出結果") >> hub
    hub >> alert("重大な検知") >> sir
    work >> data("メトリクス") >> cw >> alert("アラーム") >> dev >> data("調査結果・対処案") >> ops
    sir >> alert("連絡", constraint="false") >> ops
    work >> backup("バックアップ") >> bkp
    site >> backup("複製") >> drs
    work >> data("使用量", constraint="false") >> bc

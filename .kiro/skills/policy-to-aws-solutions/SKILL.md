---
name: policy-to-aws-solutions
description: >-
  政策・審議会・ヒアリング・RFP などの資料（PDF・テキスト）を読み、課題を ID と出典ページ付きで抽出し、
  各課題を AWS サービスに対応付けたソリューション一覧・詳細・対応表を作る。リージョンの提供状況と
  サービスの提供終了は AWS Knowledge MCP Server（または同梱の CLI）で確認する。放送業界
  （マスター設備、中継局・辺地共聴、同時配信、視聴データ、権利保護、災害報道）の対応表を同梱。
  Use when asked to read documents and propose AWS solutions, a solution list, an issue-to-AWS
  traceability matrix, or a phased roadmap (例:「資料の課題を解決するAWSソリューション一覧を作って」
  「政策資料からAWS構成を提案して」). Does not create AWS resources.
metadata:
  version: "1.0.0"
  updated: "2026-12-08"
---

# 資料から AWS ソリューション一覧を作る

資料に書かれた課題を、出典をたどれる形で AWS のソリューションに対応付けます。AWS リソースは作りません。費用の見積もりは依頼があるときだけ行います（「費用の見積もりを頼まれたら」を参照）。

## 成果物

出力先ディレクトリ（以下 `<out>`）に次のファイルを作ります。

| ファイル | 内容 | ひな形 |
|---|---|---|
| `<out>/02_issues.md` | 入力資料の一覧と課題一覧（ID・出典・種別・AWS で支援できる度合い）、対象外の事項 | `assets/issues-template.md` |
| `<out>/03_aws-solutions.md` | ソリューション一覧、段階案、各ソリューションの詳細、課題との対応表、付録（リージョン・提供終了） | `assets/solutions-template.md` |
| `<out>/04_architecture.md` と図（`.drawio` と PNG） | 構成図と図ごとの説明 | スキル `aws-architecture-diagram` とステアリング `drawio-aws-architecture` |
| `<out>/validation.json` | 整合性チェックの結果 | `scripts/check_traceability.py` |

## 手順

### 0. 範囲を決める

次をユーザーに確認します。答えがない項目は、前提として文書の冒頭に書きます。

- 入力資料（添付、ファイルパス、URL）と、資料に ID（S1, S2, …）を付ける順番
- 出力先 `<out>` と言語（既定は日本語）
- 主系・副系のリージョン（既定は東京 `ap-northeast-1`、大阪 `ap-northeast-3`）
- 範囲外にするもの（既定：構築しない、費用を見積もらない）

### 1. ツールを確かめる

1. AWS Knowledge MCP Server のツール（`aws___search_documentation`、`aws___read_documentation`、`aws___get_regional_availability`、`aws___retrieve_skill`）が使えるかを確認します。
2. 使えない場合は同梱の CLI で同じ操作をします：`python3 <skill>/scripts/aws_knowledge.py --help`（標準ライブラリのみ、認証不要）。設定方法は `references/mcp-setup.md`。
3. 分野に合う AWS 公式スキルを取得します。`search_documentation` を `topics: ["agent_skills"]` で呼び、出てきた `skill_name` をそのまま `retrieve_skill` に渡します。例：`aws-media-services`（映像系）、`aws-well-architected-review`、`waf`（AI クローラー）、`arc-region-switch`（リージョン切替）。

### 2. 課題を抽出する

`references/issue-extraction.md` に従って `<out>/02_issues.md` を書きます。

- 出典はスライドに印字されたページ番号で書きます（PDF のページ番号と違うことがある）。
- 課題は分類記号と番号（A-1, A-2, …）。制度・政策・経営判断が中心の事項は X-n として「対象外」に分けます。
- 数字・固有名詞は資料のとおりに書き、文は短く言い換えます。

### 3. ソリューションを設計する

`references/solution-mapping.md` の手順で `<out>/03_aws-solutions.md` を書きます。

- 分野の対応表（放送なら `references/broadcast-catalog.md`）を出発点にします。対応表は 2026-12-08 時点の情報なので、使う前に手順4で確かめ直します。
- ソリューションは「一緒に作り、一緒に運用する単位」でまとめ、SOL-01 から番号を付けます。
- 各ソリューションに「対応する課題」「構成の要点」「前提・留意点」を書き、パートナー製品が必要な部分と、制度・業界合意が前提の部分を明記します。

### 4. 事実を確かめる（省略しない）

1. リージョン：`aws_knowledge.py availability <主系> <副系> --product "<カタログ上の正確な名前>"`。名前が見つからないときは `aws_knowledge.py catalog <region> | grep -i <語>` で探し、カタログにないサービスは公式のエンドポイント一覧や FAQ で確認します。
2. 生成 AI モデル：モデルカードの Regional availability（In-Region / Geo / Global）を読み、処理が国内に閉じるかを書きます。
3. 提供終了・新規受付停止：`references/lifecycle-watchlist.md` の手順で最新の告知を検索し、該当するサービス・機能を使いません。
4. 新しい機能は What's New の日付と URL を書きます。
5. 調査日を文書の冒頭に書きます。確かめられなかった事項は「要確認」と明記します。

### 5. 構成図を描く

ステアリング `.kiro/steering/drawio-aws-architecture.md` とスキル `aws-architecture-diagram` に従い、draw.io 形式で全体像1枚と、ソリューション（または関連する2〜3個）ごとに1枚描きます。図の定義は Python（`diagrams/specs/`）に書き、`diagrams/build.sh` で draw.io とプレビュー PNG を作ります（ステアリングの自動チェックつき）。`<out>/04_architecture.md` には図ごとに、番号付きの流れの説明と対応課題を書きます。

### 6. 整合性をチェックする

```bash
python3 <skill>/scripts/check_traceability.py \
  --issues <out>/02_issues.md --solutions <out>/03_aws-solutions.md \
  --architecture <out>/04_architecture.md --json <out>/validation.json
```

課題の対応漏れ、未定義の ID、存在しない画像やリンクがあると FAIL になります。PASS になるまで直します。

### 7. 報告する

成果物の場所、確かめた方法（MCP のツール名と調査日）、確かめられなかった事項（料金、法令・技術基準への適合など）を短く報告します。

## 判断の原則

- サービス名・機能・リージョンは、手順4で確かめたものだけを書きます。記憶に頼りません。
- 主系と副系で提供状況が違うサービスは、必ず書き分けます。
- AWS で解決しない事項は「対象外」として正直に分けます。
- 視聴者・利用者の意見（同意、選択の自由など）は、設計上の制約として扱います。

## 費用の見積もりを頼まれたら

このスキルの範囲外です。AWS 公式スキル `estimating-aws-workload-costs`（`retrieve_skill` で取得）と AWS Pricing MCP Server を使い、別の文書にまとめます。

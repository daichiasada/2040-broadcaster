# aws-policy-to-architecture

資料（PDF など）から課題を抽出し、AWS ソリューション一覧と draw.io 構成図を作ります。AWS リソースは作りません。

## 使い分け

- 課題抽出 → ソリューション一覧・対応表: スキル `policy-to-aws-solutions`
- 構成図（draw.io + プレビュー PNG）: スキル `aws-architecture-diagram` とステアリング `drawio-aws-architecture`
- サービスの提供リージョン・提供終了の確認: AWS Knowledge MCP（`aws-knowledge-mcp`）

## 構成図の作り方

1. 図ごとに Python の定義を書く。書き方は `skills/aws-architecture-diagram/examples/*.py` が見本。
2. `skills/aws-architecture-diagram/scripts/gen/` のビルダーを `PYTHONPATH` に通して実行し、`.drawio` を作る。
3. 同じ `gen/check_steering.py` でステアリングの自動チェック、`lib/validate_drawio.py` で検証。
4. `scripts/render-drawio-png.mjs` でプレビュー PNG を作る（Node と Playwright のブラウザが必要）。
5. PNG を目視で確認する。

`examples/build.sh` は 2 〜 4 をまとめた例です。元のリポジトリの配置（`.kiro/skills/...`）を前提にしているため、スキルの導入先に合わせて `SK` と `.tools/env.sh` を直してください。Python 環境は `defusedxml==0.7.1`（`scripts/` のパッチ済みコードが前提）が必要です。

SKILL.md 内の `.kiro/skills/aws-architecture-diagram/...` というパスは、実際のスキルの導入先に読み替えてください。

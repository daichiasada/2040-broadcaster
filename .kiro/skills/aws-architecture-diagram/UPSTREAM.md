# 配布元とこのリポジトリでの変更点

このスキルは AWS Labs の `deploy-on-aws` プラグインに含まれる `aws-architecture-diagram` を取り込んだものです。Apache License 2.0（`LICENSE`、`NOTICE` を同梱）。

| 項目 | 内容 |
|---|---|
| 配布元 | https://github.com/awslabs/agent-plugins （`plugins/deploy-on-aws`） |
| 取り込んだ版 | コミット `2c504df556df2a32a940dc3db7fa4e45e1630660`（2026-12-07） |
| 取り込み日 | 2026-12-08 |
| 取り込んだもの | `skills/aws-architecture-diagram/`（SKILL.md、references/）と、プラグインの `scripts/`（検証・後処理・プレビュー URL）。`scripts/` はこのスキルの下に置いた |

## このリポジトリでの変更

1. `SKILL.md` の `${PLUGIN_ROOT}/scripts/lib/` を、リポジトリ直下からの相対パス `.kiro/skills/aws-architecture-diagram/scripts/lib/` に置き換えた。
2. `scripts/lib/fix_icon_colors.py`、`fix_nesting.py`、`fix_step_badges.py`、`post_process_drawio.py` で、`ET.Element`・`ET.ElementTree`・`ET.indent` を標準ライブラリ `xml.etree.ElementTree`（`_XET`）に置き換えた。配布元のままだと、Python 3.11 と defusedxml 0.7.1（0.8.0rc2 でも同じ）で `AttributeError` になり、後処理が動かない（配布元のフックは失敗を無視するため、気づきにくい）。XML の読み込みは従来どおり defusedxml を使うので、安全性は変わらない。
3. 配布元の `hooks/hooks.json`（Claude Code 用の PostToolUse フック）は取り込んでいない。Kiro では次のコマンドを手動で実行する。

## 使い方（Kiro）

依存パッケージは `defusedxml`（`.tools/venv` に `setup_diagram_env.sh` が入れる）。

```bash
source .tools/env.sh   # 無ければ: bash .kiro/skills/aws-diagrams-ja/scripts/setup_diagram_env.sh

# 後処理（バッジの重なり・外部アクターの位置・凡例の大きさ）と検証、プレビュー URL の生成
echo '{"tool_input":{"file_path":"docs/xxx.drawio"}}' | bash .kiro/skills/aws-architecture-diagram/scripts/validate-drawio.sh

# 検証だけ
python3 .kiro/skills/aws-architecture-diagram/scripts/lib/validate_drawio.py docs/xxx.drawio

# draw.io で開く URL を作る
python3 .kiro/skills/aws-architecture-diagram/scripts/lib/drawio_url.py docs/xxx.drawio
```

PNG・SVG・PDF への書き出しには draw.io デスクトップの CLI が必要です（`references/cli-export.md`）。この環境には入っていません。

## 更新するとき

配布元の新しい版を取り込む場合は、上の「このリポジトリでの変更」の 1 と 2 を当て直してください。配布元が 2 を直していれば、パッチは不要です。

## 他のスキルとの関係

- `aws-diagrams-ja`：Python の `diagrams` で PNG を作るスキル。編集できない画像でよいとき、日本語ラベルの図を素早く作るときに使う。
- `aws-architecture-diagram`（このスキル）：draw.io で編集できる `.drawio` を作る。公式アイコンのシェイプ名と配置ルールに沿って検証できる。

## このリポジトリで追加したファイル

- `scripts/gen/drawio_builder.py`: ステアリング（`.kiro/steering/drawio-aws-architecture.md`）に沿った配置で draw.io を生成するビルダー。アイコンはカテゴリのコンテナで囲まず、48x48 で直接配置する（上流スキルとの違い。ステアリングを優先）。
- `scripts/gen/check_steering.py`: ステアリングの確認項目を自動で調べるチェッカー。
- `scripts/render-drawio-png.mjs`: draw.io CLI が使えない環境向けの PNG 描画（Playwright と viewer.diagrams.net を使用）。
- 使い方は `diagrams/build.sh` を参照。

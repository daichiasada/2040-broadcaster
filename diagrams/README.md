# diagrams

構成図（draw.io）の生成元です。説明は [docs/04_architecture.md](../docs/04_architecture.md) にあります。

| 場所 | 内容 |
|---|---|
| `specs/*.py` | 図1枚ごとの定義（アイコン、位置、線、ラベル、注記） |
| `build.sh` | 定義 → `docs/*.drawio` → ステアリングのチェック → draw.io の検証 → `docs/img/*.png` |
| `../docs/*.drawio` | 生成された構成図（draw.io で開いて編集できる） |
| `../docs/img/*.png` | プレビュー画像（Markdown に埋め込み） |

## 再生成

リポジトリのルートで実行します。初回は Python 環境（`.tools/`、gitignore 済み）が必要です。

```bash
bash diagrams/build.sh                      # 全部
bash diagrams/build.sh sol07-vod-catchup    # 1枚だけ
SKIP_PNG=1 bash diagrams/build.sh           # PNG を作らない
```

作図ルールは [`.kiro/steering/drawio-aws-architecture.md`](../.kiro/steering/drawio-aws-architecture.md)、ビルダーとチェッカーは [`.kiro/skills/aws-architecture-diagram/scripts/gen/`](../.kiro/skills/aws-architecture-diagram/scripts/gen/) にあります。PNG は draw.io CLI がない環境のため、viewer.diagrams.net を Playwright で描画して作っています。

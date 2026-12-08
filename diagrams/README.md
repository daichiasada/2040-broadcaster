# diagrams

構成図のソース（`src/`）と描画結果（`out/`）です。説明は [docs/04_architecture.md](../docs/04_architecture.md) にあります。

## 再生成

リポジトリのルートで実行します。初回は Graphviz・日本語フォント・`diagrams`・AWS 公式アイコンを `.tools/`（gitignore 済み）に用意するため、20秒ほどかかります。

```bash
bash .kiro/skills/aws-diagrams-ja/scripts/render_diagrams.sh
```

1枚だけ描き直す場合：

```bash
bash .kiro/skills/aws-diagrams-ja/scripts/render_diagrams.sh diagrams/src/05_simulcast_vod_rights.py
```

## 構成

| ファイル | 内容 |
|---|---|
| `src/00_overview.py` | 全体像 |
| `src/01_cloud_master.py` | SOL-01/02 共同利用型クラウドマスターと映像素材の共有 |
| `src/02_bcp_disaster_radio.py` | SOL-03/06 災害時 BCP・災害情報の自動化・ラジオ IP 配信 |
| `src/03_broadband_substitution.py` | SOL-04 ブロードバンド代替配信 |
| `src/04_relay_monitoring_planning.py` | SOL-05 中継局・共聴施設の遠隔監視と廃局判断 |
| `src/05_simulcast_vod_rights.py` | SOL-07/08 同時・見逃し配信と権利制御 |
| `src/06_viewing_data.py` | SOL-09/10 視聴データとレコメンド・優先表示 |
| `src/07_content_protection.py` | SOL-11/12 違法アップロード検知と AI 対価還元 |
| `src/08_newsroom_archive_ai.py` | SOL-13 ニュース・アーカイブ AI |
| `src/09_security_operations.py` | SOL-14 セキュリティ・ガバナンス・運用 |

共通スタイルとアイコンの読み込みは [`.kiro/skills/aws-diagrams-ja/scripts/awsdiag.py`](../.kiro/skills/aws-diagrams-ja/scripts/awsdiag.py) にあります。

アイコンは AWS 公式の [AWS Architecture Icons](https://aws.amazon.com/architecture/icons/)（2026-07-31 版）を描画時にダウンロードして使っており、リポジトリには含めていません。送信所と共聴施設のアイコンはこのリポジトリで作成したものです（`.kiro/skills/aws-diagrams-ja/assets/icons/`）。

"""diagrams/specs/*.py から docs/04_architecture.md を作る（図の流れと注記を抜き出す）。

使い方: python3 diagrams/gen_architecture_doc.py   （リポジトリのルートで実行）
"""
import glob
import os
import re

files = sorted(glob.glob("diagrams/specs/*.py"))
order = ["overview"] + [f"sol{n:02d}" for n in range(1, 15)]
files.sort(key=lambda f: (order.index(os.path.basename(f).split("-")[0]), f))
out = [
    "# 04 構成図", "",
    "[03 AWS ソリューション一覧](03_aws-solutions.md) の構成を図にしました。図は draw.io 形式（`docs/*.drawio`）で、プレビュー画像（`docs/img/*.png`）を本文に埋め込んでいます。作図ルールはステアリング [`.kiro/steering/drawio-aws-architecture.md`](../.kiro/steering/drawio-aws-architecture.md) に従っています。", "",
    "ソースは [`diagrams/specs/`](../diagrams/specs/) の Python です。`bash diagrams/build.sh` で draw.io と PNG を作り直し、ステアリングの自動チェックと draw.io の検証も実行します。この文書は `python3 diagrams/gen_architecture_doc.py` で作り直せます。手順は [diagrams/README.md](../diagrams/README.md) にあります。", "",
    "線の種類は図ごとの凡例を見てください。実線が主な流れ、破線が非同期・制御・補助の流れ、点線が統制ルールの適用です。", "",
    "| 図 | 内容 | ソリューション |", "|---|---|---|",
]
body = []
for f in files:
    s = open(f, encoding="utf8").read()
    name = os.path.basename(f)[:-3]
    title, sub = re.search(r'Diagram\(\s*"[^"]+",\s*"([^"]+)",\s*"([^"]+)"', s).groups()
    nodes = {m.group(1): m.group(2) for m in re.finditer(r'd\.node\("([^"]+)",\s*"[^"]+",\s*"([^"]+)"', s)}
    edges = re.findall(r'd\.edge\("([^"]+)",\s*"([^"]+)",\s*"([^"]+)"', s)
    notes = re.findall(r'"((?:目的|設計判断|対応|注記|補足|要確認|留意)[^"]*)"', s)
    sols = sorted(set(re.findall(r"SOL-\d\d", notes[-1])))
    sol = "SOL-01〜14" if name.startswith("overview") else "、".join(sols)
    out.append(f"| [{title.split(' - ')[0]}](#{name}) | {sub} | {sol} |")
    b = [f"## {title}", f'<a id="{name}"></a>', "", f"![{title}](img/{name}.png)", "",
         f"draw.io ファイル: [{name}.drawio]({name}.drawio)", "", sub + "。", "", "流れ：", ""]
    for i, (a, c, label) in enumerate(edges, 1):
        b.append(f"{i}. {nodes.get(a, a)} → {nodes.get(c, c)}（{label}）")
    b.append("")
    for n in notes:
        b.append("- " + n.replace(" / 更新: 2026-12-08", ""))
    b.append("")
    body += b
open("docs/04_architecture.md", "w", encoding="utf8").write("\n".join(out + [""] + body))

#!/usr/bin/env python3
"""Check .drawio files against .kiro/steering/drawio-aws-architecture.md.

Local addition to the aws-architecture-diagram skill. It automates the steering's mandatory
"生成後の整合性チェック" (coordinate / scope / layout / visibility checks) and the anti-pattern list.
The upstream validator (scripts/lib/validate_drawio.py) checks XML and shape names; run both.

Usage: python3 check_steering.py docs/*.drawio
Exit code 0 = PASS (warnings allowed), 1 = at least one ERROR.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import defusedxml.ElementTree as ET

ICON = 48
LABEL_ZONE = 36
ACTORS = {"users", "client", "mobile_client", "camera", "servers", "traditional_server", "corporate_data_center",
          "office_building", "generic_application", "documents", "document", "internet", "globe", "alert"}
GLOBAL_OUTSIDE_REGION = {"route_53", "cloudfront", "identity_and_access_management", "organizations"}
GLOBAL_ALLOWED = GLOBAL_OUTSIDE_REGION | {"waf", "shield", "application_recovery_controller", "direct_connect", "marketplace"}
VPC_ONLY = {"ec2", "elastic_load_balancing", "rds", "ecs", "eks", "fargate", "nat_gateway"}
NOT_IN_VPC = {"s3", "dynamodb", "cloudwatch_2", "cloudtrail", "config", "sns", "sqs", "glacier", "kinesis_data_streams", "kinesis_data_firehose", "athena", "glue", "lake_formation"}
AMBIGUOUS = {"uses", "calls", "use", "call", "send", "route"}
CONFIG_VALUE = re.compile(
    r"arn:aws|\b\d{1,3}(\.\d{1,3}){3}\b|/\d{1,2}\b|:\d{2,5}\b|\d+\s?(Mbps|Gbps|kbps|MB|GB|TB|KB|秒|ミリ秒|分|時間|日間|回|RPS|vCPU|MiB|GiB)",
    re.I)


def style_dict(style: str) -> dict[str, str]:
    d: dict[str, str] = {}
    for part in style.split(";"):
        if "=" in part:
            k, v = part.split("=", 1)
            d[k] = v
        elif part:
            d[part] = ""
    return d


def text_width(text: str, size: float) -> float:
    plain = re.sub(r"<[^>]+>", "", text.replace("<br>", " "))
    return sum(size * (1.0 if ord(c) > 0x2E80 else 0.56) for c in plain)


def rects_overlap(a, b, pad=0.0) -> bool:
    return not (a[2] + pad <= b[0] or b[2] + pad <= a[0] or a[3] + pad <= b[1] or b[3] + pad <= a[1])


def seg_hits_rect(p, q, r) -> bool:
    x1, y1, x2, y2 = min(p[0], q[0]), min(p[1], q[1]), max(p[0], q[0]), max(p[1], q[1])
    return not (x2 <= r[0] or r[2] <= x1 or y2 <= r[1] or r[3] <= y1)


def check(path: Path) -> tuple[list[str], list[str], dict]:
    errors: list[str] = []
    warns: list[str] = []
    raw = path.read_text(encoding="utf-8")
    name = path.name

    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*\.drawio", name):
        errors.append("ファイル名は kebab-case（例 order-api-event-flow.drawio）")
    if re.search(r"<!--.*?--.*?-->", raw, re.S):
        errors.append("XMLコメント内に -- がある")
    if "background=" in raw.split("<root>")[0]:
        errors.append("mxGraphModel に background 属性がある")
    if "image=img/lib/aws4" in raw:
        errors.append("image=img/lib/aws4 スタイルは使えない")
    if "fontColor=#AAB7B8" in raw:
        errors.append("fontColor=#AAB7B8 は使えない")
    for i, line in enumerate(raw.splitlines(), 1):
        if line.count("<mxCell") > 1:
            errors.append(f"line {i}: 1行に複数の mxCell")
    if raw.lstrip().startswith("<?xml") is False and "<mxfile" not in raw[:200]:
        errors.append("mxfile で始まっていない")

    root = ET.fromstring(raw)
    model = root.find(".//mxGraphModel")
    if model is None:
        return ["mxGraphModel が見つからない"], warns, {}
    if model.get("grid") != "0" or model.get("page") != "0":
        errors.append("mxGraphModel は grid=0, page=0")
    if root.find(".//diagram").text and root.find(".//diagram").text.strip():
        errors.append("圧縮された diagram コンテンツ")

    cells: dict[str, dict] = {}
    for c in root.iter("mxCell"):
        cid = c.get("id")
        g = c.find("mxGeometry")
        cells[cid] = dict(el=c, style=style_dict(c.get("style", "")), raw_style=c.get("style", ""), parent=c.get("parent"),
                          value=c.get("value", ""), vertex=c.get("vertex") == "1", edge=c.get("edge") == "1", geom=g,
                          source=c.get("source"), target=c.get("target"))
        if re.fullmatch(r"cell-\d+", cid or ""):
            errors.append(f"{cid}: ランダムなCell ID")

    def abs_xy(cid: str) -> tuple[float, float]:
        x = y = 0.0
        cur = cid
        while cur and cur in cells:
            g = cells[cur]["geom"]
            if g is not None and g.get("x") is not None and cells[cur]["vertex"]:
                x += float(g.get("x", 0))
                y += float(g.get("y", 0))
            cur = cells[cur]["parent"]
        return x, y

    def size(cid: str) -> tuple[float, float]:
        g = cells[cid]["geom"]
        return float(g.get("width", 0)), float(g.get("height", 0))

    def ancestors(cid: str) -> list[str]:
        out, cur = [], cells[cid]["parent"]
        while cur in cells:
            out.append(cur)
            cur = cells[cur]["parent"]
        return out

    icons: dict[str, dict] = {}
    groups: dict[str, dict] = {}
    for cid, c in cells.items():
        st = c["style"]
        if not c["vertex"]:
            continue
        if "grIcon" in st:
            groups[cid] = dict(kind=st["grIcon"].replace("mxgraph.aws4.", ""), **c)
        elif st.get("shape", "").startswith("mxgraph.aws4.") and st.get("shape") != "mxgraph.aws4.group":
            res = st.get("resIcon", st["shape"]).replace("mxgraph.aws4.", "")
            icons[cid] = dict(res=res, **c)

    cloud = next((g for g in groups if groups[g]["kind"] == "group_aws_cloud"), None)
    office = next((g for g in groups if groups[g]["kind"] == "group_corporate_data_center"), None)
    regions = [g for g in groups if groups[g]["kind"] == "group_region"]
    vpcs = [g for g in groups if groups[g]["kind"] == "group_vpc2"]
    if not cloud:
        errors.append("AWS Cloud グループ（アカウント境界）がない")
        return errors, warns, {}
    cx0, cy0 = abs_xy(cloud)
    cw, ch = size(cloud)

    # title / legend / notes
    if "title-text" not in cells or "fontSize=30" not in cells["title-text"]["raw_style"] or "fontStyle=1" not in cells["title-text"]["raw_style"]:
        errors.append("タイトル（30px bold）がない")
    if "subtitle-text" not in cells:
        warns.append("サブタイトルがない")
    edges = [c for c in cells.values() if c["edge"] and c["source"] and c["target"]]
    styles_used = {("dashed" if "dashPattern" not in e["raw_style"] else "dotted") for e in edges if "dashed=1" in e["raw_style"]}
    if styles_used and "legend-box" not in cells:
        errors.append("破線・点線を使っているのに凡例がない")
    if "notes-separator" not in cells or "notes-text" not in cells:
        errors.append("補足説明エリアがない")
    else:
        sep_y = abs_xy("notes-separator")[1]
        if abs(sep_y - (cy0 + ch + 30)) > 1:
            errors.append(f"補足説明の区切り線Y={sep_y} は 図本体の下端+30 ({cy0 + ch + 30}) と一致しない")
        if "CCCCCC" not in cells["notes-separator"]["raw_style"]:
            errors.append("区切り線は strokeColor=#CCCCCC")
        if abs(size("notes-separator")[0] - (size(cloud)[0] + 0)) > 10**6:  # width check below
            pass

    # fonts
    for cid, c in cells.items():
        if cid in ("0", "1"):
            continue
        if (c["value"] or "text" in c["style"] or c["vertex"]) and "fontFamily=Helvetica" not in c["raw_style"]:
            errors.append(f"{cid}: fontFamily=Helvetica がない")

    # groups
    if cells[cloud]["style"].get("container") != "1":
        errors.append("AWS Cloud は container=1")
    for r in regions:
        if cells[r]["style"].get("container") != "0":
            errors.append(f"{r}: Region は container=0")
    for gid, g in groups.items():
        if "light-dark(" not in g["raw_style"] and g["style"].get("fillColor") != "none":
            errors.append(f"{gid}: 構造要素の fillColor に light-dark() を使う")
        fc, sc = g["style"].get("fontColor"), g["style"].get("strokeColor")
        if gid in regions and fc != sc:
            errors.append(f"{gid}: グループの fontColor は strokeColor に合わせる")

    # group label fit and spacing below the Cloud label
    for gid in groups:
        gw_, gh_ = size(gid)
        lab = re.sub(r"<[^>]+>", "", cells[gid]["value"])
        if text_width(lab, 14) + 60 > gw_:
            errors.append(f"{gid}: グループラベル『{lab}』が幅 {gw_:.0f}px に収まらない")
    for gid in regions + vpcs:
        if abs_xy(gid)[1] < cy0 + 40:
            errors.append(f"{gid}: AWS Cloud のラベルと近すぎる（上端から {abs_xy(gid)[1] - cy0:.0f}px）")
        if not (abs_xy(gid)[0] > cx0 and abs_xy(gid)[0] + size(gid)[0] < cx0 + cw):
            errors.append(f"{gid}: AWS Cloud の外にはみ出している")

    # office vs cloud alignment
    ox0 = oy0 = ow = oh = None
    if office:
        ox0, oy0 = abs_xy(office)
        ow, oh = size(office)
        if abs(oy0 - cy0) > 1 or abs(oh - ch) > 1:
            errors.append(f"Office と AWS Cloud の上端・高さが一致しない (office y={oy0},h={oh} / cloud y={cy0},h={ch})")
        if ox0 + ow > cx0:
            errors.append("Office が AWS Cloud と重なっている")

    # icon geometry + scope
    abs_icons: dict[str, dict] = {}
    for iid, ic in icons.items():
        x, y = abs_xy(iid)
        w, h = size(iid)
        if abs(w - ICON) > 0.5 or abs(h - ICON) > 0.5:
            errors.append(f"{iid}: アイコンは 48x48")
        res = ic["res"]
        is_actor = res in ACTORS
        anc = ancestors(iid)
        in_cloud = cloud in anc
        in_office = office in anc if office else False
        center = (x + w / 2, y + h / 2)
        in_region = [r for r in regions if abs_xy(r)[0] < center[0] < abs_xy(r)[0] + size(r)[0] and abs_xy(r)[1] < center[1] < abs_xy(r)[1] + size(r)[1]]
        if is_actor and in_cloud:
            errors.append(f"{iid}: 外部アクター（{res}）が AWS Cloud 内にある")
        if not is_actor and not in_cloud:
            # services outside the cloud are third-party / external destinations or Office-side devices
            if x < cx0 + 0.5 and not in_office and not is_actor:
                warns.append(f"{iid}: AWSサービス（{res}）が AWS Cloud の外にある（外部連携先なら可）")
            elif x > cx0 + cw and not is_actor:
                warns.append(f"{iid}: 右側の外部連携先に AWS アイコン（{res}）を使っている")
        if not is_actor and in_cloud:
            if res in GLOBAL_OUTSIDE_REGION and in_region:
                errors.append(f"{iid}: グローバルサービス（{res}）が Region 内にある")
            if res not in GLOBAL_ALLOWED and regions and not in_region:
                errors.append(f"{iid}: リージョナルサービス（{res}）が Region の外にある")
            in_vpc = [v for v in vpcs if v in anc]
            if res in VPC_ONLY and not in_vpc:
                errors.append(f"{iid}: VPC 内サービス（{res}）が VPC の外にある")
            if res in NOT_IN_VPC and in_vpc:
                errors.append(f"{iid}: リージョナルサービス（{res}）が VPC 内にある")
        if not is_actor and not in_cloud and x > cx0 + cw:
            if any(g for g in groups if g not in (cloud, office) and abs_xy(g)[0] < x < abs_xy(g)[0] + size(g)[0] and groups[g]["kind"] not in ("group_region",)):
                errors.append(f"{iid}: サードパーティをグループで囲んでいる")
        abs_icons[iid] = dict(cx=center[0], cy=center[1], x=x, y=y, res=res, value=ic["value"])

    # office-side icons must be in office; left-most actors
    if office:
        for iid, a in abs_icons.items():
            if a["res"] in ACTORS and a["x"] < cx0 and office not in ancestors(iid) and a["x"] + ICON > ox0 - 1 and a["x"] < ox0 + ow:
                errors.append(f"{iid}: Office グループの親になっていない")

    # padding symmetry
    def padding(gid, members):
        if not members:
            return None
        gx, gy = abs_xy(gid)
        gw, gh = size(gid)
        left = min(a["x"] for a in members) - gx
        right = gx + gw - max(a["x"] + ICON for a in members)
        return left, right
    in_g = lambda gid: [a for a in abs_icons.values()  # noqa: E731
                        if abs_xy(gid)[0] <= a["x"] and a["x"] + ICON <= abs_xy(gid)[0] + size(gid)[0]
                        and abs_xy(gid)[1] <= a["y"] and a["y"] + ICON <= abs_xy(gid)[1] + size(gid)[1]]
    for gid in [cloud] + ([office] if office else []) + regions + vpcs:
        p = padding(gid, in_g(gid))
        if p and abs(p[0] - p[1]) > 3:
            errors.append(f"{gid}: 内側パディングが左右不均等（左 {p[0]:.0f} / 右 {p[1]:.0f}）")
    for i, r1 in enumerate(regions):
        for r2 in regions[i + 1:]:
            b1 = (*abs_xy(r1), abs_xy(r1)[0] + size(r1)[0], abs_xy(r1)[1] + size(r1)[1])
            b2 = (*abs_xy(r2), abs_xy(r2)[0] + size(r2)[0], abs_xy(r2)[1] + size(r2)[1])
            if rects_overlap(b1, b2):
                errors.append(f"{r1} と {r2} の Region が重なっている")

    # edges
    node_rect = {}   # id -> list of rects (icon body, label area under the icon)
    for iid, a in abs_icons.items():
        lines = [re.sub(r"<[^>]+>", "", s) for s in re.split(r"<div>|</div>", a["value"]) if s.strip()]
        lw = max([text_width(s, 10) for s in lines] + [ICON])
        nlines = max(len(lines), 1)
        node_rect[iid] = [(a["x"], a["y"], a["x"] + ICON, a["y"] + ICON),
                          (a["cx"] - lw / 2, a["y"] + ICON, a["cx"] + lw / 2, a["y"] + ICON + 3 + 13 * nlines)]
    label_boxes = []
    by_src: dict[str, list] = {}
    pair_seen = set()
    n_straight = n_bent = 0
    for e in edges:
        eid = [k for k, v in cells.items() if v is e][0]
        s, t = e["source"], e["target"]
        if s not in abs_icons or t not in abs_icons:
            if s not in cells or t not in cells:
                errors.append(f"{eid}: source/target が存在しない")
            else:
                errors.append(f"{eid}: エッジはサービスアイコンに接続する（コンテナ不可）")
            continue
        st = e["style"]
        if st.get("edgeStyle") != "orthogonalEdgeStyle":
            errors.append(f"{eid}: orthogonalEdgeStyle を使う")
        A, B = abs_icons[s], abs_icons[t]
        ey = float(st.get("exitY", 0.5)); ny = float(st.get("entryY", 0.5))
        p0 = (A["x"] + ICON, A["y"] + ey * ICON)
        p1 = (B["x"], B["y"] + ny * ICON)
        dx = B["cx"] - A["cx"]
        if dx < 0:
            errors.append(f"{eid}: 右→左のエッジ（フロー方向が統一されていない）")
        if abs(dx) < 1:
            warns.append(f"{eid}: 縦方向のエッジ")
            n_bent += 1
        elif dx < 180 - 0.5:
            errors.append(f"{eid}: 接続アイコン間の距離が180px未満 ({dx:.0f}px)")
        wp = e["geom"].find("Array") if e["geom"] is not None else None
        if wp is not None:
            pts = [p0] + [(float(m.get("x")), float(m.get("y"))) for m in wp.findall("mxPoint")] + [p1]
            n_bent += 1
        elif abs(p0[1] - p1[1]) < 0.6:
            pts = [p0, p1]
            n_straight += 1
        else:
            mx = (p0[0] + p1[0]) / 2
            pts = [p0, (mx, p0[1]), (mx, p1[1]), p1]
            n_bent += 1
            if abs(A["cy"] - B["cy"]) < 10 and abs(A["cy"] - B["cy"]) > 0.5:
                errors.append(f"{eid}: 横並びのはずのアイコンのYがずれている")
        for iid, rs in node_rect.items():
            if iid in (s, t):
                continue
            if any(seg_hits_rect(a, b, r) for r in rs for a, b in zip(pts, pts[1:])):
                errors.append(f"{eid}: 無関係な図形 {iid} を横切る")
        by_src.setdefault(s, []).append((eid, ey, "exit"))
        by_src.setdefault(t, []).append((eid, ny, "entry"))
        # label
        lab = next((k for k, v in cells.items() if v["parent"] == eid and v["vertex"]), None)
        if lab:
            lc = cells[lab]
            if lc["el"].get("connectable") != "0":
                errors.append(f"{lab}: エッジラベルは connectable=0")
            g = lc["geom"]
            if g is None or g.get("relative") != "1" or float(g.get("x", 0)) != 0:
                errors.append(f"{lab}: エッジラベルは relative=1, x=0（中央）")
            text = lc["value"]
            if text.strip().lower() in AMBIGUOUS:
                errors.append(f"{lab}: 曖昧なラベル '{text}'")
            if CONFIG_VALUE.search(text):
                errors.append(f"{lab}: 設定値らしき記載 '{text}'")
            lw = text_width(text, 11)
            gap = abs(dx) - ICON - 8 if abs(dx) > 1 else 1e9
            straight = wp is None and abs(p0[1] - p1[1]) < 0.6
            if straight and lw + 30 > gap:
                errors.append(f"{lab}: ラベルが長く矢印の前後に余白が残らない（{lw:.0f}px + 30 > すき間 {gap:.0f}px）")
            elif lw > gap:
                warns.append(f"{lab}: ラベルが長い（{lw:.0f}px > すき間 {gap:.0f}px）")
            # position: midpoint along polyline
            total = sum(abs(b[0] - a[0]) + abs(b[1] - a[1]) for a, b in zip(pts, pts[1:]))
            walk, mid = 0.0, pts[0]
            for a, b in zip(pts, pts[1:]):
                seg = abs(b[0] - a[0]) + abs(b[1] - a[1])
                if walk + seg >= total / 2:
                    f = (total / 2 - walk) / seg if seg else 0
                    mid = (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)
                    break
                walk += seg
            dyoff = float(g.get("y", 0)) if g is not None else 0
            box = (mid[0] - lw / 2, mid[1] + dyoff - 7, mid[0] + lw / 2, mid[1] + dyoff + 7)
            label_boxes.append((lab, box))
            for iid, rs in node_rect.items():
                if any(rects_overlap(box, r) for r in rs):
                    errors.append(f"{lab}: ラベルが {iid} と重なる")
            key = (s, text)
            if key in pair_seen and text:
                errors.append(f"{lab}: 同一ソースから同じラベル '{text}' を繰り返している")
            pair_seen.add(key)
        elif e["el"].get("value") == "":
            warns.append(f"{eid}: ラベルがない")
    # group label bands (top-left label of every group) must stay clear of edge labels and icons
    for gid in groups:
        gx, gy = abs_xy(gid)
        lab = re.sub(r"<[^>]+>", "", cells[gid]["value"])
        band = (gx, gy, gx + text_width(lab, 14) + 45, gy + 28)
        for lb, box in label_boxes:
            if rects_overlap(box, band):
                errors.append(f"{lb}: ラベルがグループ {gid} の見出し『{lab}』と重なる")
        for iid, rs in node_rect.items():
            if any(rects_overlap(r, band) for r in rs):
                errors.append(f"{iid}: アイコン/ラベルがグループ {gid} の見出し『{lab}』と重なる")
    for i, (a, ba) in enumerate(label_boxes):
        for b, bb in label_boxes[i + 1:]:
            if rects_overlap(ba, bb):
                errors.append(f"{a} と {b}: ラベル同士が重なる")
    for nid, items in by_src.items():
        for side in ("exit", "entry"):
            ys = sorted(y for _, y, k in items if k == side)
            for a, b in zip(ys, ys[1:]):
                if b - a < 0.149:
                    errors.append(f"{nid}: {side} ポイントが近すぎる（{a}, {b}）")
    # icon labels overlap
    ids = list(node_rect)
    for i, a in enumerate(ids):
        for b in ids[i + 1:]:
            if any(rects_overlap(r1, r2) for r1 in node_rect[a] for r2 in node_rect[b]):
                errors.append(f"{a} と {b}: アイコン/ラベルが重なる")

    # notes & text checks
    for cid in ("title-text", "subtitle-text", "notes-text", "legend-text-solid", "legend-text-dashed", "legend-text-dotted"):
        if cid in cells and CONFIG_VALUE.search(re.sub(r"<[^>]+>", " ", cells[cid]["value"])):
            errors.append(f"{cid}: 設定値らしき記載: {CONFIG_VALUE.search(cells[cid]['value']).group(0)}")
    for iid, a in abs_icons.items():
        if CONFIG_VALUE.search(re.sub(r"<[^>]+>", " ", a["value"])):
            errors.append(f"{iid}: 設定値らしき記載: {CONFIG_VALUE.search(a['value']).group(0)}")
        if "<i>" not in a["value"] and a["res"] not in ACTORS:
            pass
    stats = dict(icons=len(abs_icons), edges=len(edges), straight=n_straight, bent=n_bent, regions=len(regions))
    return errors, warns, stats


def main() -> int:
    files = [Path(a) for a in sys.argv[1:] if not a.startswith("-")]
    if not files:
        print(__doc__)
        return 2
    total_err = 0
    for f in files:
        errs, warns, stats = check(f)
        total_err += len(errs)
        status = "PASS" if not errs else "FAIL"
        print(f"{status} {f.name}  {stats}")
        for e in errs:
            print(f"   ERROR {e}")
        for w in warns:
            print(f"   warn  {w}")
    print(f"\n{len(files)} files, {total_err} errors")
    return 1 if total_err else 0


if __name__ == "__main__":
    sys.exit(main())

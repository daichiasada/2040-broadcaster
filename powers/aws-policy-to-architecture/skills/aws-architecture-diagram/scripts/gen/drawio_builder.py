#!/usr/bin/env python3
"""Generate steering-compliant draw.io AWS architecture diagrams from a compact spec.

Local addition to the aws-architecture-diagram skill (not part of the upstream plugin).
It encodes the rules of .kiro/steering/drawio-aws-architecture.md so that the same layout
rules are applied to every diagram:

  * left -> right flow, icons on a grid (180 px / 120 px; 220 px / 160 px for 13+ services)
  * "Office" group (group_corporate_data_center) on the left, same top and height as the AWS Cloud group
  * AWS Cloud group around all AWS services; Region group is decoration only (container=0)
  * global services inside the AWS Cloud but outside the Region box
  * third-party / external destinations on the right as single icons (no group)
  * 48x48 icons without category containers, Helvetica, light-dark() fills
  * orthogonal edges, straight horizontal where rows match, exit/entry points spread
  * title block, legend to the right of the title, supplementary area below a separator

Usage in a spec file:

    from drawio_builder import Diagram
    d = Diagram("sol01-cloud-master", "SOL-01 クラウドマスター - 番組送出の切替",
                "subtitle", region_labels={"tokyo": "Region: 東京 (ap-northeast-1)"})
    d.node("studio", "servers", "ローカル局スタジオ", col=0, row=0, scope="office")
    d.node("router", "elemental_mediaconnect", "MediaConnect Router", "切替・分配", col=1, row=0, scope="region:tokyo")
    d.edge("studio", "router", "SRT", style="solid")
    d.note(["目的: ...", "設計判断: ..."])
    d.write("docs/sol01-cloud-master.drawio")
"""
from __future__ import annotations

import json
import re
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from pathlib import Path

REGISTRY = json.loads((Path(__file__).resolve().parent.parent / "lib" / "aws4-shapes.json").read_text())["categories"]

ICON = 48
FONT = "Helvetica"
OFFICE_FILL = "#232F3D"
OFFICE_PAD = 45       # icon edge -> Office group edge
CLOUD_PAD = 60        # icon edge -> AWS Cloud group edge (leaves room for Region / VPC boxes)
REGION_PAD_X = 25     # icon edge -> Region box edge
CLOUD_TOP = 150
LABEL_ZONE = 36       # height of the label under an icon (name + italic sub label)
ACTOR_SHAPES = {      # general icons: dark fill (see upstream xml-templates-structure.md)
    "users", "client", "mobile_client", "camera", "servers", "traditional_server", "corporate_data_center",
    "office_building", "generic_application", "documents", "document", "internet", "globe", "alert",
}
FLAT_SHAPES = {       # sub-resource stencils drawn without resourceIcon: shape -> fill
    "s3_vectors": "#3F8624",
    "mediaconnect_gateway": "#ED7100",
}
SHAPE_ALIAS = {"opensearch_service": "elasticsearch_service"}
PTS = "points=[[0,0,0],[0.25,0,0],[0.5,0,0],[0.75,0,0],[1,0,0],[0,1,0],[0.25,1,0],[0.5,1,0],[0.75,1,0],[1,1,0],[0,0.25,0],[0,0.5,0],[0,0.75,0],[1,0.25,0],[1,0.5,0],[1,0.75,0]]"
GPTS = "points=[[0,0],[0.25,0],[0.5,0],[0.75,0],[1,0],[1,0.25],[1,0.5],[1,0.75],[1,1],[0.75,1],[0.5,1],[0.25,1],[0,1],[0,0.75],[0,0.5],[0,0.25]]"

EDGE_STYLES = {
    "solid": "",
    "dashed": "dashed=1;",
    "dotted": "dashed=1;dashPattern=1 3;",
}
DEFAULT_LEGEND = {
    "solid": "実線: 主要なデータ・映像の流れ",
    "dashed": "破線: 非同期・テレメトリ",
    "dotted": "点線: 制御・管理・待機系",
}


def text_width(text: str, size: float) -> float:
    """Rough rendered width of a line of text (Helvetica / CJK fallback)."""
    plain = re.sub(r"<[^>]+>", "", text)
    return sum(size * (1.0 if ord(c) > 0x2E80 else 0.56) for c in plain)


def shape_fill(shape: str) -> tuple[str, str]:
    """Return (kind, fillColor) for a shape name; kind is 'service', 'actor' or 'flat'."""
    shape = SHAPE_ALIAS.get(shape, shape)
    if shape in ACTOR_SHAPES:
        return "actor", OFFICE_FILL
    if shape in FLAT_SHAPES:
        return "flat", FLAT_SHAPES[shape]
    for cat, v in REGISTRY.items():
        if cat in ("groups", "sub_resources"):
            continue
        if isinstance(v, dict) and shape in v.get("shapes", []):
            return "service", v["fillColor"]
    raise ValueError(f"unknown AWS4 shape: {shape}")


@dataclass
class Node:
    id: str
    shape: str
    name: str
    sub: str
    col: float
    row: float
    scope: str          # office | left | right | global | region:<key>
    fill: str | None = None
    cx: float = 0.0
    cy: float = 0.0


@dataclass
class Edge:
    src: str
    dst: str
    label: str
    style: str = "solid"
    exit_y: float | None = None
    entry_y: float | None = None
    label_dy: float = 0
    bend: float | None = None   # position (0..1) of the vertical segment inside the gap; None = middle


@dataclass
class Diagram:
    name: str
    title: str
    subtitle: str
    region_labels: dict[str, str] = field(default_factory=dict)
    cloud_label: str = "AWS Cloud"
    office_label: str = "Office"
    legend: dict[str, str] = field(default_factory=dict)
    nodes: list[Node] = field(default_factory=list)
    edges: list[Edge] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)
    vpc_labels: dict[str, str] = field(default_factory=dict)
    pitch_x: int | None = None
    pitch_y: int | None = None

    # ------------------------------------------------------------------ spec API
    def node(self, id: str, shape: str, name: str, sub: str = "", *, col: float, row: float,
             scope: str = "global", fill: str | None = None) -> None:
        if any(n.id == id for n in self.nodes):
            raise ValueError(f"duplicate node id {id}")
        shape_fill(shape)  # validate early
        self.nodes.append(Node(id, shape, name, sub, col, row, scope, fill))

    def edge(self, src: str, dst: str, label: str, style: str = "solid", **kw) -> None:
        self.edges.append(Edge(src, dst, label, style, **kw))

    def note(self, lines: list[str]) -> None:
        self.notes = lines

    # ------------------------------------------------------------------ layout
    def _layout(self) -> dict:
        n_services = len([n for n in self.nodes if n.scope not in ("office", "left", "right")])
        px = self.pitch_x or (220 if len(self.nodes) >= 13 else 180)
        py = self.pitch_y or (160 if len(self.nodes) >= 13 else 120)
        cols = sorted({n.col for n in self.nodes})
        office = [n for n in self.nodes if n.scope == "office"]
        left = [n for n in self.nodes if n.scope == "left"]
        right = [n for n in self.nodes if n.scope == "right"]
        cloud = [n for n in self.nodes if n.scope == "global" or n.scope.startswith(("region:", "vpc:"))]
        if not cloud:
            raise ValueError("diagram has no AWS services")
        has_region = any(n.scope.startswith(("region:", "vpc:")) for n in self.nodes)
        x0 = 50 + (OFFICE_PAD if (office or left) else CLOUD_PAD) + ICON / 2
        min_col = min(n.col for n in self.nodes)
        for n in self.nodes:
            n.cx = x0 + (n.col - min_col) * px
            n.cy = ICON / 2 + n.row * py          # provisional; shifted below
        cloud_left = min(n.cx for n in cloud) - ICON / 2 - CLOUD_PAD
        cloud_right = max(n.cx for n in cloud) + ICON / 2 + CLOUD_PAD

        def label_w(n: Node) -> float:
            lines = [n.name] + ([n.sub] if n.sub else [])
            return max(text_width(t, 10) for t in lines)

        def group_w(label: str) -> float:
            return text_width(label, 14) + 70    # icon + spacingLeft + margin

        vpcs: dict[str, list] = {}
        for vkey in sorted({n.scope for n in self.nodes if n.scope.startswith("vpc:")}):
            members = [n for n in self.nodes if n.scope == vkey]
            lo = min(n.cx - max(ICON, label_w(n)) / 2 for n in members) - 12
            hi = max(n.cx + max(ICON, label_w(n)) / 2 for n in members) + 12
            need = max(hi - lo, group_w(self.vpc_labels.get(vkey, "VPC")))
            mid = (lo + hi) / 2
            vpcs[vkey] = [mid - need / 2, min(n.cy for n in members) - ICON / 2 - 38,
                          mid + need / 2, max(n.cy for n in members) + ICON / 2 + LABEL_ZONE + 8]
        regions: dict[str, list] = {}
        region_keys = {n.scope.split(":")[1] for n in self.nodes if n.scope.startswith(("region:", "vpc:"))}
        for key in sorted(region_keys):
            members = [n for n in self.nodes if n.scope == f"region:{key}" or n.scope.startswith(f"vpc:{key}:")]
            lo = min(n.cx - max(ICON, label_w(n)) / 2 for n in members) - REGION_PAD_X
            hi = max(n.cx + max(ICON, label_w(n)) / 2 for n in members) + REGION_PAD_X
            top = min(n.cy for n in members) - ICON / 2 - 42
            bottom = max(n.cy for n in members) + ICON / 2 + LABEL_ZONE + 14
            for vkey, vb in vpcs.items():
                if vkey.startswith(f"vpc:{key}:"):
                    lo, hi = min(lo, vb[0] - 20), max(hi, vb[2] + 20)
                    top, bottom = min(top, vb[1] - 42), max(bottom, vb[3] + 14)
            icon_lo = min(n.cx for n in members) - ICON / 2
            icon_hi = max(n.cx for n in members) + ICON / 2
            pad = max(icon_lo - lo, hi - icon_hi, (group_w(self.region_labels.get(key, "Region")) - (icon_hi - icon_lo)) / 2)
            regions[key] = [icon_lo - pad, top, icon_hi + pad, bottom]
        # shift everything down so the highest group/icon sits 44 px below the top of the AWS Cloud group
        tops = [r[1] for r in regions.values()] + [v[1] for v in vpcs.values()] + [n.cy - ICON / 2 for n in cloud]
        shift = CLOUD_TOP + 44 - min(tops)
        for n in self.nodes:
            n.cy += shift
        for box in list(regions.values()) + list(vpcs.values()):
            box[1] += shift
            box[3] += shift
        icon_l = min(n.cx for n in cloud) - ICON / 2
        icon_r = max(n.cx for n in cloud) + ICON / 2
        pad_l = max([CLOUD_PAD] + [icon_l - (r[0] - 25) for r in regions.values()])
        pad_r = max([CLOUD_PAD] + [(r[2] + 25) - icon_r for r in regions.values()])
        pad = max(pad_l, pad_r)                       # equal left/right padding around the icons
        cloud_left, cloud_right = icon_l - pad, icon_r + pad
        if office or left:
            lim = max(n.cx for n in (office or left)) + ICON / 2 + (OFFICE_PAD if office else 60)
            need = lim + 30 - cloud_left
            if need > 0:      # keep a 30 px gap between the Office group and the AWS Cloud group
                for n in self.nodes:
                    if n.scope not in ("office", "left"):
                        n.cx += need
                for box in list(regions.values()) + list(vpcs.values()):
                    box[0] += need
                    box[2] += need
                cloud_left += need
                cloud_right += need
                regions = {k: tuple(v) if not isinstance(v, tuple) else v for k, v in regions.items()}
        bottom_icons = max(n.cy for n in self.nodes) + ICON / 2 + LABEL_ZONE
        cloud_bottom = max([bottom_icons + 40] + [r[3] + 30 for r in regions.values()])
        regions = {k: tuple(v) for k, v in regions.items()}
        vpcs = {k: tuple(v) for k, v in vpcs.items()}
        office_box = None
        if office:
            office_box = (min(n.cx for n in office) - ICON / 2 - OFFICE_PAD, CLOUD_TOP,
                          max(n.cx for n in office) + ICON / 2 + OFFICE_PAD, cloud_bottom)
        body_right = max([cloud_right] + [n.cx + ICON / 2 + 60 for n in right + left])
        return dict(px=px, py=py, cloud=(cloud_left, CLOUD_TOP, cloud_right, cloud_bottom),
                    office=office_box, regions=regions, vpcs=vpcs, body_right=body_right,
                    body_bottom=cloud_bottom, n_services=n_services)

    def _spread(self, edges: list[Edge], by: str) -> dict[int, float]:
        """Assign exit (by='src') or entry (by='dst') Y ratios per edge index, spread >= 0.15."""
        out: dict[int, float] = {}
        groups: dict[str, list[int]] = {}
        for i, e in enumerate(edges):
            groups.setdefault(getattr(e, by), []).append(i)
        nmap = {n.id: n for n in self.nodes}
        for node_id, idxs in groups.items():
            if len(idxs) == 1:
                out[idxs[0]] = 0.5
                continue
            me = nmap[node_id]
            def other(i):
                e = edges[i]
                return nmap[e.dst if by == "src" else e.src]
            up = sorted([i for i in idxs if other(i).cy < me.cy - 1], key=lambda i: other(i).cy)
            same = [i for i in idxs if abs(other(i).cy - me.cy) <= 1]
            down = sorted([i for i in idxs if other(i).cy > me.cy + 1], key=lambda i: other(i).cy)
            if len(same) > 1:
                raise ValueError(f"two same-row edges at {node_id}; use different rows")
            for i in same:
                out[i] = 0.5

            def lin(items, lo, hi):
                for k, i in enumerate(items):
                    out[i] = round(lo + (hi - lo) * k / (len(items) - 1), 3) if len(items) > 1 else round((lo + hi) / 2, 3)

            if same:
                lin(up, 0.05, 0.35)
                lin(down, 0.65, 0.95)
            else:  # no straight edge: spread everything evenly (>= 0.15 apart)
                allv = up + down
                lin(allv, 0.2, 0.8) if len(allv) == 2 else lin(allv, 0.1, 0.9)
        for i, e in enumerate(edges):
            if by == "src" and e.exit_y is not None:
                out[i] = e.exit_y
            if by == "dst" and e.entry_y is not None:
                out[i] = e.entry_y
        return out

    # ------------------------------------------------------------------ XML
    def build(self) -> ET.ElementTree:
        lay = self._layout()
        nmap = {n.id: n for n in self.nodes}
        for e in self.edges:
            if e.src not in nmap or e.dst not in nmap:
                raise ValueError(f"edge {e.src}->{e.dst}: unknown node")
        exits = self._spread(self.edges, "src")
        entries = self._spread(self.edges, "dst")

        title_w = max(760, text_width(self.title, 30) + 30, text_width(self.subtitle, 16) + 20)
        legend_x = 50 + title_w + 30
        width = max(lay["body_right"], legend_x + 300) + 50
        height = lay["body_bottom"] + 30 + 40 + 20 * (len(self.notes) + 1) + 40

        mxfile = ET.Element("mxfile", host="Electron", version="29.6.1")
        diagram = ET.SubElement(mxfile, "diagram", name=self.name, id=self.name)
        model = ET.SubElement(diagram, "mxGraphModel", dx="1200", dy="800", grid="0", gridSize="10", guides="1",
                              tooltips="1", connect="1", arrows="1", fold="1", page="0", pageScale="1",
                              pageWidth=str(int(width)), pageHeight=str(int(height)), math="0", shadow="0")
        root = ET.SubElement(model, "root")
        ET.SubElement(root, "mxCell", id="0")
        ET.SubElement(root, "mxCell", id="1", parent="0")

        def cell(parent_el, id, value="", style="", parent="1", x=None, y=None, w=None, h=None, vertex=True, **extra):
            attrs = dict(id=id, value=value, style=style, parent=parent)
            attrs["vertex" if vertex else "edge"] = "1"
            attrs.update(extra)
            c = ET.SubElement(parent_el, "mxCell", **attrs)
            if x is not None:
                ET.SubElement(c, "mxGeometry", x=_f(x), y=_f(y), width=_f(w), height=_f(h)).set("as", "geometry")
            return c

        # --- title block
        tg = cell(root, "title-group", "", f"group;fontFamily={FONT};", "1", 50, 30, title_w, 100, connectable="0")
        cell(root, "title-text", self.title,
             f"text;html=1;resizable=1;points=[];autosize=1;align=left;verticalAlign=top;spacingTop=-4;fontSize=30;fontStyle=1;fontFamily={FONT};whiteSpace=nowrap;",
             "title-group", 0, 0, title_w, 42)
        cell(root, "subtitle-text", self.subtitle,
             f"text;html=1;resizable=0;points=[];autosize=1;align=left;verticalAlign=top;spacingTop=-4;fontSize=16;fontFamily={FONT};whiteSpace=nowrap;",
             "title-group", 5, 46, title_w - 5, 25)
        cell(root, "title-separator", "",
             f"line;strokeWidth=2;html=1;fontSize=14;strokeColor=#FF9900;fontFamily={FONT};",
             "title-group", 5, 84, title_w - 5, 10)

        # --- legend (right of the title block)
        used = [s for s in ("solid", "dashed", "dotted") if any(e.style == s for e in self.edges)]
        legend_text = {**DEFAULT_LEGEND, **self.legend}
        lh = 34 + 24 * len(used)
        cell(root, "legend-box", "",
             "rounded=1;whiteSpace=wrap;html=1;fillColor=light-dark(#F5F5F5,#29393B);strokeColor=#666666;"
             f"strokeWidth=1;fontFamily={FONT};arcSize=6;", "1", legend_x, 30, 380, lh)
        cell(root, "legend-title", "凡例",
             f"text;html=1;align=left;verticalAlign=middle;fontSize=14;fontStyle=1;fontFamily={FONT};",
             "1", legend_x + 12, 34, 100, 24)
        for k, s in enumerate(used):
            y = 30 + 44 + 24 * k
            e = ET.SubElement(root, "mxCell", id=f"legend-line-{s}", value="",
                              style=f"endArrow=block;html=1;rounded=0;endFill=1;strokeColor=light-dark(#545B64,#D4D4D4);strokeWidth=2;fontFamily={FONT};{EDGE_STYLES[s]}",
                              parent="1", edge="1")
            g = ET.SubElement(e, "mxGeometry", relative="1")
            g.set("as", "geometry")
            sp = ET.SubElement(g, "mxPoint", x=_f(legend_x + 14), y=_f(y)); sp.set("as", "sourcePoint")
            tp = ET.SubElement(g, "mxPoint", x=_f(legend_x + 74), y=_f(y)); tp.set("as", "targetPoint")
            cell(root, f"legend-text-{s}", legend_text[s],
                 f"text;html=1;align=left;verticalAlign=middle;fontSize=11;fontFamily={FONT};whiteSpace=nowrap;",
                 "1", legend_x + 86, y - 10, 280, 20)

        # --- groups
        cl, ct, cr, cb = lay["cloud"]
        cloud_style = (f"{GPTS};outlineConnect=0;gradientColor=none;html=1;whiteSpace=wrap;fontSize=14;fontStyle=1;"
                       "shape=mxgraph.aws4.group;grIcon=mxgraph.aws4.group_aws_cloud;strokeColor=#232F3E;"
                       "fillColor=light-dark(#232F3E0D,#232F3E0D);fillStyle=auto;verticalAlign=top;align=left;spacingLeft=30;"
                       f"fontColor=#232F3E;dashed=0;container=1;pointerEvents=0;collapsible=0;recursiveResize=0;fontFamily={FONT};")
        cell(root, "aws-cloud", self.cloud_label, cloud_style, "1", cl, ct, cr - cl, cb - ct)
        if lay["office"]:
            ol, ot, orr, ob = lay["office"]
            office_style = (f"{GPTS};outlineConnect=0;gradientColor=none;html=1;whiteSpace=wrap;fontSize=14;fontStyle=1;"
                            "shape=mxgraph.aws4.group;grIcon=mxgraph.aws4.group_corporate_data_center;strokeColor=#7D8998;"
                            "fillColor=light-dark(#7D89980D,#7D89980D);fillStyle=auto;verticalAlign=top;align=left;spacingLeft=30;"
                            f"fontColor=#5A6C86;dashed=0;container=1;pointerEvents=0;collapsible=0;recursiveResize=0;fontFamily={FONT};")
            cell(root, "office-group", self.office_label, office_style, "1", ol, ot, orr - ol, ob - ot)
        for key, (rl, rt, rr, rb) in lay["regions"].items():
            region_style = (f"{GPTS};outlineConnect=0;gradientColor=none;html=1;whiteSpace=wrap;fontSize=14;fontStyle=1;"
                            "shape=mxgraph.aws4.group;grIcon=mxgraph.aws4.group_region;strokeColor=#00A4A6;"
                            "fillColor=light-dark(#0C7B7D0D,#0C7B7D0D);fillStyle=auto;verticalAlign=top;align=left;spacingLeft=30;"
                            f"fontColor=#00A4A6;dashed=1;container=0;pointerEvents=0;collapsible=0;recursiveResize=0;fontFamily={FONT};")
            cell(root, f"region-{key}", self.region_labels.get(key, f"Region: {key}"), region_style, "aws-cloud",
                 rl - cl, rt - ct, rr - rl, rb - rt)

        vpc_labels = self.vpc_labels
        for vkey, (vl, vt, vr, vb) in lay["vpcs"].items():
            vpc_style = (f"{GPTS};outlineConnect=0;gradientColor=none;html=1;whiteSpace=wrap;fontSize=14;fontStyle=1;"
                         "shape=mxgraph.aws4.group;grIcon=mxgraph.aws4.group_vpc2;strokeColor=#8C4FFF;"
                         "fillColor=light-dark(#8C4FFF0D,#8C4FFF0D);fillStyle=auto;verticalAlign=top;align=left;spacingLeft=30;"
                         f"fontColor=#8C4FFF;dashed=0;container=1;pointerEvents=0;collapsible=0;recursiveResize=0;fontFamily={FONT};")
            cell(root, "vpc-" + vkey.split(":", 1)[1].replace(":", "-"), vpc_labels.get(vkey, "VPC"), vpc_style, "aws-cloud",
                 vl - cl, vt - ct, vr - vl, vb - vt)

        # --- nodes
        for n in self.nodes:
            kind, fill = shape_fill(n.shape)
            fill = n.fill or fill
            shape = SHAPE_ALIAS.get(n.shape, n.shape)
            value = n.name + (f"<div><i>{n.sub}</i></div>" if n.sub else "")
            common = (f"outlineConnect=0;fontColor=#232F3E;dashed=0;verticalLabelPosition=bottom;verticalAlign=top;align=center;"
                      f"html=1;fontSize=10;fontStyle=0;aspect=fixed;fontFamily={FONT};")
            if kind == "flat":
                style = f"sketch=0;gradientColor=none;fillColor={fill};strokeColor=none;pointerEvents=1;shape=mxgraph.aws4.{shape};{common}"
            else:
                style = f"sketch=0;{PTS};fillColor={fill};strokeColor=#ffffff;shape=mxgraph.aws4.resourceIcon;resIcon=mxgraph.aws4.{shape};{common}"
            parent, ox, oy = "1", 0.0, 0.0
            if n.scope.startswith("region:") or n.scope == "global":
                parent, ox, oy = "aws-cloud", cl, ct
            if n.scope.startswith("vpc:"):
                vb = lay["vpcs"][n.scope]
                parent, ox, oy = "vpc-" + n.scope.split(":", 1)[1].replace(":", "-"), vb[0], vb[1]
            elif n.scope == "office":
                parent, ox, oy = "office-group", lay["office"][0], lay["office"][1]
            cell(root, n.id, value, style, parent, n.cx - ICON / 2 - ox, n.cy - ICON / 2 - oy, ICON, ICON)

        # --- edges
        for i, e in enumerate(self.edges):
            ex, en = exits[i], entries[i]
            base = (f"edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jettySize=auto;html=1;endArrow=block;endFill=1;"
                    f"strokeColor=light-dark(#545B64,#D4D4D4);strokeWidth=2;fontFamily={FONT};{EDGE_STYLES[e.style]}"
                    f"exitX=1;exitY={ex};exitDx=0;exitDy=0;entryX=0;entryY={en};entryDx=0;entryDy=0;")
            eid = f"edge-{e.src}-to-{e.dst}"
            c = ET.SubElement(root, "mxCell", id=eid, value="", style=base, parent="1", source=e.src, target=e.dst, edge="1")
            geo = ET.SubElement(c, "mxGeometry", relative="1")
            geo.set("as", "geometry")
            if e.bend is not None:
                a_, b_ = nmap[e.src], nmap[e.dst]
                if abs(a_.cy - b_.cy) > 1:
                    sx_ = a_.cx + ICON / 2
                    wx = sx_ + (b_.cx - ICON / 2 - sx_) * e.bend
                    arr = ET.SubElement(geo, "Array")
                    arr.set("as", "points")
                    ET.SubElement(arr, "mxPoint", x=_f(wx), y=_f(a_.cy - ICON / 2 + ex * ICON))
                    ET.SubElement(arr, "mxPoint", x=_f(wx), y=_f(b_.cy - ICON / 2 + en * ICON))
            if e.label:
                lc = ET.SubElement(root, "mxCell", id=f"{eid}-label", value=e.label,
                                   style=f"edgeLabel;html=1;align=center;verticalAlign=middle;resizable=0;points=[];fontSize=11;fontFamily={FONT};labelBackgroundColor=default;whiteSpace=nowrap;",
                                   connectable="0", vertex="1", parent=eid)
                g = ET.SubElement(lc, "mxGeometry", relative="1", x="0", y=_f(e.label_dy))
                g.set("as", "geometry")
                ET.SubElement(g, "mxPoint").set("as", "offset")

        # --- supplementary area
        sep_y = lay["body_bottom"] + 30
        body_w = lay["body_right"] - 50
        cell(root, "notes-separator", "", f"line;strokeWidth=1;html=1;strokeColor=#CCCCCC;fontFamily={FONT};",
             "1", 50, sep_y, body_w, 10)
        text = "<br>".join(self.notes)
        cell(root, "notes-text", text,
             f"text;html=1;whiteSpace=wrap;align=left;verticalAlign=top;fontSize=11;fontFamily={FONT};",
             "1", 50, sep_y + 12, body_w, 16 * len(self.notes) + 10)

        ET.indent(mxfile, space="  ")
        return ET.ElementTree(mxfile)

    def write(self, path: str | Path) -> Path:
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        tree = self.build()
        xml = ET.tostring(tree.getroot(), encoding="unicode")
        path.write_text(xml + "\n", encoding="utf-8")
        return path


def _f(v: float) -> str:
    return str(int(v)) if float(v).is_integer() else f"{v:.1f}"

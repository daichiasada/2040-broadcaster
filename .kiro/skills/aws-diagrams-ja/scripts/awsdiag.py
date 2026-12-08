"""Helpers for AWS architecture diagrams with Japanese labels.

Built on the Python `diagrams` package (the same engine the deprecated AWS Diagram MCP
Server wrapped). Service icons come from the official AWS Architecture Icons package,
which `setup_diagram_env.sh` downloads into a local cache (never commit the icons).

Environment variables (set by `.tools/env.sh` after running setup_diagram_env.sh):
  AWS_ICON_DIR    directory where the AWS icon package was unzipped
  DIAGRAM_FONT    font family that contains Japanese glyphs (default: Noto Sans JP)
  DIAGRAM_OUT_DIR output directory for rendered PNG files (default: ./diagrams/out)

Typical use in a diagram script:

    from awsdiag import new_diagram, group, aws, res, own, video, data, control, backup

    with new_diagram("タイトル", "01_example", subtitle="説明"):
        with group("AWS 東京リージョン", "region"):
            ml = aws("medialive", "MediaLive\\n（エンコード）")
        ...
"""
from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path

from diagrams import Cluster, Diagram, Edge
from diagrams.custom import Custom

FONT = os.environ.get("DIAGRAM_FONT", "Noto Sans JP")
ICON_DIR = Path(os.environ.get("AWS_ICON_DIR", ".tools/aws-icons")).expanduser()
OUT_DIR = Path(os.environ.get("DIAGRAM_OUT_DIR", "diagrams/out")).expanduser()
OWN_ICON_DIR = Path(__file__).resolve().parent.parent / "assets" / "icons"
CACHE_DIR = Path(os.environ.get("AWS_ICON_CACHE", str(ICON_DIR / "_png256"))).expanduser()

# Short names -> official AWS Architecture Icons file base names (package 2026-07-31).
# Use the exact base name with aws("Arch_...") when a service is not listed here.
AWS_ICONS = {
    # Media
    "mediaconnect": "Arch_AWS-Elemental-MediaConnect",
    "medialive": "Arch_AWS-Elemental-MediaLive",
    "mediapackage": "Arch_AWS-Elemental-MediaPackage",
    "mediatailor": "Arch_AWS-Elemental-MediaTailor",
    "mediaconvert": "Arch_AWS-Elemental-MediaConvert",
    "elemental-inference": "Arch_AWS-Elemental-Inference",
    "elemental-link": "Arch_AWS-Elemental-Link",
    "ivs": "Arch_Amazon-Interactive-Video-Service",
    # Networking / edge
    "cloudfront": "Arch_Amazon-CloudFront",
    "directconnect": "Arch_AWS-Direct-Connect",
    "transitgateway": "Arch_AWS-Transit-Gateway",
    "route53": "Arch_Amazon-Route-53",
    "arc": "Arch_Amazon-Application-Recovery-Controller",
    "apigateway": "Arch_Amazon-API-Gateway",
    "networkfirewall": "Arch_AWS-Network-Firewall",
    "waf": "Arch_AWS-WAF",
    "shield": "Arch_AWS-Shield",
    # Compute / integration
    "ec2": "Arch_Amazon-EC2",
    "lambda": "Arch_AWS-Lambda",
    "batch": "Arch_AWS-Batch",
    "outposts": "Arch_AWS-Outposts-servers",
    "stepfunctions": "Arch_AWS-Step-Functions",
    "eventbridge": "Arch_Amazon-EventBridge",
    "sns": "Arch_Amazon-Simple-Notification-Service",
    "end-user-messaging": "Arch_AWS-End-User-Messaging",
    "appconfig": "Arch_AWS-AppConfig",
    "marketplace": "Arch_AWS-Marketplace_Light",
    # Storage / database
    "s3": "Arch_Amazon-Simple-Storage-Service",
    "s3-glacier": "Arch_Amazon-Simple-Storage-Service-Glacier",
    "s3-vectors": "Res_Amazon-Simple-Storage-Service_S3-Vectors",
    "s3-object-lock": "Res_Amazon-Simple-Storage-Service_S3-Object-Lock",
    "dynamodb": "Arch_Amazon-DynamoDB",
    "backup": "Arch_AWS-Backup",
    "drs": "Arch_AWS-Elastic-Disaster-Recovery",
    # Analytics / data collaboration
    "kinesis": "Arch_Amazon-Kinesis-Data-Streams",
    "firehose": "Arch_Amazon-Data-Firehose",
    "glue": "Arch_AWS-Glue",
    "lakeformation": "Arch_AWS-Lake-Formation",
    "athena": "Arch_Amazon-Athena",
    "redshift": "Arch_Amazon-Redshift",
    "quick": "Arch_Amazon-Quick",
    "opensearch": "Arch_Amazon-OpenSearch-Service",
    "cleanrooms": "Arch_AWS-Clean-Rooms",
    "entityresolution": "Arch_AWS-Entity-Resolution",
    "dataexchange": "Arch_AWS-Data-Exchange",
    "location": "Arch_Amazon-Location-Service",
    # AI / ML
    "bedrock": "Arch_Amazon-Bedrock",
    "agentcore": "Arch_Amazon-Bedrock-AgentCore",
    "nova": "Arch_Amazon-Nova",
    "transcribe": "Arch_Amazon-Transcribe",
    "translate": "Arch_Amazon-Translate",
    "polly": "Arch_Amazon-Polly",
    "rekognition": "Arch_Amazon-Rekognition",
    "personalize": "Arch_Amazon-Personalize",
    "sagemaker": "Arch_Amazon-SageMaker-AI",
    # IoT
    "iotcore": "Arch_AWS-IoT-Core",
    "greengrass": "Arch_AWS-IoT-Greengrass",
    "sitewise": "Arch_AWS-IoT-SiteWise",
    "grafana": "Arch_Amazon-Managed-Grafana",
    # Security / governance / operations
    "controltower": "Arch_AWS-Control-Tower",
    "organizations": "Arch_AWS-Organizations",
    "identitycenter": "Arch_AWS-IAM-Identity-Center",
    "cognito": "Arch_Amazon-Cognito",
    "securityhub": "Arch_AWS-Security-Hub",
    "guardduty": "Arch_Amazon-GuardDuty",
    "inspector": "Arch_Amazon-Inspector",
    "securitylake": "Arch_Amazon-Security-Lake",
    "detective": "Arch_Amazon-Detective",
    "macie": "Arch_Amazon-Macie",
    "kms": "Arch_AWS-Key-Management-Service",
    "config": "Arch_AWS-Config",
    "cloudtrail": "Arch_AWS-CloudTrail",
    "cloudwatch": "Arch_Amazon-CloudWatch",
    "security-incident-response": "Arch_AWS-Security-Incident-Response",
    "security-agent": "Arch_AWS-Security-Agent",
    "devops-agent": "Arch_AWS-DevOps-Agent",
    "billing-conductor": "Arch_AWS-Billing-Conductor",
    "ram": "Arch_AWS-Resource-Access-Manager",
}

# Short names -> official AWS general resource icons (light variant).
RES_ICONS = {
    "users": "Res_Users_48_Light",
    "user": "Res_User_48_Light",
    "client": "Res_Client_48_Light",
    "mobile": "Res_Mobile-client_48_Light",
    "building": "Res_Office-building_48_Light",
    "camera": "Res_Camera_48_Light",
    "internet": "Res_Internet_48_Light",
    "globe": "Res_Globe_48_Light",
    "alert": "Res_Alert_48_Light",
    "documents": "Res_Documents_48_Light",
    "multimedia": "Res_Multimedia_48_Light",
    "servers": "Res_Servers_48_Light",
    "shield": "Res_Shield_48_Light",
    "data-table": "Res_Data-Table_48_Light",
    "gear": "Res_Gear_48_Light",
}

# Icons drawn for this repository (CC0) for things AWS icons do not cover.
OWN_ICONS = {
    "tower": "broadcast-tower",
    "community-antenna": "community-antenna",
}

GRAPH_ATTR = {
    "fontname": FONT,
    "fontsize": "22",
    "labelloc": "t",
    "labeljust": "l",
    "pad": "0.45",
    "nodesep": "0.5",
    "ranksep": "0.85",
    "splines": "spline",
    "bgcolor": "white",
    "dpi": "110",
}
NODE_ATTR = {
    "fontname": FONT,
    "fontsize": "12",
    "fontcolor": "#232F3E",
    "imagepos": "tc",
}
EDGE_ATTR = {"fontname": FONT, "fontsize": "11", "fontcolor": "#3F4A57"}

CLUSTER_STYLES = {
    "aws": {"bgcolor": "#FFFFFF", "pencolor": "#232F3E", "style": "rounded", "penwidth": "1.6"},
    "region": {"bgcolor": "#F3FBFB", "pencolor": "#00A4A6", "style": "dashed,rounded", "penwidth": "1.4"},
    "account": {"bgcolor": "#FDF3F8", "pencolor": "#E7157B", "style": "rounded"},
    "group": {"bgcolor": "#EEF4FB", "pencolor": "#147EBA", "style": "rounded"},
    "data": {"bgcolor": "#F1F8EF", "pencolor": "#3F8624", "style": "rounded"},
    "security": {"bgcolor": "#FDF1F0", "pencolor": "#DD344C", "style": "rounded"},
    "onprem": {"bgcolor": "#F4F5F7", "pencolor": "#7D8998", "style": "rounded", "penwidth": "1.4"},
    "external": {"bgcolor": "#FFF8E8", "pencolor": "#C77700", "style": "dashed,rounded"},
    "plain": {"bgcolor": "#FFFFFF", "pencolor": "#AAB7B8", "style": "dashed,rounded"},
}

EDGE_COLORS = {
    "video": "#0F6CBD",   # video / audio signal
    "data": "#3F8624",    # data, metadata, logs
    "control": "#8C4FFF", # control, API calls, events
    "backup": "#7D8998",  # standby / failover path
    "alert": "#DD344C",   # emergency / security events
}

LEGEND = "凡例：青=映像・音声　緑=データ　紫(破線)=制御・API　灰(点線)=待機・切替　赤=緊急・セキュリティ"


def _convert_svg(svg: Path) -> Path:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    out = CACHE_DIR / f"{svg.stem}_256.png"
    if out.exists() and out.stat().st_mtime >= svg.stat().st_mtime:
        return out
    tool = shutil.which("rsvg-convert")
    if not tool:
        raise RuntimeError("rsvg-convert not found; run setup_diagram_env.sh or provide PNG icons")
    subprocess.run([tool, "-w", "256", "-h", "256", "-o", str(out), str(svg)], check=True)
    return out


def _find_icon(base: str, search_dir: Path) -> Path:
    patterns = [
        f"{base}_64@5x.png",
        f"{base}@5x.png",
        f"{base}.svg",
        f"{base}_48.svg",
        f"{base}_64.png",
        f"{base}.png",
        f"{base}_48.png",
    ]
    for pattern in patterns:
        for path in sorted(search_dir.rglob(pattern)):
            if "__MACOSX" in path.parts:
                continue
            if path.suffix == ".svg":
                try:
                    return _convert_svg(path)
                except (RuntimeError, subprocess.CalledProcessError):
                    continue
            return path
    raise FileNotFoundError(
        f"icon '{base}' not found under {search_dir}. Run setup_diagram_env.sh and check the base name."
    )


def aws(key: str, label: str) -> Custom:
    """AWS service node. `key` is a short name from AWS_ICONS or an official base name."""
    base = AWS_ICONS.get(key, key)
    return Custom(label, str(_find_icon(base, ICON_DIR)))


def res(key: str, label: str) -> Custom:
    """General resource node (users, client, building, ...) from the official icon package."""
    base = RES_ICONS.get(key, key)
    return Custom(label, str(_find_icon(base, ICON_DIR)))


def own(key: str, label: str) -> Custom:
    """Node using an icon bundled with this skill (assets/icons)."""
    base = OWN_ICONS.get(key, key)
    return Custom(label, str(_find_icon(base, OWN_ICON_DIR)))


def group(label: str, kind: str = "group") -> Cluster:
    """Cluster with a consistent style. kind: aws/region/account/group/data/security/onprem/external/plain."""
    style = CLUSTER_STYLES[kind]
    attrs = {
        "fontname": FONT,
        "fontsize": "14",
        "fontcolor": style["pencolor"],
        "labeljust": "l",
        "margin": "16",
        **style,
    }
    return Cluster(label, graph_attr=attrs)


def _edge(kind: str, label: str | None, style: str | None, **kwargs) -> Edge:
    attrs = {"color": EDGE_COLORS[kind], "penwidth": "1.6"}
    if style:
        attrs["style"] = style
    attrs.update(kwargs)
    return Edge(label=label or "", **attrs)


def video(label: str | None = None, **kwargs) -> Edge:
    return _edge("video", label, None, **kwargs)


def data(label: str | None = None, **kwargs) -> Edge:
    return _edge("data", label, None, **kwargs)


def control(label: str | None = None, **kwargs) -> Edge:
    return _edge("control", label, "dashed", **kwargs)


def backup(label: str | None = None, **kwargs) -> Edge:
    return _edge("backup", label, "dotted", **kwargs)


def alert(label: str | None = None, **kwargs) -> Edge:
    return _edge("alert", label, None, **kwargs)


def _html_escape(text: str) -> str:
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def new_diagram(title: str, filename: str, subtitle: str = "", direction: str = "LR",
                legend: bool = True, **graph_overrides) -> Diagram:
    """Create a Diagram with Japanese fonts, an HTML title, subtitle and legend line."""
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    rows = [f'<FONT POINT-SIZE="24"><B>{_html_escape(title)}</B></FONT>']
    if subtitle:
        rows.append(f'<FONT POINT-SIZE="14">{_html_escape(subtitle)}</FONT>')
    if legend:
        rows.append(f'<FONT POINT-SIZE="12" COLOR="#545B64">{_html_escape(LEGEND)}</FONT>')
    cells = "".join(f'<TR><TD ALIGN="LEFT">{row}</TD></TR>' for row in rows)
    html_title = f'<<TABLE BORDER="0" CELLBORDER="0" CELLSPACING="3" CELLPADDING="1">{cells}</TABLE>>'
    graph_attr = {**GRAPH_ATTR, **graph_overrides}
    return Diagram(
        html_title,
        filename=str(OUT_DIR / filename),
        show=False,
        outformat="png",
        direction=direction,
        graph_attr=graph_attr,
        node_attr=NODE_ATTR,
        edge_attr=EDGE_ATTR,
    )

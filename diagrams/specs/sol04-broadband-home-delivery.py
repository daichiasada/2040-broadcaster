"""SOL-04 ブロードバンド代替配信（家庭向け）."""
from drawio_builder import Diagram

d = Diagram(
    "sol04-broadband-home-delivery",
    "ブロードバンド代替 - 家庭への直接配信",
    "対象エリアの登録世帯だけが見られる代替配信",
    region_labels={"tokyo": "Region: 東京"},
    legend={"solid": "実線: 番組映像の流れ", "dashed": "破線: 世帯の確認"},
)
d.node("station", "servers", "局舎", "クラウドマスターの出力", col=0, row=0, scope="office")
d.node("mediaconnect", "elemental_mediaconnect", "MediaConnect", "エリア別に分配", col=1, row=0, scope="region:tokyo")
d.node("medialive", "elemental_medialive", "MediaLive", "エリア別チャンネル", col=2, row=0, scope="region:tokyo")
d.node("mediapackage", "elemental_mediapackage", "MediaPackage", "暗号化して配信", col=3, row=0, scope="region:tokyo")
d.node("cloudfront", "cloudfront", "CloudFront", "署名つきの配信", col=4, row=0, scope="global")
d.node("home", "client", "家庭のテレビ", "代替配信アプリ", col=5, row=0, scope="right")
d.node("cognito", "cognito", "Cognito", "世帯アカウント", col=1, row=1, scope="region:tokyo")
d.node("api", "api_gateway", "API Gateway", "エリア判定", col=2, row=1, scope="region:tokyo")
d.node("households", "dynamodb", "DynamoDB", "対象エリア・世帯台帳", col=3, row=2, scope="region:tokyo")

d.edge("station", "mediaconnect", "SRT")
d.edge("mediaconnect", "medialive", "SRT")
d.edge("medialive", "mediapackage", "符号化映像")
d.edge("mediapackage", "cloudfront", "HLS / DASH")
d.edge("cloudfront", "home", "光回線 / HTTPS")
d.edge("cognito", "api", "世帯の認証", style="dashed")
d.edge("api", "households", "エリア照会", style="dashed")
d.edge("api", "cloudfront", "視聴トークン", style="dashed", bend=0.85)
d.note([
    "目的: 小規模中継局・ミニサテを止める地域で、光回線の世帯に番組を届ける。",
    "設計判断: エリア判定は IP アドレスではなく登録住所で行い、視聴トークンを持つ世帯だけに配信する。",
    "対応: SOL-04（課題 A-2, A-3, B-2） / 更新: 2026-12-08",
])
d.write("docs/sol04-broadband-home-delivery.drawio")

"""Aloha server that tells the viewer where it runs and where the request came from."""

import json
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

IMDS = "http://169.254.169.254/latest"
PORT = 8080

# figletのstandardフォント風の文字。パッケージを入れずに済むよう、必要な文字だけ持つ
GLYPHS = {
    "A": ["    _    ", "   / \\   ", "  / _ \\  ", " / ___ \\ ", "/_/   \\_\\"],
    "L": [" _     ", "| |    ", "| |    ", "| |___ ", "|_____|"],
    "O": ["  ___  ", " / _ \\ ", "| | | |", "| |_| |", " \\___/ "],
    "H": [" _   _ ", "| | | |", "| |_| |", "|  _  |", "|_| |_|"],
    "!": [" _ ", "| |", "| |", "|_|", "(_)"],
}
BANNER = "\n".join("".join(GLYPHS[c][row] for c in "ALOHA!") for row in range(5))
WAVE = "~^~" * 16


def load_server_info():
    """Return placement and instance details from IMDSv2."""
    token = urllib.request.urlopen(
        urllib.request.Request(
            f"{IMDS}/api/token",
            method="PUT",
            headers={"X-aws-ec2-metadata-token-ttl-seconds": "300"},
        ),
        timeout=2,
    ).read().decode()

    def get(path):
        req = urllib.request.Request(f"{IMDS}/meta-data/{path}", headers={"X-aws-ec2-metadata-token": token})
        return urllib.request.urlopen(req, timeout=2).read().decode()

    return {
        "region": get("placement/region"),
        "availability_zone": get("placement/availability-zone"),
        "availability_zone_id": get("placement/availability-zone-id"),
        "instance_type": get("instance-type"),
        "instance_id": get("instance-id"),
    }


def viewer_info(headers, peer_ip):
    """Build viewer details from CloudFront-Viewer-* headers, falling back to the TCP peer address."""
    address = headers.get("CloudFront-Viewer-Address")
    if address:
        # 末尾の「:ポート番号」だけを落とす(IPv6アドレス自体にもコロンが含まれるため)
        ip = address.rsplit(":", 1)[0]
        via = "cloudfront"
    else:
        ip = peer_ip
        via = "direct"
    return via, {
        "ip": ip,
        "country": headers.get("CloudFront-Viewer-Country"),
        "region": headers.get("CloudFront-Viewer-Country-Region-Name"),
        "city": headers.get("CloudFront-Viewer-City"),
        "time_zone": headers.get("CloudFront-Viewer-Time-Zone"),
        "asn": headers.get("CloudFront-Viewer-ASN"),
        "user_agent": headers.get("User-Agent"),
    }


def render_text(server, via, viewer):
    """Return the response as ASCII art followed by a short summary."""
    where = ", ".join(v for v in (viewer["city"], viewer["region"], viewer["country"]) if v) or viewer["ip"]
    return "\n".join([
        BANNER,
        "",
        f"  E komo mai! This server lives in {server['availability_zone']}.",
        "",
        f"  server : {server['availability_zone']} ({server['region']}) / {server['instance_type']}",
        f"  viewer : {where} (via {via})",
        "",
        WAVE,
        "",
    ])


class Handler(BaseHTTPRequestHandler):
    server_info = {}

    def do_GET(self):
        via, viewer = viewer_info(self.headers, self.client_address[0])
        if "application/json" in self.headers.get("Accept", ""):
            content_type = "application/json; charset=utf-8"
            body = json.dumps(
                {
                    "message": f"Aloha! E komo mai from {self.server_info['availability_zone']}",
                    "via": via,
                    "server": self.server_info,
                    "viewer": viewer,
                },
                ensure_ascii=False,
                indent=2,
            )
        else:
            content_type = "text/plain; charset=utf-8"
            body = render_text(self.server_info, via, viewer)
        body = body.encode()
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    # メタデータは起動中に変わらないので、起動時に1回だけ取得する
    Handler.server_info = load_server_info()
    ThreadingHTTPServer(("", PORT), Handler).serve_forever()

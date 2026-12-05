"""Measure TCP connect time and TTFB with curl and print the medians.

Usage: python3 scripts/measure.py <cloudfront_url> <app_url>
"""

import statistics
import subprocess
import sys

N = 20
TARGETS = {
    "CloudFront経由": sys.argv[1],
    "EC2に直接(ホノルルLocal Zone)": sys.argv[2],
    # リソースを作らずにリージョンまでの往復時間の目安をとるため、EC2 APIのエンドポイントを使う
    "オレゴンのEC2 API": "https://ec2.us-west-2.amazonaws.com/",
    "東京のEC2 API": "https://ec2.ap-northeast-1.amazonaws.com/",
}

for name, url in TARGETS.items():
    connect, ttfb = [], []
    for _ in range(N):
        out = subprocess.run(
            ["curl", "-s", "-o", "/dev/null", "-w", "%{time_namelookup} %{time_connect} %{time_starttransfer}", url],
            capture_output=True, text=True, check=True,
        ).stdout.split()
        dns, conn, start = map(float, out)
        # 名前解決の時間を除いて、TCPの接続にかかった時間だけを見る
        connect.append((conn - dns) * 1000)
        ttfb.append(start * 1000)
    print(f"{name}\tTCP接続 {statistics.median(connect):.1f} ms\tTTFB {statistics.median(ttfb):.1f} ms")

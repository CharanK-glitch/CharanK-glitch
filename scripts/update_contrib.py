import base64
import json
import os
import urllib.request
from pathlib import Path

USER = os.environ.get("GH_USER", "CharanK-glitch")
TOKEN = os.environ["GH_TOKEN"]

query = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar {
        weeks {
          contributionDays {
            contributionLevel
          }
        }
      }
    }
  }
}
"""
req = urllib.request.Request(
    "https://api.github.com/graphql",
    data=json.dumps({"query": query, "variables": {"login": USER}}).encode(),
    headers={"Authorization": f"Bearer {TOKEN}", "Content-Type": "application/json"},
)
with urllib.request.urlopen(req) as resp:
    data = json.loads(resp.read().decode())

level_map = {
    "NONE": 0,
    "FIRST_QUARTILE": 1,
    "SECOND_QUARTILE": 2,
    "THIRD_QUARTILE": 3,
    "FOURTH_QUARTILE": 4,
}
weeks = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"][-52:]
matrix = []
for w in weeks:
    col = [level_map.get(d["contributionLevel"], 0) for d in w["contributionDays"]]
    while len(col) < 7:
        col.append(0)
    matrix.append(col[:7])

eyes_b64 = base64.b64encode(Path("scripts/eyes_bg.png").read_bytes()).decode("ascii")

cols, rows = len(matrix), 7
cell_sz, gap = 12, 3.5
grid_w = cols * (cell_sz + gap) - gap
gx0 = (874 - grid_w) / 2.0
gy0 = 62.0

level_styles = {
    0: ("#090C12", "0.52", "#263142", "0.55"),
    1: ("#25446B", "0.62", "#446C9E", "0.72"),
    2: ("#4779B5", "0.72", "#72A4E0", "0.85"),
    3: ("#72A4E0", "0.82", "#B7D4F5", "0.92"),
    4: ("#F2F3EE", "0.92", "#FFFFFF", "1.00"),
}

rects, target_y_vals = [], []
for c in range(cols):
    active_rows = [r for r in range(rows) if matrix[c][r] >= 1]
    r_pick = active_rows[(c * 3) % len(active_rows)] if active_rows else (c * 2) % rows
    target_y_vals.append(f"{gy0 + r_pick * (cell_sz + gap) + cell_sz / 2:.1f}")
    for r in range(rows):
        fill, fop, stroke, sop = level_styles[matrix[c][r]]
        x = gx0 + c * (cell_sz + gap)
        y = gy0 + r * (cell_sz + gap)
        rects.append(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{cell_sz}" height="{cell_sz}" '
            f'fill="{fill}" fill-opacity="{fop}" stroke="{stroke}" stroke-opacity="{sop}" stroke-width="0.8"/>'
        )

x_start = gx0 + cell_sz / 2
x_end = gx0 + (cols - 1) * (cell_sz + gap) + cell_sz / 2
bars = []
bx = 780
for i, wb in enumerate([3, 2, 5, 2, 3, 4, 2, 6, 2, 3, 2, 4]):
    if i % 2 == 0:
        bars.append(f'<rect x="{bx}" y="184" width="{wb}" height="16" fill="#ECEEE9" opacity="0.72"/>')
    bx += wb + 2

svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 874 214" width="874" height="214" role="img" aria-label="Contribution Matrix — Optical Scan">
  <defs>
    <clipPath id="contribClip"><rect x="1" y="1" width="872" height="212"/></clipPath>
    <linearGradient id="scanTrail" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#72A4E0" stop-opacity="0"/>
      <stop offset="70%" stop-color="#72A4E0" stop-opacity="0.22"/>
      <stop offset="96%" stop-color="#DCEAFF" stop-opacity="0.58"/>
      <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0.95"/>
    </linearGradient>
    <linearGradient id="topFade" x1="0%" y1="0%" x2="0%" y2="100%"><stop offset="0%" stop-color="#080A0F" stop-opacity="0.92"/><stop offset="100%" stop-color="#080A0F" stop-opacity="0"/></linearGradient>
    <linearGradient id="botFade" x1="0%" y1="0%" x2="0%" y2="100%"><stop offset="0%" stop-color="#080A0F" stop-opacity="0"/><stop offset="100%" stop-color="#080A0F" stop-opacity="0.94"/></linearGradient>
  </defs>
  <g clip-path="url(#contribClip)">
    <image href="data:image/png;base64,{eyes_b64}" x="0" y="0" width="874" height="214" preserveAspectRatio="xMidYMid slice"/>
    <rect x="0" y="0" width="874" height="46" fill="url(#topFade)"/>
    <rect x="0" y="166" width="874" height="48" fill="url(#botFade)"/>
    <rect x="16" y="12" width="842" height="22" fill="#0B0E15" fill-opacity="0.86" stroke="#283244" stroke-width="0.9"/>
    <circle cx="28" cy="23" r="2.6" fill="#ECEEE9"/><circle cx="38" cy="23" r="2.6" fill="#72A4E0"/><circle cx="48" cy="23" r="2.6" fill="#4B5565"/>
    <text x="64" y="27" font-family="ui-monospace, 'SFMono-Regular', Menlo, monospace" font-size="10" letter-spacing="1.6" fill="#D5DCE6">CONTRIBUTION MATRIX // 52 WKS — OPTICAL FEED</text>
    <text x="846" y="27" text-anchor="end" font-family="ui-monospace, 'SFMono-Regular', Menlo, monospace" font-size="9.5" letter-spacing="1.4" fill="#72A4E0">SCAN // LIVE</text>
    <g>{"".join(rects)}</g>
    <g>
      <rect x="-110" y="42" width="110" height="132" fill="url(#scanTrail)"><animate attributeName="x" from="-110" to="874" dur="10s" repeatCount="indefinite"/></rect>
      <line x1="0" y1="42" x2="0" y2="174" stroke="#F2F3EE" stroke-width="1.6" opacity="0.95"><animate attributeName="x1" from="0" to="984" dur="10s" repeatCount="indefinite"/><animate attributeName="x2" from="0" to="984" dur="10s" repeatCount="indefinite"/></line>
    </g>
    <g>
      <animateTransform attributeName="transform" type="translate" from="{x_start:.1f} 0" to="{x_end:.1f} 0" dur="10s" repeatCount="indefinite"/>
      <g>
        <animateTransform attributeName="transform" type="translate" values="{';'.join(f'0 {y}' for y in target_y_vals)}" dur="10s" repeatCount="indefinite"/>
        <rect x="-11" y="-11" width="22" height="22" fill="#72A4E0" fill-opacity="0.18" stroke="#F2F3EE" stroke-width="1.3"/>
        <line x1="-17" y1="0" x2="-11" y2="0" stroke="#72A4E0" stroke-width="1.2"/><line x1="11" y1="0" x2="17" y2="0" stroke="#72A4E0" stroke-width="1.2"/>
        <line x1="0" y1="-17" x2="0" y2="-11" stroke="#72A4E0" stroke-width="1.2"/><line x1="0" y1="11" x2="0" y2="17" stroke="#72A4E0" stroke-width="1.2"/>
        <circle cx="0" cy="0" r="2.2" fill="#FFFFFF"/>
      </g>
    </g>
    <text x="36" y="196" font-family="ui-monospace, 'SFMono-Regular', Menlo, monospace" font-size="9.5" letter-spacing="1.4" fill="#9AA5B5">INTENSITY:</text>
    <rect x="116" y="187" width="10" height="10" fill="#090C12" stroke="#263142" stroke-width="0.9"/>
    <rect x="131" y="187" width="10" height="10" fill="#25446B" stroke="#446C9E" stroke-width="0.9"/>
    <rect x="146" y="187" width="10" height="10" fill="#4779B5" stroke="#72A4E0" stroke-width="0.9"/>
    <rect x="161" y="187" width="10" height="10" fill="#72A4E0" stroke="#B7D4F5" stroke-width="0.9"/>
    <rect x="176" y="187" width="10" height="10" fill="#F2F3EE" stroke="#FFFFFF" stroke-width="0.9"/>
    <text x="210" y="196" font-family="ui-monospace, 'SFMono-Regular', Menlo, monospace" font-size="9.5" letter-spacing="1.4" fill="#72A4E0">TARGET: @{USER.upper()} // LIVE GRAPHQL SYNC</text>
    {"".join(bars)}
  </g>
  <rect x="1" y="1" width="872" height="212" fill="none" stroke="#343B48" stroke-width="1.5" stroke-dasharray="10 6"/>
  <path d="M 1 18 L 1 1 L 18 1 M 856 1 L 873 1 L 873 18 M 1 196 L 1 213 L 18 213 M 856 213 L 873 213 L 873 196" fill="none" stroke="#ECEEE9" stroke-width="2.2"/>
</svg>
"""
Path("assets/contrib-eyes.svg").write_text(svg, encoding="utf-8")

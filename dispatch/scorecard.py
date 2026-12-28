"""Run python -m dispatch.scorecard after refreshing the dispatch benchmark."""
import json
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def scorecard(rows):
    rows = sorted(rows, key=lambda row: row["margin"], reverse=True)
    metrics = [
        ("delivered", "Delivered", "out of 140", 300, 140),
        ("reliability", "On time", "of all orders", 565, 100),
        ("margin", "Contribution", "per shift", 830, 1000),
    ]
    parts = ['''<svg xmlns="http://www.w3.org/2000/svg" width="1100" height="624" viewBox="0 0 1100 624" role="img" aria-labelledby="title description">
<title id="title">Five dispatch rules, ranked by shift contribution</title>
<desc id="description">Batched has the smallest loss. Cost-optimized has the best on-time rate. SLA-aware completes the most orders. The full data table follows.</desc>
<style>
text{font-family:Arial,sans-serif;fill:#fffaf0;font-variant-numeric:tabular-nums}
.label{fill:#bbbfb8;font-size:19px}
.best{fill:#ffce00;font-weight:bold}
.track{fill:#40423e}
.bar{animation:grow .85s cubic-bezier(.22,1,.36,1) backwards;transform-box:fill-box;transform-origin:left}
.loss{transform-origin:right}
@keyframes grow{from{transform:scaleX(0)}to{transform:scaleX(1)}}
@media(prefers-reduced-motion:reduce){.bar{animation:none}}
</style>
<rect width="1100" height="624" fill="#191b19"/>
<path d="M32 36h12l16 24h13M32 60h12l16-24h13" stroke="#ffce00" stroke-width="5" fill="none"/>
<text x="92" y="61" font-size="38" font-weight="bold" letter-spacing="-1">Dispatch results</text>
<text x="1066" y="56" text-anchor="end" class="label">Berlin  /  30 matched shifts per rule</text>
<path d="M32 91H1068" stroke="#50514c"/>
<text x="32" y="133" font-size="24" font-weight="bold">Dispatch rule</text>
<text x="32" y="160" class="label">Ranked by contribution</text>''']
    for _, label, detail, x, _ in metrics:
        parts.append(f'<text x="{x}" y="133" font-size="24" font-weight="bold">{label}</text>'
                     f'<text x="{x}" y="160" class="label">{detail}</text>')
    for i, row in enumerate(rows):
        y = 216 + 76 * i
        parts.append(f'<path d="M32 {y-34}H1068" stroke="#373a36"/>'
                     f'<text x="32" y="{y+9}" font-size="25">{escape(row["name"])}</text>')
        for key, _, _, x, scale in metrics:
            value = row[key]
            best = value == max(r[key] for r in rows)
            loss = value < 0
            label = ("−€" if loss else "") + f"{abs(value):.2f}" + ("%" if key == "reliability" else "")
            ink = "#ffce00" if best else ("#ff855e" if loss else "#83dabb")
            width = 228 * abs(value) / scale
            left = x + 228 - width if loss else x
            parts.append(f'<text x="{x}" y="{y}" font-size="26" class="{"best" if best else "value"}">{label}</text>'
                         f'<rect class="track" x="{x}" y="{y+13}" width="228" height="8" rx="4"/>'
                         f'<rect class="bar {"loss" if loss else ""}" style="animation-delay:{i*75}ms" '
                         f'x="{left:.2f}" y="{y+13}" width="{width:.2f}" height="8" rx="4" fill="{ink}"/>')
    parts.append('''<path d="M32 563H1068" stroke="#50514c"/>
<circle cx="41" cy="594" r="7" fill="#ffce00"/>
<text x="60" y="601" font-size="20">Best in column</text>
<text x="1068" y="601" text-anchor="end" class="label">Losses extend left from €0. Shorter is better.</text>
</svg>''')
    return "\n".join(parts) + "\n"


if __name__ == "__main__":
    result = json.loads((ROOT / "dispatch/results.json").read_text(encoding="utf8"))
    (ROOT / "docs/scorecard.svg").write_text(scorecard(result["policies"]), encoding="utf8")

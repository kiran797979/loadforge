"""Render k6 summary JSON as an offline performance dashboard."""

import html
import json
import sys
from pathlib import Path


def summarize(data):
    metrics = data["metrics"]
    def value(name, field):
        metric = metrics[name]
        if "values" in metric:
            metric = metric["values"]
        return metric[field if field in metric else "value"]
    return {"requests": int(value("http_reqs", "count")),
            "p95_ms": round(float(value("http_req_duration", "p(95)")), 3),
            "failure_rate": round(float(value("http_req_failed", "rate")), 6),
            "check_rate": round(float(value("checks", "rate")), 6)}


def render(summary, profile):
    rows = "".join(f"<article><strong>{html.escape(key.replace('_',' ').title())}</strong><span>{html.escape(str(value))}</span></article>"
                   for key, value in summary.items())
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>LoadForge {html.escape(profile)} report</title><style>
    :root{{font-family:system-ui,sans-serif;background:#f4f7fb;color:#17253b}}body{{margin:0}}header{{background:#142847;color:white;padding:2rem max(1rem,calc((100vw - 900px)/2))}}main{{max-width:900px;margin:2rem auto;padding:0 1rem;display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:1rem}}article{{background:white;border:1px solid #dce4ed;border-radius:14px;padding:1.5rem;display:grid;gap:.6rem}}strong{{color:#52637a;font-size:.85rem;text-transform:uppercase}}span{{font-size:1.8rem;font-weight:700}}p{{color:#c7d6e9}}</style></head><body><header><h1>LoadForge · {html.escape(profile)}</h1><p>Local API load profile; values from k6 summary export.</p></header><main>{rows}</main></body></html>'''


def main():
    if len(sys.argv) != 3:
        raise SystemExit("usage: python report.py summary.json report.html")
    source, destination = map(Path, sys.argv[1:])
    summary = summarize(json.loads(source.read_text(encoding="utf-8")))
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(render(summary, source.stem), encoding="utf-8")
    print(json.dumps(summary))


if __name__ == "__main__":
    main()

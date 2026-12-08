"""Cross-platform local fixture runner for CI k6 profiles."""

import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path
from urllib.request import urlopen

from report import render, summarize


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--k6", required=True)
    parser.add_argument("--profile", choices=["smoke", "stress"], default="smoke")
    args = parser.parse_args()
    server = subprocess.Popen([sys.executable, "fixture/server.py"],
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(50):
            try:
                with urlopen("http://127.0.0.1:8790/health", timeout=1) as response:
                    if response.status == 200:
                        break
            except OSError:
                time.sleep(0.1)
        else:
            raise RuntimeError("fixture did not start")
        raw = Path("results/raw")
        raw.mkdir(parents=True, exist_ok=True)
        path = raw / f"{args.profile}.json"
        env = {**os.environ, "PROFILE": args.profile}
        subprocess.run([args.k6, "run", "--summary-export", str(path), "load.js"],
                       env=env, check=True)
        summary = summarize(json.loads(path.read_text(encoding="utf-8")))
        Path(f"results/{args.profile}.html").write_text(render(summary, args.profile), encoding="utf-8")
        print(json.dumps(summary))
    finally:
        server.terminate()
        try:
            server.wait(timeout=5)
        except subprocess.TimeoutExpired:
            server.kill()


if __name__ == "__main__":
    main()

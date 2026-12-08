# LoadForge

LoadForge is a reproducible API load-testing project using Grafana k6 as an external tool. It supplies a loopback fixture, smoke and stress VU ramps, response checks, latency/error quality gates, machine-readable summaries and static monitoring dashboards.

## Architecture

```mermaid
flowchart LR
    K[k6 smoke/stress profile] --> F[Local loopback API]
    K --> T[Latency, failure and check thresholds]
    K --> J[Summary JSON]
    J --> R[Python report renderer]
    R --> H[Static dashboard]
```

**Stack:** k6 v2.4.0, Python 3.12 standard library, PowerShell 7 on Windows. The k6 binary is installed separately and not included in this repository.

## Run on Windows

Install k6 from the [official instructions](https://grafana.com/docs/k6/latest/set-up/install-k6/) or use the v2.4.0 Windows ZIP from [GitHub releases](https://github.com/grafana/k6/releases/tag/v2.4.0). Then:

```powershell
pwsh -File .\run.ps1 -Profile smoke -K6 'C:\path\to\k6.exe'
pwsh -File .\run.ps1 -Profile stress -K6 'C:\path\to\k6.exe'
py -3.12 -m unittest discover -s tests -v
```

`run.ps1` starts and stops the local fixture, runs k6 with quality thresholds, exports JSON under `results/raw`, and creates [smoke](results/smoke.html) or [stress](results/stress.html) dashboard. A threshold failure makes the command fail. `ci_run.py` provides the same flow for Linux CI. `LOADFORGE_BASE_URL` can target another **authorized** API, but the included profiles were measured only against the local fixture.

## Measured local results

| Profile | VU ceiling | HTTP requests | p95 HTTP duration | HTTP failures | Check pass rate |
|---|---:|---:|---:|---:|---:|
| Smoke, 9 seconds | 5 | 504 | 2.514 ms | 0% | 100% |
| Stress ramp, 13 seconds | 20 | 2,342 | 3.140 ms | 0% | 100% |

Smoke gates require failure rate <1%, p95 <500 ms and check rate >99%; stress uses p95 <1,000 ms. Both passed locally. These are one-off laptop results against a trivial in-process API, **not** production capacity estimates. The 0.1-second sleep in every iteration limits achievable request rate by design.

## Limits and decisions

The dashboard renders final summary values; it is not a live Grafana dashboard. The Python fixture uses `ThreadingHTTPServer`, so its behavior differs from real services. No network target outside loopback was tested. Raw summaries are excluded from Git because they include environment-specific timing; report HTML and the documented values are committed. The project uses k6 as an external AGPL-3.0 binary and does not copy its source. See [UPSTREAM.md](UPSTREAM.md), [CONTRIBUTIONS.md](CONTRIBUTIONS.md), and [VALIDATION.md](VALIDATION.md).

# Validation — 2026-12-08

Windows, Python 3.12, PowerShell 7, standalone k6 v2.4.0 Windows binary.

- `py -3.12 -m unittest discover -s tests -v`: **PASS, 2 tests**, covering fixture GET/POST validation and summary parsing/HTML escaping.
- `pwsh -File run.ps1 -Profile smoke ...`: k6 thresholds **PASS**; 504 requests, p95 2.514 ms, 0% HTTP failures, 100% checks.
- `pwsh -File run.ps1 -Profile stress ...`: k6 thresholds **PASS**; 2,342 requests, p95 3.140 ms, 0% HTTP failures, 100% checks.
- Initial report parse failed because k6 v2.4.0 exports flat metric objects instead of the older `values` wrapper. Parser updated and both reports generated successfully.

The results are from a trivial local API and one run of each profile. They cannot be extrapolated to production capacity or reliability.

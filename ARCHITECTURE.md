# Architecture inspection

k6 executes JavaScript VU scenarios, HTTP checks, thresholds and summary export. LoadForge owns a deterministic local API fixture and profiles for smoke and stress; a Python reporter turns k6's JSON summary into a small static dashboard. No prior LoadForge code existed; baseline test **NOT RUN**. The tool is installed as a separate binary, so upstream AGPL source is not redistributed.

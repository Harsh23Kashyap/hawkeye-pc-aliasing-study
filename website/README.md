# Website: Hawkeye and shared PCs

Static site for this study. `npm ci && npm run build` writes `dist/` (index.html, 404.html, data.json); `npm run check` compares dist/data.json back to claims.json and the validated results. `python3 tools/check_export.py <file>` checks a case-bench export. Design notes are in UI-SPEC.md.

# Site: CORAL with a wrong domain's covariance

Static site for the reproduction and placebo test of CORAL on the Office-Caltech10 SURF shifts.

- `npm ci && npm run build` writes `dist/` (index.html, 404.html, data.json). `build/project_data.py` builds `public/data.json` from validated results and claims.json only.
- `npm run check` compares every projected field back to claims.json and results/.
- `python3 tools/check_export.py <file>` checks a comparison downloaded from the page.
- Design contract: UI-SPEC.md. Design review: UNSLOP_REVIEW.md.

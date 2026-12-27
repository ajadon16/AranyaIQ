# Antigravity Master Prompt — Publish and Polish FRA Atlas

You are working in my GitHub-connected Antigravity environment. Your task is to take the existing **FRA Atlas** project in the currently opened repository and prepare it as a polished, fully working public portfolio project.

## Project identity
**AI-Powered FRA Atlas & WebGIS Decision Support System | Geospatial ML**

A geospatial decision-support prototype for exploring Forest Rights Act (FRA) claim-review signals in Odisha. It combines an interactive satellite basemap, claim points, illustrative parcel/forest overlays, an Isolation Forest anomaly screen, transparent rule-based checks, a review queue, and official state-level FRA context.

## First: inspect, do not assume
1. Inspect the complete repository tree, README, requirements, app code, data files, tests, and Git status before editing anything.
2. Preserve working functionality. Do not replace the project with a static mockup or a generic dashboard.
3. Read `PROJECT_MASTER_PROMPT.md` and `README.md` first. Treat their data-integrity and safety requirements as mandatory.
4. Identify the app entry point and reproduce the documented setup in a clean environment if possible.

## Required implementation and validation
1. Ensure the Streamlit application launches with `streamlit run app/main.py` and has a professional, coherent visual design.
2. Verify the WebGIS map, satellite imagery layer, alternate basemap, district/status/priority filters, parcel/forest layer toggles, charts, review table, and CSV download.
3. Verify Isolation Forest scoring and rule-based flags are deterministic and explainable enough for a demo. Do not describe anomaly scores as probabilities.
4. Run `python -m pytest -q`. Fix actual failures and rerun the tests.
5. Validate that the GeoJSON and CSV files parse and that all records in the demo claim dataset retain the `SYNTHETIC_DEMO_NOT_GOVERNMENT_RECORD` marker.
6. Add a concise architecture section, setup steps for Windows PowerShell, feature list, data dictionary, data provenance, limitations, and responsible-use safeguards to the README.
7. If dependencies or code need changes, update requirements and tests accordingly. Avoid unnecessary frameworks or rewrites.
8. Do not add fake screenshots, fake live APIs, fake government integrations, or fabricated source data.

## Non-negotiable data and legal safeguards
- The claim-level CSV, claim coordinates, parcel polygons, and forest-screening polygons in this starter are synthetic demo data. Keep that disclosure prominent in the UI and README.
- Odisha state-level FRA totals are official snapshot figures as cited in the README. Never present these as district-level values or join them to synthetic claims as if they describe those records.
- District map locations are approximate district-headquarter points, not official district boundary polygons.
- Any future real claimant data, cadastral geometry, or forest layers must be authorised, licensed, privacy-protected, date-stamped, and attributed.
- AI flags are only prompts for human review. Never label a claimant fraudulent or ineligible and never automate rejection.

## GitHub publishing
1. Check `git status`, current branch, remotes, and repository identity.
2. Ensure `.env`, credentials, tokens, private data, caches, virtual environments, and personal files are excluded. Never print or commit secrets.
3. Keep the repository name suggestion: `fra-atlas-webgis` (only rename/create if explicitly permitted by the connected GitHub workflow; do not delete or overwrite an unrelated repository).
4. Add a clear repository description and relevant topics if the GitHub integration supports it: `forest-rights-act`, `webgis`, `geospatial`, `machine-learning`, `india`, `odisha`, `streamlit`.
5. Commit with a meaningful message such as `Build FRA Atlas geospatial decision-support demo`.
6. Push to the intended GitHub repository only after confirming the remote points to the correct repository. Do not force-push, rewrite history, or change repository visibility without my explicit permission.
7. If deployment is configured, use a suitable Streamlit hosting target and document required settings. Do not expose secrets in source or logs. If deployment cannot be completed, provide exact next steps rather than claiming it is live.

## Final response to me
Report exactly what you inspected, changed, and tested; the test result; the local run command; the GitHub repository URL if successfully pushed; and any remaining limitations. Clearly distinguish completed work from recommendations. Do not claim deployment or push success unless the tool confirms it.

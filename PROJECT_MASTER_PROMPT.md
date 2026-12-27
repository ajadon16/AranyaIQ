# Master Prompt — FRA Atlas Project Build Specification

You are an expert geospatial software architect, GIS engineer, applied machine-learning engineer, data engineer, and product designer. Build a complete, reproducible, portfolio-grade **AI-Powered Forest Rights Act (FRA) Atlas & WebGIS Decision Support System** focused on an Odisha pilot.

## Mission
Create a working application that demonstrates how authorised FRA claim data, land parcel geometry, forest-cover layers, satellite imagery, and demographic context can be brought into one geospatial workspace to support transparent human review. It must be technically credible, visually polished, reproducible, documented, and honest about data limitations.

## Required product capabilities
1. Interactive WebGIS with satellite imagery and a second basemap.
2. Claim-level map points and parcel polygon overlays, with filters for district, claim status, and review priority.
3. Forest-screening overlay and demographic context, with clear dates, sources, and layer provenance.
4. Explainable anomaly screening combining Isolation Forest (or a justified alternative) with transparent rule-based checks such as duplicate/overlapping geometry, claimed-area vs parcel-area discrepancy, missing evidence indicators, and suspicious metadata.
5. A review queue showing claim ID, status, anomaly score, rule flags, and reviewer priority.
6. Charts/KPIs, CSV export, reproducible data preparation, automated tests, and a clear README.
7. Responsive, professional UI suitable for a technical interview or project showcase.

## Data integrity requirements
- Prefer primary government sources: Ministry of Tribal Affairs FRA portal, Census of India Primary Census Abstract, Forest Survey of India/Bhuvan forest layers, and appropriately licensed administrative/cadastral boundaries.
- Do not fabricate or imply that synthetic data is official. If claim-level or cadastral data cannot be obtained lawfully and reliably, use explicitly synthetic demonstration records and label every affected layer, record, chart, and README section.
- Keep official aggregates separate from synthetic claim-level records. Record source URL, reference date, geographic granularity, licence/terms, transformations, and limitations.
- Never infer individual eligibility, fraud, or grounds for rejection from a model score. Outputs are review cues only; statutory decisions remain with the appropriate institutions and human processes.
- Protect personal data; do not include real claimant PII in a public demo.

## Engineering requirements
- Use a maintainable modular architecture, pinned or bounded dependencies, deterministic preprocessing, meaningful error handling, and tests.
- Include setup instructions for Windows PowerShell and standard Python environments.
- Verify the app starts, tests pass, data files parse, and exports work. Do not claim a check passed unless it was actually run.
- Include screenshots only if actually captured from the working app.
- Keep credentials, tokens, private datasets, and local environment files out of Git.
- Explain how to replace demo layers with authorised real data without changing the core architecture.

## Acceptance criteria
A new developer can clone the repository, install dependencies, run one documented command, open the WebGIS, filter records, inspect a flagged record, export a review queue, regenerate demo data, and run tests. The README accurately states what is real, what is synthetic, what is online-only, and what is not yet production-ready.

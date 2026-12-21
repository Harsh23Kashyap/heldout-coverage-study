# Held-out coverage study: website

A static Vite and TypeScript viewer of saved conformal-coverage results. No fitting or search runs during the build.

## Build

The website has a separate Python build dependency. It was checked with Python 3.14.7, Pillow 12.3.0 and Node 24.24.0. The original Python 3.9 research environment stays separate. Pillow requires Python 3.10 or later.

From the repository root:

```
python3 -m venv .website-build-env
source .website-build-env/bin/activate
python -m pip install -r website/requirements-build.txt
cd website
npm ci
SITE_URL=https://harsh-heldout-coverage-study.dhruv249983.chatgpt.site npm run build
npm run check
npm run preview
```

Both fonts used by the share image come from the pinned npm packages; the renderer no longer relies on a system Helvetica font. Font and motion-asset license texts are served with the website.

`npm run data` verifies the historical validation input hashes or their declared exact path-redaction pairs, then writes the 400 records, eight figures and share image. Numeric cell inputs never receive an exception. `SITE_URL` makes the share image and canonical URL absolute. `SITE_BASE` defaults to `/`. The original noindex/robots policy remains; publication alone does not change it.

From the repository root, `python3 website/tools/check_export.py <record.json>` checks a browser export against the saved cells, its column-matched control, derived differences and exact evidence-ID set. Malformed JSON and non-finite differences fail with an explanation.

`python3 validate/compare_saved_runs.py <new-output.json>` compares archived runs and transformed historical receipt copies. It does not execute a new experiment. See the root README and publication notes for the distinct original-receipt and public-distribution scopes.

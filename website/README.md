# Savage coverage study: website

A one-page static site (Vite and TypeScript) for the held-out check of the Savage conformal coverage result.

Build: `npm ci`, then `SITE_URL=https://savage-coverage-study.pages.dev/ npm run build`, then `npm run check`.

- `npm run data` writes `public/data.json` from the validated results (`build/project_data.py`: the 400 cells of results/eval-run1c with, for each, the column-matched control of results/colmatch-run1), the three static figures (`build/render_figures.py`) and `public/share.jpg` (`build/render_share.py`, which refuses a value that no claim in claims.json states).
- `SITE_URL` makes og:image and the canonical link absolute and writes `sitemap.xml` with the one page. The name `savage-coverage-study` is proposed, not reserved; if the host gives another URL, rebuild with that URL. Without `SITE_URL` the build keeps relative links and writes no sitemap.
- `SITE_BASE` sets the path the host serves the site under (default `./`).
- The page carries `noindex` and `robots.txt` disallows crawling until the owner publishes it.
- From the package folder, `python3 website/tools/check_export.py <file>` checks a record downloaded from the seed explorer against the results, its column-matched control included.

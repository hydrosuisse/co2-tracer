# Web version (option A): static JavaScript page + Python build on GitHub

The web page is plain HTML/JavaScript (`web/`). It does no calculation and holds no token: it only reads JSON
files that the Python pipeline precomputes. GitHub Actions runs that pipeline (download with the ENTSO-E token,
tracing, scenario variants, export) and publishes the result on GitHub Pages.

```
ENTSO-E API ──(token from GitHub secret)──> GitHub Actions: fetch → compute → scenarios → export
                                                                                     │
                                                                  GitHub Pages: index.html + data/*.json
                                                                                     │
                                                                   your web page: <iframe src="…">
```

Why it loads fast: the first view only loads `meta.json`, `i18n.json` and `monthly.json` (a few hundred kB);
15-minute values are one file per month, loaded only when the 15-minute view needs them. Plotly, marked and KaTeX
are bundled in `web/vendor`, so no third-party CDN is contacted (also works behind strict firewalls). GitHub
Pages serves everything compressed from its CDN.

## One-time setup

1. **Create a GitHub repository** and push this project (the `.gitignore` keeps `data/raw`, `data/results`,
   scenarios and `site/` out of git). A *public* repository gets unlimited Actions minutes; in a private one the
   monthly run (48 scenario variants) can use up the free minutes.
2. **Store the ENTSO-E token as a secret**, never in a file:
   - on github.com: *Settings → Secrets and variables → Actions → New repository secret*, name `ENTSOE_TOKEN`,
     paste the token, *Add secret*; or
   - in a terminal: `gh secret set ENTSOE_TOKEN` (asks for the value without showing it).

   Only the download step receives it. GitHub masks it in all logs, and the code also replaces it with `***` in
   error messages.
3. **Turn on Pages:** *Settings → Pages → Build and deployment → Source: GitHub Actions*.
4. Optional: put the Swissgrid workbooks (`EnergieUebersichtCH_<year>.xlsx`) into `data/swissgrid/` and commit
   them; the workflow then uses the metered 15-minute values and adds Swiss production missing from ENTSO-E.
5. **Optional, saves hours: upload the data you already downloaded.**
   `python -m tracer.pipeline bundle --out %USERPROFILE%\Desktop\co2-data.zip` packs `data/raw` (and
   `data/swissgrid`) into one file. On github.com: *Releases → Draft a new release → Choose a tag: `data` →
   Create new tag*, attach `co2-data.zip`, *Publish release*. The first full run unpacks it and only downloads
   what is missing (at most 2 GB per file). The zip holds public data only, no token.
6. **First run:** *Actions → Update data and web page → Run workflow*, mode **full**. The first download of ten
   years takes 1–3 hours. The page is then at `https://<user>.github.io/<repository>/`.

## Daily automatic update

After the first full run, the workflow runs **every day at 04:23 UTC** (mode *update*):

1. downloads from ENTSO-E only what is new since the cached data, plus the last 7 days again (ENTSO-E publishes
   with about one hour of delay and corrects recent values); in January also the end of the previous year;
   borders without published data (e.g. to Russia) are asked again once a week;
2. compares every file with the day before; if nothing changed, it stops and publishes nothing;
3. otherwise it traces only the changed years and recomputes the scenario variants only for the winter that is
   still running (Oct–Mar, plus 8 days for late corrections; in summer none), on all CPU cores; everything older
   (scenario months, quarter-hour files of unchanged years) is taken over from the last export; then it
   republishes the page.

To keep the daily run short, it installs only `requirements-online.txt` and keeps the parsed Swissgrid workbooks
in the cache (keyed by their content).

The page footer shows "Daten bis … · zuletzt geprüft …". Run *mode full* again after changing the method, the
emission factors or the scenario list. Downloaded data, results and the last export are kept in the GitHub
Actions cache between runs (it holds entries for 7 days without use; the daily run keeps them alive).

## Embedding in your web page

```html
<iframe src="https://<user>.github.io/<repository>/?lang=de" title="CO₂-eq-Intensität im Schweizer Stromverbrauchsmix"
        style="width:100%;height:1400px;border:0" loading="lazy"></iframe>
```

- `?lang=de|fr|en` (an iframe cannot read the language of the embedding page, so pass it in the address; the
  browser language is used otherwise).
- `?tab=intro|overview|explorer|imports|origin|patterns|marginal|scenario|factors|method|refs` opens a tab.
- A custom domain can be set under *Settings → Pages*.

## Try the web page locally

```bash
python -m tracer.pipeline scenario --variant all   # optional: scenario variants (slow; or a few, e.g. --variant 0-3)
python -m tracer.pipeline web --out site
python -m http.server -d site 8000                 # then open http://localhost:8000/?lang=de
```

With the demo data: add `--data data_demo` to the first two commands.

## Scenario variants

The static page cannot run the tracing, so the scenario offers the precomputed combinations:
0.5, 1.0, 1.1 … 2.0 (steps of 0.1), 2.5 or 3 TWh per winter × 4 dispersions × 2 replacement rules × 2 balancing
rules = 224 variants (GitHub allows at most 256 jobs per matrix, so the full rebuild still runs one variant per job)
(`tracer/scenario.py`: `WEB_TWH`, `WEB_DISPERSION`, …). Changing these lists changes what the workflow computes.
The local Streamlit app (`app.py`) still computes any value directly.

## Disk space on GitHub

A runner has about 14 GB free. The full results of one scenario variant (every quarter-hour of every year) take
hundreds of MB, so each variant is summarised right after it ran into the small file the page needs
(`data/scenario_json/<key>.json`) and its full results are deleted; only these summaries are passed between jobs.

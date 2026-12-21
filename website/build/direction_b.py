"""Direction B for the first-screen comparison: a copy of dist with a split hero whose picture is a row ledger
for seed 102 (claim C33): one square per search row and per held-out row, covered or not, clean against Savage.
Only the counts come from the claim; squares are sorted, covered first, and are not a row order.

Writes design/directions/b-root/ (a throwaway copy, deleted after the shot). Run from website/ after a build."""
import json, re, shutil
from pathlib import Path

W = Path(__file__).resolve().parent.parent
out = W / "design" / "directions" / "b-root"
if out.exists():
    shutil.rmtree(out)
shutil.copytree(W / "dist", out)

claims = {c["id"]: c for c in json.loads((W / "public" / "data.json").read_text())["claims"]}
c33 = claims["C33"]
for v in ["106", "102", "110", "105", "103", "111"]:
    assert v in c33["display_values"], v

def grid(name, n, covered, cls):
    cells = "".join(f'<span class="lg__c{" lg__c--" + cls if i < covered else " lg__c--miss"}"></span>' for i in range(n))
    return f'<div class="lg__row"><span class="lg__name">{name}</span><div class="lg__grid">{cells}</div><span class="lg__nums">{covered} of {n}</span></div>'

def ledger(label, n, clean, corrupt):
    # counts only: the squares are sorted, covered first, and are not matched row by row across the two runs
    return f'<div class="lg"><p class="lg__label">{label}</p>{grid("Clean", n, clean, "clean")}{grid("Savage", n, corrupt, "savage")}</div>'

css = """<style>
.hero--split .hero__media.lg-stage { background: var(--surface); padding: 32px; display: flex; flex-direction: column; gap: 24px; justify-content: center; }
.lg { display: flex; flex-direction: column; gap: 8px; }
.lg__label { margin: 0; font-size: var(--t-small); font-weight: 500; }
.lg__grid { display: grid; }
.lg__row { display: grid; grid-template-columns: 4rem 1fr 4.5rem; gap: 16px; align-items: center; }
.lg__name, .lg__nums { font-size: var(--t-label); color: var(--muted); font-variant-numeric: tabular-nums; }
.lg__grid { grid-template-columns: repeat(28, 1fr); gap: 2px; }
.lg__c { aspect-ratio: 1; border-radius: 1px; }
.lg__c--clean { background: var(--clean); }
.lg__c--savage { background: var(--savage); }
.lg__c--miss { background: transparent; box-shadow: inset 0 0 0 1px var(--line-strong); }
.lg-key { display: flex; gap: 24px; flex-wrap: wrap; margin: 0; padding: 0; list-style: none; font-size: var(--t-label); color: var(--muted); }
.lg-key li { display: flex; gap: 8px; align-items: center; }
.lg-key .lg__c { width: 12px; }
</style>"""

hero = f"""<section class="hero hero--split" data-enter aria-labelledby="hero-h">
    <div class="wrap grid hero__grid">
      <div class="span-5 hero__text stack">
        <h1 id="hero-h">Savage's coverage drop on held-out rows</h1>
        <p class="hero__lead">Savage blanks training values in rows it picks and reports how much conformal coverage that removes. We rebuilt its Diabetes test and scored 111 rows the search never saw, over 100 seeds.</p>
        <div class="btn-row"><a class="btn btn--primary" href="#records">Compare seed records</a><a class="btn btn--secondary" href="#method">Read the method</a></div>
      </div>
      <div class="span-6 start-7 hero__media lg-stage" role="img" aria-label="Seed 102, Split CP at alpha 0.05: search rows covered 106 to 102 of 110, held-out rows 105 to 103 of 111">
        <ul class="lg-key"><li><span class="lg__c lg__c--clean"></span>covered, clean training data</li><li><span class="lg__c lg__c--savage"></span>covered, after Savage</li><li><span class="lg__c lg__c--miss"></span>not covered</li></ul>
        {ledger("Search rows, seed 102", 110, 106, 102)}
        {ledger("Held-out rows, seed 102", 111, 105, 103)}
      </div>
    </div>
  </section>"""

html = (out / "index.html").read_text()
html, n = re.subn(r'<section class="hero hero--product".*?</section>', hero, html, count=1, flags=re.S)
assert n == 1
html = html.replace("</head>", css + "\n</head>", 1)
(out / "index.html").write_text(html)
print("direction B written:", out / "index.html")
